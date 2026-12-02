import typing
import uuid

import sqlalchemy

from uoishelpers.dataloaders.IDLoader import IDLoader

from src.DBDefinitions import RoleTypeListModel
from src.ServiceDefinitions.BaseService import BaseService, ServiceExceptionWithCode
from src.ServiceDefinitions.ServiceContext import ServiceContext

IDType = uuid.UUID


class RoleTypeListService(BaseService[IDLoader[RoleTypeListModel]]):
    @classmethod
    async def getLoader(cls, ctx: ServiceContext) -> IDLoader[RoleTypeListModel]:
        return ctx.loaders.RoleTypeListModel

    @classmethod
    async def AddRoleType(cls, ctx: ServiceContext, entity) -> IDType:
        """Add a role type into a role type list (idempotent)."""
        entity.list_id = entity.id
        loader = await cls.getLoader(ctx)
        existing = await loader.filter_by(list_id=entity.list_id, type_id=entity.type_id)
        if next(iter(existing), None) is not None:
            raise ServiceExceptionWithCode(
                'Already in list',
                code='role_type_already_in_list',
                location='AddRoleType',
            )

        user_id = cls.getUserId(ctx)
        if user_id is not None:
            entity.createdby_id = user_id
        entity.id = None
        await loader.insert(entity)
        return entity.list_id

    @classmethod
    async def RemoveRoleType(cls, ctx: ServiceContext, entity) -> IDType:
        """Remove a role type from a role type list."""
        entity.list_id = entity.id
        loader = await cls.getLoader(ctx)
        dbmodel = loader.getModel()
        session = ctx.session
        stmt = sqlalchemy.delete(dbmodel).where(
            dbmodel.list_id == entity.list_id,
            dbmodel.type_id == entity.type_id,
        )
        await session.execute(stmt)
        return entity.id
