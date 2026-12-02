import typing
import uuid

from uoishelpers.dataloaders.IDLoader import IDLoader

from src.DBDefinitions import GroupModel
from src.ServiceDefinitions.BaseService import BaseService, ServiceExceptionWithCode
from src.ServiceDefinitions.ServiceContext import ServiceContext

IDType = uuid.UUID

# Group type subtree allowed to be split (see GroupSplitGQLModel docs).
SPLITTABLE_GROUP_TYPE_PATH = "cd49e157-610c-11ed-9312-001a7dda7110"


class GroupService(BaseService[IDLoader[GroupModel]]):
    @classmethod
    async def getLoader(cls, ctx: ServiceContext) -> IDLoader[GroupModel]:
        return ctx.loaders.GroupModel

    @classmethod
    async def InsertSubgroups(cls, ctx: ServiceContext, entity) -> GroupModel:
        """Insert every subgroup of ``entity`` under the referenced group."""
        loader = await cls.getLoader(ctx)
        group_row = await loader.load(entity.id)
        if group_row is None:
            raise ServiceExceptionWithCode(
                'the group does not exist',
                code='group_not_found',
                location='InsertSubgroups',
            )

        group_model = await entity.intoModel(ctx)
        session = ctx.session
        for subgroup in group_model.subgroups:
            subgroup.mastergroup_id = group_row.id
            subgroup.rbacobject = group_row.rbacobject
            subgroup.createdby_id = group_row.createdby_id
            subgroup.path = f"{group_row.path}/{subgroup.id}" if group_row.path else f"{subgroup.id}"
            session.add(subgroup)
        return group_row

    @classmethod
    async def Split(cls, ctx: ServiceContext, entity, group_row) -> GroupModel:
        """Split ``group_row`` into the subgroups defined by ``entity``."""
        if not entity.subgroups:
            raise ServiceExceptionWithCode(
                'No subgroups provided for splitting',
                code='0098aa36-becf-40f2-9aa6-ff1f06652eca',
                location='Split',
            )

        group_type_loader = ctx.loaders.GroupTypeModel
        group_type_row = await group_type_loader.load(group_row.grouptype_id)
        if group_type_row is None or SPLITTABLE_GROUP_TYPE_PATH not in (group_type_row.path or ""):
            raise ServiceExceptionWithCode(
                'Group type is not allowed for splitting',
                code='f0b1c8d2-3c4e-4b5a-9f6d-7e8f9a0b1c2d',
                location='Split',
            )

        membership_loader = ctx.loaders.MembershipModel
        membership_rows = await membership_loader.filter_by(group_id=entity.id)
        current_user_ids = {membership.user_id for membership in membership_rows}
        defined_user_ids = {membership.user_id for g in entity.subgroups for membership in g.memberships}
        if current_user_ids != defined_user_ids:
            raise ServiceExceptionWithCode(
                'Memberships in subgroups do not match the current group memberships',
                code='4ac362b7-248d-4662-9ac2-e6f55be17304',
                location='Split',
            )

        session = ctx.session
        for subgroup_input in entity.subgroups:
            subgroup = await subgroup_input.intoModel(ctx)
            subgroup.mastergroup_id = group_row.id
            session.add(subgroup)
        return group_row

    @classmethod
    async def InsertWithPath(cls, ctx: ServiceContext, entity, master_row=None) -> GroupModel:
        """Insert a group and derive its materialized path from the master group."""
        entity.rbacobject = entity.id
        if getattr(entity, 'mastergroup_id', None) is None:
            entity.path = f"{entity.id}"
        else:
            entity.path = f"{master_row.path}/{entity.id}" if master_row is not None and master_row.path else f"{entity.id}"
        return await cls.InsertEntity(ctx=ctx, entity=entity)

    @classmethod
    async def InsertTopGroup(cls, ctx: ServiceContext, entity) -> GroupModel:
        """Insert a group without a master group."""
        entity.rbacobject = entity.id
        entity.path = f"{entity.id}"
        return await cls.InsertEntity(ctx=ctx, entity=entity)

    @classmethod
    async def InsertRbacObject(cls, ctx: ServiceContext, entity) -> GroupModel:
        """Insert a group acting as a standalone RBAC object."""
        entity.rbacobject_id = entity.id
        return await cls.InsertEntity(ctx=ctx, entity=entity)
