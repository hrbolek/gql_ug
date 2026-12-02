from uoishelpers.dataloaders.IDLoader import IDLoader

from src.DBDefinitions import StateModel
from src.ServiceDefinitions.BaseService import BaseService
from src.ServiceDefinitions.ServiceContext import ServiceContext


class StateService(BaseService[IDLoader[StateModel]]):
    @classmethod
    async def getLoader(cls, ctx: ServiceContext) -> IDLoader[StateModel]:
        return ctx.loaders.StateModel
