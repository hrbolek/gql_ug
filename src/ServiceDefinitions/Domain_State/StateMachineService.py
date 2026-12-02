from uoishelpers.dataloaders.IDLoader import IDLoader

from src.DBDefinitions import StateMachineModel
from src.ServiceDefinitions.BaseService import BaseService
from src.ServiceDefinitions.ServiceContext import ServiceContext


class StateMachineService(BaseService[IDLoader[StateMachineModel]]):
    @classmethod
    async def getLoader(cls, ctx: ServiceContext) -> IDLoader[StateMachineModel]:
        return ctx.loaders.StateMachineModel
