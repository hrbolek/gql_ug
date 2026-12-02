import typing
import uuid

from uoishelpers.dataloaders.IDLoader import IDLoader

from src.DBDefinitions import GroupModel
from src.ServiceDefinitions.BaseService import BaseService, ServiceExceptionWithCode
from src.ServiceDefinitions.ServiceContext import ServiceContext

IDType = uuid.UUID

RBAC_GROUP_TYPE_ID = IDType("3ffbc624-fe29-4486-9a56-3bc6a4e5b576")
ADMIN_ROLE_TYPE_ID = IDType("ced46aa4-3217-4fc1-b79d-f6be7d21c6b6")


class RBACObjectService(BaseService[IDLoader[GroupModel]]):
    """RBAC objects are represented by groups, so the loader is ``GroupModel``."""

    @classmethod
    async def getLoader(cls, ctx: ServiceContext) -> IDLoader[GroupModel]:
        return ctx.loaders.GroupModel

    @classmethod
    async def CreateFromGroup(cls, ctx: ServiceContext, entity) -> GroupModel:
        """Create an RBAC object backed by a group.

        When no roles are supplied, the acting user becomes administrator of the
        new RBAC object.
        """
        from src.GraphTypeDefinitions.Domain_UG.RoleGQLModel import RoleInsertGQLModel

        user_id = cls.getUserId(ctx)
        entity.grouptype_id = RBAC_GROUP_TYPE_ID
        if not entity.roles:
            entity.roles = [
                RoleInsertGQLModel(
                    user_id=user_id,
                    group_id=entity.id,
                    roletype_id=ADMIN_ROLE_TYPE_ID,
                )
            ]
        entity.rbacobject_id = entity.id
        return await cls.InsertEntity(ctx=ctx, entity=entity)
