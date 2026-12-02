from uoishelpers.dataloaders.IDLoader import IDLoader

from src.DBDefinitions import GroupTypeModel
from src.ServiceDefinitions.BaseService import BaseService
from src.ServiceDefinitions.ServiceContext import ServiceContext


class GroupTypeService(BaseService[IDLoader[GroupTypeModel]]):
    @classmethod
    async def getLoader(cls, ctx: ServiceContext) -> IDLoader[GroupTypeModel]:
        return ctx.loaders.GroupTypeModel
