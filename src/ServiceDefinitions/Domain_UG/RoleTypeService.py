from uoishelpers.dataloaders.IDLoader import IDLoader

from src.DBDefinitions import RoleTypeModel
from src.ServiceDefinitions.BaseService import BaseService
from src.ServiceDefinitions.ServiceContext import ServiceContext


class RoleTypeService(BaseService[IDLoader[RoleTypeModel]]):
    @classmethod
    async def getLoader(cls, ctx: ServiceContext) -> IDLoader[RoleTypeModel]:
        return ctx.loaders.RoleTypeModel
