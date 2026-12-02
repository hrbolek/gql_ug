import sqlalchemy
import uuid
import typing
import datetime
import strawberry
import asyncio
from typing import List, Annotated, Optional, Union
from uoishelpers.resolvers import createInputs

from ..BaseGQLModel import BaseGQLModel, IDType
from uoishelpers.dataloaders.IDLoader import IDLoader
from .._GraphResolvers import (
    remove_constructor
    )

from .._GraphPermissions import (
    RoleBasedPermission, 
    OnlyForAuthentized,
    RBACPermission
)
from src.Dataloaders import (
    getLoadersFromInfo,
    getUserFromInfo)

from uoishelpers.resolvers import (
    createInputs,

    ScalarResolver,
    PageResolver,
    VectorResolver,

    Insert,
    InsertError,
    Update,
    UpdateError,
    Delete,
    DeleteError
)
from ..ApplicationInfo import ApplicationInfo



RoleTypeGQLModel = Annotated["RoleTypeGQLModel", strawberry.lazy(".RoleTypeGQLModel")]

@strawberry.type(description="")
class RoleTypeListGQLModel(BaseGQLModel):
    @classmethod
    def getLoader(cls, info: ApplicationInfo) -> IDLoader:
        return getLoadersFromInfo(info).RoleTypeListNameModel
    
    @classmethod
    def getLoaderRTLM(cls, info: ApplicationInfo) -> IDLoader:
        return getLoadersFromInfo(info).RoleTypeListModel
    
    
    
    # @classmethod
    # async def resolve_reference(cls, info: strawberry.types.Info, id: IDType):
    #     return None if id is None else cls(id=id)

    # id: IDType = strawberry.field(description="primary key")

    # changedby = resolve_changedby
    # lastchange = resolve_lastchange
    # created = resolve_created
    # createdby = resolve_createdby
    # rbacobject = resolve_rbacobject

    name: typing.Optional[str] = strawberry.field(
        description="""name of the list of role types""",
        default=None,
        permission_classes=[OnlyForAuthentized],
    )

    @strawberry.field(
        description="""All roletypes associated with role type list""",
        permission_classes=[OnlyForAuthentized])
    async def roletypes(self, info: ApplicationInfo) -> List["RoleTypeGQLModel"]:
        from .RoleTypeGQLModel import RoleTypeGQLModel
        loader = RoleTypeListGQLModel.getLoaderRTLM(info)
        # print("self.id", self.id, type(self.id), flush=True)
        results = await loader.filter_by(list_id=self.id)
        results = (RoleTypeGQLModel.resolve_reference(info, id=r.type_id) for r in results)
        return await asyncio.gather(*results)
    pass

# async def resolve_role_type_list_by_id(
#     self, info: strawberry.types.Info, list_id: IDType
# ) -> List["RoleTypeGQLModel"]:
#     # print("resolve_role_type_list_by_id", list_id)
#     loader = RoleTypeListGQLModel.getLoaderRTLM(info)
#     roles = await loader.filter_by(list_id=list_id)
#     # print("resolve_role_type_list_by_id", list_id)
#     return roles  

@strawberry.field(
    description="""returns the list of roles types associated to id""",
    permission_classes=[OnlyForAuthentized])
async def role_type_list_by_id(
    self, info: ApplicationInfo, id: IDType
) -> Optional["RoleTypeListGQLModel"]:
    result = await RoleTypeListGQLModel.resolve_reference(info=info, id=id)
    # roles = await resolve_role_type_list_by_id(self, info, id)
    return result

import asyncio
# @strawberry.type(description="")
# class RoleTypeListResult:
#     id: IDType = None
#     msg: str = None

#     @strawberry.field(
#         description="""Result of user operation""",
#         permission_classes=[OnlyForAuthentized])
#     async def role_typelist(self, info: strawberry.types.Info) -> Optional["RoleTypeListGQLModel"]:
#         # from .RoleTypeGQLModel import RoleTypeGQLModel
        
#         # rows = await resolve_role_type_list_by_id(self, info, list_id=self.id)
#         # result = (RoleTypeGQLModel.resolve_reference(info=info, id=r.type_id) for r in rows)
        
#         # return await asyncio.gather(*result)
#         return await RoleTypeListGQLModel.resolve_reference(info=info, id=self.id)

import dataclasses

@strawberry.input(description="")
class RoleTypeListInsert:
    id: typing.Optional[IDType] = strawberry.field(default=None)
    name: typing.Optional[str] = strawberry.field(default=None)
    createdby_id: strawberry.Private[IDType] = None


@strawberry.input(description="")
class RoleTypeInsertIntoList:
    type_id: IDType = None
    id: IDType = None
    list_id: strawberry.Private[IDType] = None
    createdby_id: strawberry.Private[IDType] = None

# class InsertMembershipPermission(RBACPermission):
#     message = "User is not allowed create new membership"
#     async def has_permission(self, source, info: strawberry.types.Info, membership: "MembershipInsertGQLModel") -> bool:
#         adminRoleNames = ["administrátor"]
#         allowedRoleNames = ["garant"]
#         role = await self.resolveUserRole(info, 
#             rbacobject=membership.group_id, 
#             adminRoleNames=adminRoleNames, 
#             allowedRoleNames=allowedRoleNames)
        
#         if not role: return False
#         return True

@strawberry.field(
    description="""inserts a new list of role types""",
    permission_classes=[OnlyForAuthentized])
async def role_type_list_insert(
    self, info: ApplicationInfo, roletypelist: RoleTypeListInsert
) -> Union[RoleTypeListGQLModel, InsertError[RoleTypeListGQLModel]]:
    service = info.ServiceCtx.Services.RoleTypeListService
    return await service.ExecuteServiceMethod(
        service.InsertEntity(ctx=info.ServiceCtx, entity=roletypelist),
        Error=service.CreateErrorCallback(ErrorClass=InsertError[RoleTypeListGQLModel], code='a5d4c3f2-31e6-47f4-c8f9-08192a3b4c5d', location='role_type_list_insert', _input=roletypelist),
        OK=RoleTypeListGQLModel.from_dataclass,
    )


@strawberry.field(
    description="""adds to a list of role types new item""",
    permission_classes=[OnlyForAuthentized])
async def role_type_list_add(
    self, info: ApplicationInfo, entity: RoleTypeInsertIntoList
) -> Union[RoleTypeListGQLModel, InsertError[RoleTypeListGQLModel]]:
    service = info.ServiceCtx.Services.RoleTypeListService
    return await service.ExecuteServiceMethod(
        service.AddRoleType(ctx=info.ServiceCtx, entity=entity),
        Error=service.CreateErrorCallback(ErrorClass=InsertError[RoleTypeListGQLModel], code='b6e5d4a3-42f7-4805-d9a0-192a3b4c5d6e', location='role_type_list_add', _input=entity),
        OK=lambda list_id: RoleTypeListGQLModel(id=list_id),
    )

@strawberry.input(description="")
class RoleTypeDeleteFromList:
    type_id: IDType = None
    id: IDType = None
    # lastchange: datetime.datetime
    list_id: strawberry.Private[IDType] = None
    createdby_id: strawberry.Private[IDType] = None


@strawberry.field(
    description="""Finds an user by their id""",
    permission_classes=[OnlyForAuthentized])
async def role_type_list_remove(
    self, info: ApplicationInfo, entity: RoleTypeDeleteFromList
) -> Union[UpdateError[RoleTypeListGQLModel], RoleTypeListGQLModel]:
    service = info.ServiceCtx.Services.RoleTypeListService
    return await service.ExecuteServiceMethod(
        service.RemoveRoleType(ctx=info.ServiceCtx, entity=entity),
        Error=service.CreateErrorCallback(ErrorClass=UpdateError[RoleTypeListGQLModel], code='c7f6e5b4-5308-4916-e0b1-2a3b4c5d6e7f', location='role_type_list_remove', _input=entity),
        OK=lambda list_id: RoleTypeListGQLModel(id=list_id),
    )
