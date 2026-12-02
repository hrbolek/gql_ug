from uoishelpers.dataloaders.IDLoader import IDLoader

from src.DBDefinitions import MembershipModel
from src.ServiceDefinitions.BaseService import BaseService
from src.ServiceDefinitions.ServiceContext import ServiceContext


class MembershipService(BaseService[IDLoader[MembershipModel]]):
    @classmethod
    async def getLoader(cls, ctx: ServiceContext) -> IDLoader[MembershipModel]:
        return ctx.loaders.MembershipModel
