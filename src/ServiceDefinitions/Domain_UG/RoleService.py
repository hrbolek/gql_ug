import asyncio
import datetime
import typing
import uuid

from sqlalchemy import select

from uoishelpers.dataloaders.IDLoader import GlobalTTLCache, IDLoader

from src.DBDefinitions import RoleModel
from src.ServiceDefinitions.BaseService import BaseService, ServiceExceptionWithCode
from src.ServiceDefinitions.ServiceContext import ServiceContext

IDType = uuid.UUID

GLOBAL_RBAC_CACHE = GlobalTTLCache(ttl=5.0)


class RoleService(BaseService[IDLoader[RoleModel]]):
    """Role domain service.

    Owns every role lookup that used to live in ``RoleGQLModel`` module level
    functions (``resolve_roles_on_user``, ``resolve_roles_on_group``, ...).
    """

    @classmethod
    async def getLoader(cls, ctx: ServiceContext) -> IDLoader[RoleModel]:
        return ctx.loaders.RoleModel

    @classmethod
    async def RolesOnUser(
        cls,
        ctx: ServiceContext,
        user_id: IDType,
        filter_user_id: typing.Optional[IDType] = None,
    ) -> list[RoleModel]:
        """All roles in groups the user is a member of (including ancestors)."""
        if filter_user_id is not None:
            return await cls.RolesOnUserWithUser(ctx=ctx, user_id=user_id, filter_user_id=filter_user_id)

        membership_loader = ctx.loaders.MembershipModel
        membership_rows = await membership_loader.filter_by(user_id=user_id)
        group_ids = [row.group_id for row in membership_rows]

        group_loader = ctx.loaders.GroupModel
        group_rows = await asyncio.gather(*(group_loader.load(gid) for gid in group_ids))

        group_paths = [row.path for row in group_rows if row and row.path]
        group_ids_2 = set(group_ids)
        for path in group_paths:
            for id_str in path.split('/'):
                try:
                    group_ids_2.add(IDType(id_str))
                except ValueError:
                    pass

        stmt = select(RoleModel).where(RoleModel.group_id.in_(group_ids_2))
        role_loader = await cls.getLoader(ctx)
        return await role_loader.execute_select(stmt)

    @classmethod
    async def RolesOnUserWithUser(
        cls,
        ctx: ServiceContext,
        user_id: IDType,
        filter_user_id: IDType,
    ) -> list[RoleModel]:
        """Roles of ``filter_user_id`` that apply to ``user_id``."""
        key = ("roles_on_user", user_id, filter_user_id)
        cached = await GLOBAL_RBAC_CACHE.get_many([key])
        if key in cached:
            role_ids = cached[key]
            loader = await cls.getLoader(ctx)
            return await asyncio.gather(*(loader.load(id) for id in role_ids))

        loader = await cls.getLoader(ctx)
        stmt = loader.getSelectStatement()
        model = loader.getModel()
        Membership = model.memberships.property.mapper.class_
        stmt = stmt.filter_by(user_id=filter_user_id).join(model.memberships).where(Membership.user_id == user_id)
        rows = list(await loader.execute_select(stmt))
        role_ids = tuple(r.id for r in rows)
        await GLOBAL_RBAC_CACHE.set_many({key: role_ids})
        return rows

    @classmethod
    async def RolesOnGroupWithUser(
        cls,
        ctx: ServiceContext,
        group_id: IDType,
        filter_user_id: IDType,
    ) -> list[RoleModel]:
        """Roles of ``filter_user_id`` that apply to ``group_id`` and its ancestors."""
        key = ("roles_on_group", group_id, filter_user_id)
        cached = await GLOBAL_RBAC_CACHE.get_many([key])
        if key in cached:
            role_ids = cached[key]
            loader = await cls.getLoader(ctx)
            return await asyncio.gather(*(loader.load(id) for id in role_ids))

        group_loader = ctx.loaders.GroupModel
        group = await group_loader.load(group_id)
        if group is None:
            return []
        path = group.path or str(group.id)
        ids = [IDType(id) for id in path.split("/")]

        loader = await cls.getLoader(ctx)
        stmt = loader.getSelectStatement()
        model = loader.getModel()
        stmt = stmt.filter_by(user_id=filter_user_id).where(model.group_id.in_(ids))
        rows = list(await loader.execute_select(stmt))
        role_ids = tuple(r.id for r in rows)
        await GLOBAL_RBAC_CACHE.set_many({key: role_ids})
        return rows

    @classmethod
    async def RolesOnGroup(
        cls,
        ctx: ServiceContext,
        group_id: IDType,
        filter_user_id: typing.Optional[IDType] = None,
    ) -> list[RoleModel]:
        """All roles for a group and its ancestors."""
        if filter_user_id is not None:
            return await cls.RolesOnGroupWithUser(ctx=ctx, group_id=group_id, filter_user_id=filter_user_id)

        group_loader = ctx.loaders.GroupModel
        group_ids = []
        current_id = group_id
        while current_id is not None:
            row = await group_loader.load(current_id)
            if row is None:
                break
            group_ids.append(row.id)
            current_id = row.mastergroup_id

        stmt = select(RoleModel).where(RoleModel.group_id.in_(group_ids))
        role_loader = await cls.getLoader(ctx)
        return await role_loader.execute_select(stmt)

    @classmethod
    async def RolesWithUser(
        cls,
        ctx: ServiceContext,
        rbac_id: IDType,
        user_id: IDType,
    ) -> list[RoleModel]:
        """Roles of ``user_id`` on the RBAC object ``rbac_id`` (user or group)."""
        results = await asyncio.gather(
            cls.RolesOnUser(ctx=ctx, user_id=rbac_id, filter_user_id=user_id),
            cls.RolesOnGroup(ctx=ctx, group_id=rbac_id, filter_user_id=user_id),
        )
        return [*results[0], *results[1]]

    @classmethod
    async def CreateDeputy(cls, ctx: ServiceContext, entity, db_row) -> RoleModel:
        """Create a deputy role derived from ``db_row``."""
        if db_row.deputy:
            raise ServiceExceptionWithCode(
                'Role marked as deputy cannot be transfered',
                code='2e86ca9f-9388-495e-a741-b0eab5bca68a',
                location='CreateDeputy',
            )

        user_id = cls.getUserId(ctx)
        entity.user_id = user_id
        if user_id != db_row.user_id:
            raise ServiceExceptionWithCode(
                'This is not your role',
                code='b9fd337f-4001-4045-9432-a9adeb27a03a',
                location='CreateDeputy',
            )

        if entity.startdate is None:
            entity.startdate = datetime.datetime.now()
        entity.rbacobject_id = db_row.group_id
        entity.group_id = db_row.group_id
        return await cls.InsertEntity(ctx=ctx, entity=entity)

    @classmethod
    async def InsertRole(cls, ctx: ServiceContext, entity) -> RoleModel:
        """Insert a role, using its group as the RBAC object."""
        entity.rbacobject_id = entity.group_id
        return await cls.InsertEntity(ctx=ctx, entity=entity)

