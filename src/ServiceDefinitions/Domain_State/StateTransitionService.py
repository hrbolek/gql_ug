from uoishelpers.dataloaders.IDLoader import IDLoader

from src.DBDefinitions import StateTransitionModel
from src.ServiceDefinitions.BaseService import BaseService
from src.ServiceDefinitions.ServiceContext import ServiceContext


class StateTransitionService(BaseService[IDLoader[StateTransitionModel]]):
    @classmethod
    async def getLoader(cls, ctx: ServiceContext) -> IDLoader[StateTransitionModel]:
        return ctx.loaders.StateTransitionModel
