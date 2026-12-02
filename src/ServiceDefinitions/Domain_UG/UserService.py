from uoishelpers.dataloaders.IDLoader import IDLoader

from src.DBDefinitions import UserModel
from src.ServiceDefinitions.BaseService import BaseService
from src.ServiceDefinitions.ServiceContext import ServiceContext


class UserService(BaseService[IDLoader[UserModel]]):
    @classmethod
    async def getLoader(cls, ctx: ServiceContext) -> IDLoader[UserModel]:
        return ctx.loaders.UserModel
