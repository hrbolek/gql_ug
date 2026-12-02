import dataclasses
import datetime
import typing
import strawberry
import uuid
import asyncio
from typing import List, Optional, Union, Annotated
from uoishelpers.resolvers import (
    createInputs,

    ScalarResolver,
    VectorResolver,
    PageResolver,

    # Insert,
    InsertError,
    Insert,
    UpdateError,
    Update,
    DeleteError,
    Delete

)    
from uoishelpers.gqlpermissions.LoadDataExtension import LoadDataExtension
from uoishelpers.gqlpermissions.RbacProviderExtension import RbacProviderExtension, MISSING
from uoishelpers.gqlpermissions.UserRoleProviderExtension import UserRoleProviderExtension
from uoishelpers.gqlpermissions.UserAccessControlExtension import UserAccessControlExtension
from uoishelpers.gqlpermissions.UserAbsoluteAccessControlExtension import UserAbsoluteAccessControlExtension


from ..BaseGQLModel import BaseGQLModel, IDType
from ..ApplicationInfo import ApplicationInfo
from .._GraphPermissions import (
    RoleBasedPermission, 
    OnlyForAuthentized,
    OnlyForAdmins,
    RBACPermission
)
from src.Dataloaders import (
    getLoadersFromInfo as getLoader,
    getUserFromInfo)

GroupGQLModel = Annotated["GroupGQLModel", strawberry.lazy(".GroupGQLModel")]
UserGQLModel = Annotated["UserGQLModel", strawberry.lazy(".UserGQLModel")]
RoleTypeGQLModel = Annotated["RoleTypeGQLModel", strawberry.lazy(".RoleTypeGQLModel")]

@strawberry.federation.type(
    keys=["id"],
    description="""## Description
Entity representing a role of a user in a group (e.g. user A in group B is Dean)
Entita reprezentující roli uživatele ve skupině (např. uživatel A ve skupině B je Dekan)

## Details
Includes role validity, deputy status, start and end dates, and identifiers linking to role type, user, and group. Provides resolvers to fetch detailed information for role type, user, and group.
Obsahuje informace o platnosti role, statusu zástupce, datu nástupu a ukončení, a identifikátory pro typ role, uživatele a skupinu. Obsahuje resolvery pro načítání podrobných informací.

## Permissions
Accessible only to authenticated users.
Přístup je omezen pouze na autentizované uživatele.
"""
)
class RoleGQLModel(BaseGQLModel):
    @classmethod
    def getLoader(cls, info):
        return getLoader(info).RoleModel

    @classmethod
    def from_dataclass(cls, db_row):
        db_row_dict = dataclasses.asdict(db_row)
        # print(f"role as dict {db_row_dict}")
        db_row_dict["valid"] = db_row.valid
        instance = cls(**db_row_dict)
        return instance

    valid: typing.Optional[bool] = strawberry.field(
        description="""If the user still holds this role
Jestli uživatel tuto roli stále zastává""",
        default=None,
        permission_classes=[OnlyForAuthentized],
    )

    deputy: typing.Optional[bool] = strawberry.field(
        description="""Indicates if this role is assigned as deputy
Ukazuje, zda je tato role přiřazena jako zástupce""",
        default=None,
        permission_classes=[OnlyForAuthentized],
    )

    startdate: typing.Optional[datetime.datetime] = strawberry.field(
        description="""The date when the user assumed this role
Datum, kdy uživatel tuto roli převzal""",
        default=None,
        permission_classes=[OnlyForAuthentized],
    )

    enddate: typing.Optional[datetime.datetime] = strawberry.field(
        description="""The date when the user was removed from this role
Datum, kdy byl uživatel odebrán z této role""",
        default=None,
        permission_classes=[OnlyForAuthentized],
    )

    roletype_id: typing.Optional[IDType] = strawberry.field(
        description="""Identifier of the role type
Identifikátor typu role""",
        default=None,
        permission_classes=[OnlyForAuthentized],
    )

    user_id: typing.Optional[IDType] = strawberry.field(
        description="""Identifier of the user who holds this role
Identifikátor uživatele, který tuto roli zastává""",
        default=None,
        permission_classes=[OnlyForAuthentized],
    )

    group_id: typing.Optional[IDType] = strawberry.field(
        description="""Identifier of the group to which this role belongs
Identifikátor skupiny, ke které tato role patří""",
        default=None,
        permission_classes=[OnlyForAuthentized],
    )
    
    # roletype: typing.Optional[typing.List] = strawberry.Private[typing.List]
    roletype: strawberry.Private[typing.Any] = dataclasses.field(default=None)

#     roletype_: typing.Optional[RoleTypeGQLModel] = strawberry.field(
#         name="roletype",
#         description="""Role type detail (e.g. Dean)
# Detail typu role (např. Dekan)""",
#         permission_classes=[OnlyForAuthentized],
#         resolver=ScalarResolver[RoleTypeGQLModel](fkey_field_name="roletype_id")
#     )

    @strawberry.field(
        name="roletype",
        description="""Role type detail (e.g. Dean)
Detail typu role (např. Dekan)""",
        permission_classes=[OnlyForAuthentized],
    )
    async def get_roletype(self, info: strawberry.Info) -> typing.Optional["RoleTypeGQLModel"]:
        
        from .RoleTypeGQLModel import RoleTypeGQLModel
        if self.roletype:
            # print(f"call from GQL having value {self.roletype}")
            return RoleTypeGQLModel.from_dataclass(self.roletype)
        
        if self.roletype_id:
            # print(f"call from GQL resolving value")
            return await RoleTypeGQLModel.resolve_reference(info, id=self.roletype)
        
        resolver=ScalarResolver[RoleTypeGQLModel](fkey_field_name="roletype_id")
        # print(f"call from GQL resolving value")
        return None
        
        return await resolver(self, info)

#     user: typing.Optional[UserGQLModel] = strawberry.field(
#         description="""User associated with this role
# Uživatel spojený s touto rolí""",
#         permission_classes=[OnlyForAuthentized],
#         resolver=ScalarResolver[UserGQLModel](fkey_field_name="user_id")
#     ) 
    user: strawberry.Private[typing.Any] = dataclasses.field(default=None)

    @strawberry.field(
        name="user",
        description="""User associated with this role
Uživatel spojený s touto rolí""",
        permission_classes=[OnlyForAuthentized],
        resolver=ScalarResolver[UserGQLModel](fkey_field_name="user_id")
    )
    async def get_user(self, info: strawberry.Info) -> typing.Optional[UserGQLModel]:
        from .UserGQLModel import UserGQLModel
        if self.user:
            return UserGQLModel.from_dataclass(self.user)
        if self.user_id:
            return await UserGQLModel.resolve_reference(info, id=self.user_id)
        return None


#     group: typing.Optional[GroupGQLModel] = strawberry.field(
#         description="""Group in which the role is assigned
# Skupina, ve které je role přiřazena""",
#         permission_classes=[OnlyForAuthentized],
#         resolver=ScalarResolver[GroupGQLModel](fkey_field_name="group_id")
#     )

    group: strawberry.Private[typing.Any] = dataclasses.field(default=None)        

    @strawberry.field(
        name="group",
        description="""Group in which the role is assigned
Skupina, ve které je role přiřazena""",
        permission_classes=[OnlyForAuthentized]
    )
    async def get_group(self, info: strawberry.Info) -> typing.Optional[GroupGQLModel]:
        from .GroupGQLModel import GroupGQLModel
        if self.group:
            return GroupGQLModel.from_dataclass(self.group)
        if self.group_id:
            return await GroupGQLModel.resolve_reference(info, id=self.group_id)
        return None

#####################################################################
#
# Special fields for query
#
#####################################################################
from uoishelpers.resolvers import createInputs2
from dataclasses import dataclass
GroupInputWhereFilter = Annotated["GroupInputWhereFilter", strawberry.lazy(".GroupGQLModel")]
UserInputWhereFilter = Annotated["UserInputWhereFilter", strawberry.lazy(".UserGQLModel")]
RoleTypeInputWhereFilter = Annotated["RoleTypeInputWhereFilter", strawberry.lazy(".RoleTypeGQLModel")]
@createInputs2
class RoleInputWhereFilter:
    name: str
    valid: bool
    startdate: datetime.datetime
    enddate: datetime.datetime
    roletype_id: IDType
    # from .GroupGQLModel import GroupInputWhereFilter
    # from .UserGQLModel import UserInputWhereFilter
    # from .RoleTypeGQLModel import RoleTypeInputWhereFilter
    group: GroupInputWhereFilter
    user: UserInputWhereFilter
    roletype: RoleTypeInputWhereFilter


async def resolve_roles_on_user(self, info: ApplicationInfo, user_id: IDType, filter_user_id: Optional[IDType] = None) -> List["RoleGQLModel"]:
    """Deprecated thin wrapper, use ``info.ServiceCtx.Services.RoleService.RolesOnUser``."""
    service = info.ServiceCtx.Services.RoleService
    return await service.RolesOnUser(ctx=info.ServiceCtx, user_id=user_id, filter_user_id=filter_user_id)


async def resolve_roles_on_user_with_user(self, info: ApplicationInfo, user_id: IDType, filter_user_id: IDType) -> List["RoleGQLModel"]:
    """Deprecated thin wrapper, use ``RoleService.RolesOnUserWithUser``."""
    service = info.ServiceCtx.Services.RoleService
    return await service.RolesOnUserWithUser(ctx=info.ServiceCtx, user_id=user_id, filter_user_id=filter_user_id)


async def resolve_roles_on_group_with_user(self, info: ApplicationInfo, group_id: IDType, filter_user_id: IDType) -> List["RoleGQLModel"]:
    """Deprecated thin wrapper, use ``RoleService.RolesOnGroupWithUser``."""
    service = info.ServiceCtx.Services.RoleService
    return await service.RolesOnGroupWithUser(ctx=info.ServiceCtx, group_id=group_id, filter_user_id=filter_user_id)


async def resolve_roles_on_group(self, info: ApplicationInfo, group_id: IDType, filter_user_id: Optional[IDType] = None) -> List["RoleGQLModel"]:
    """Deprecated thin wrapper, use ``RoleService.RolesOnGroup``."""
    service = info.ServiceCtx.Services.RoleService
    return await service.RolesOnGroup(ctx=info.ServiceCtx, group_id=group_id, filter_user_id=filter_user_id)


roles_on_user_description = """## Description
Returns all roles applicable on a user (defined by userId).
Vrací všechny role vztahující se k uživateli (definovanému pomocí userId).

## Details
If there is a dean role, the role with type "dean" will be included.
Pokud existuje role děkana, role s typem "dean" bude zahrnuta.

## Permissions
Accessible only to authenticated users.
Přístup pouze pro autentizované uživatele.
"""

@strawberry.type(description="")
class RBACItem:
    rbac_id: IDType
    roles: List[RoleGQLModel]

async def resolve_rbac_with_user(self, info: ApplicationInfo, rbac_id: IDType, user_id: IDType):
    """Deprecated thin wrapper, use ``RoleService.RolesWithUser``."""
    service = info.ServiceCtx.Services.RoleService
    return await service.RolesWithUser(ctx=info.ServiceCtx, rbac_id=rbac_id, user_id=user_id)

@strawberry.interface(description="queries related to Role")
class RoleQueries:
    @strawberry.field(
        description="""## Description
Fetches roles assigned to a user by their identifier.
Načte role přiřazené uživateli dle jeho identifikátoru.

## Details
Utilizes a data loader to filter and return a list of roles for the specified user.
Využívá loader pro filtrování a vrácení seznamu rolí pro zadaného uživatele.

## Permissions
Accessible only to authenticated users.
Přístup pouze pro autentizované uživatele.
    """,
        permission_classes=[OnlyForAuthentized]
    )
    async def role_by_user(self, info: ApplicationInfo, user_id: IDType) -> List["RoleGQLModel"]:
        loader = RoleGQLModel.getLoader(info)
        rows = await loader.filter_by(user_id=user_id)
        return (RoleGQLModel.from_dataclass(row) for row in rows)

    role_by_id = strawberry.field(
        description="""## Description
Fetches a role by its unique identifier.
Načte roli podle jejího unikátního identifikátoru.

## Details
Utilizes a data loader to efficiently retrieve role details.
Využívá loader pro efektivní načtení detailů role.

## Permissions
Accessible only to authenticated users.
Přístup pouze pro autentizované uživatele.
    """,
        permission_classes=[OnlyForAuthentized],
        graphql_type=Optional[RoleGQLModel],
        resolver=RoleGQLModel.load_with_loader
    )

    role_page = strawberry.field(
        description="""## Description
Fetches a paginated list of roles.
Načte stránkovaný seznam rolí.

## Details
Returns a list of roles based on filtering criteria defined in RoleInputWhereFilter. Supports pagination, sorting, and advanced filtering options.
Vrací seznam rolí na základě filtračních kritérií definovaných ve třídě RoleInputWhereFilter. Podporuje stránkování, řazení a pokročilé filtrovací možnosti.

## Permissions
Accessible only to authenticated users.
Přístup pouze pro autentizované uživatele.
    """,
        permission_classes=[OnlyForAuthentized],
        graphql_type=List[RoleGQLModel],
        resolver=PageResolver[RoleGQLModel](whereType=RoleInputWhereFilter)
    )

    @strawberry.field(
        description=roles_on_user_description,
        permission_classes=[OnlyForAuthentized]
    )
    async def roles_on_user(self, info: ApplicationInfo, user_id: IDType) -> List["RoleGQLModel"]:
        rows = await resolve_roles_on_user(self, info, user_id=user_id)
        return (RoleGQLModel.from_dataclass(row) for row in rows)

    roles_on_group_description = """## Description
Returns all roles applicable on a group (defined by groupId).
Vrací všechny role vztahující se ke skupině (definované pomocí groupId).

## Details
If the group is a department and a subgroup of a faculty, the role with type "dean" will be included.
Pokud je skupina oddělením a podskupinou fakulty, role s typem "dean" bude zahrnuta.

## Permissions
Accessible only to authenticated users.
Přístup pouze pro autentizované uživatele.
    """

    @strawberry.field(
        description=roles_on_group_description,
        permission_classes=[OnlyForAuthentized]
    )
    async def roles_on_group(self, info: ApplicationInfo, group_id: IDType) -> List["RoleGQLModel"]:
        rows = await resolve_roles_on_group(self, info=info, group_id=group_id)
        return (RoleGQLModel.from_dataclass(row) for row in rows)


    @strawberry.field(description="")
    async def resolveRBACs(self, info: ApplicationInfo, rbac_ids: List[IDType], user_id: typing.Optional[IDType] = None) -> List[RBACItem]:
        from .RoleGQLModel import RoleGQLModel
        # resolvedroles = await asyncio.gather(RBACObjectGQLModel.resolve_reference(info=info, id=id) for id in rbac_ids)
        if user_id is None:
            user = getUserFromInfo(info=info)
            user_id = user["id"]
            user_id = IDType(user_id) if isinstance(user_id, str) else user_id
        # print("resolveRBACs", [type(id) for id in rbac_ids], flush=True)
        _rbac_ids = [rbac_id if isinstance(rbac_id, IDType) else IDType(rbac_id) for rbac_id in rbac_ids]
        # print("resolveRBACs", [type(id) for id in _rbac_ids])
        futures = (resolve_rbac_with_user(self, info=info, rbac_id=rbac_id, user_id=user_id) for rbac_id in _rbac_ids)
        resolvedroles = await asyncio.gather(*futures)
        index = {
            role.id: role
            for rolelist in resolvedroles
            for role in rolelist
        }
        # print("resolveRBACs", resolvedroles, flush=True)
        result = [
            RBACItem(rbac_id=rbac_id, roles=[RoleGQLModel.from_dataclass(role) for role in index.values()]) 
            for rbac_id, roles in zip(rbac_ids, resolvedroles)]

        return result


#####################################################################
#
# Mutation section
#
#####################################################################
import datetime
from uoishelpers.resolvers import InputModelMixin
@strawberry.input(description="""Update input for Role entity.""")
class RoleUpdateGQLModel:
    id: IDType = strawberry.field(description="Unique identifier\nUnikátní identifikátor")
    lastchange: datetime.datetime = strawberry.field(description="Timestamp of last change\nČasové razítko poslední změny")
    # valid: Optional[bool] = strawberry.field(description="Role validity status\nStav platnosti role", default=None)
    startdate: Optional[datetime.datetime] = strawberry.field(description="Start date of role\nDatum začátku role", default=None)
    enddate: Optional[datetime.datetime] = strawberry.field(description="End date of role\nDatum ukončení role", default=None)
    changedby_id: strawberry.Private[IDType] = None

@strawberry.input(description="""Insert input for Role entity.""")
class RoleInsertGQLModel(InputModelMixin):
    getLoader = RoleGQLModel.getLoader
    user_id: IDType = strawberry.field(description="User identifier\nIdentifikátor uživatele")
    group_id: IDType = strawberry.field(description="Group identifier\nIdentifikátor skupiny")
    roletype_id: IDType = strawberry.field(description="Role type identifier\nIdentifikátor typu role")
    id: Optional[IDType] = strawberry.field(description="Primary key\nPrimární klíč", default=None)
    deputy: Optional[bool] = strawberry.field(description="Deputy role status\nStatus zástupce", default=False)
    startdate: Optional[datetime.datetime] = strawberry.field(description="Start datetime of role\nDatum začátku role", default=None)
    enddate: Optional[datetime.datetime] = strawberry.field(description="End datetime of role\nDatum ukončení role", default=None)
    createdby_id: strawberry.Private[IDType] = None
    rbacobject_id: strawberry.Private[IDType] = None

@strawberry.input(description="""Input for Delete of Role.""")
class RoleDeleteGQLModel:
    id: IDType = strawberry.field(description="Unique identifier\nUnikátní identifikátor")
    lastchange: datetime.datetime = strawberry.field(description="Timestamp of last change\nČasové razítko poslední změny")

@strawberry.input(description="Input for setting a deputy for the role")
class RoleDeputyGQLModel:
    deputy_role_id: IDType = strawberry.field(description="Primary key of the role for which the deputy will be assigned")
    user_id: IDType = strawberry.field(description="ID of the user who will act as deputy")
    enddate: datetime.datetime = strawberry.field(description="Date when the deputyship ends")
    id: typing.Optional[IDType] = strawberry.field(description="Primary key of the new role", default=None)
    startdate: typing.Optional[datetime.datetime] = strawberry.field(description="Date when the deputyship ends", default=None)
    deputy: strawberry.Private[bool] = True
    group_id: strawberry.Private[IDType] = None
    createdby_id: strawberry.Private[IDType] = None
    rbacobject_id: strawberry.Private[IDType] = None

class InsertRoleRbacProviderExtension(RbacProviderExtension):
    async def provide_rbac_object_id(self, source, info: ApplicationInfo, *args, **kwargs):
        input_params = next(iter(kwargs.values()), None)
        rbacobject_id = getattr(input_params, "group_id", MISSING)
        return rbacobject_id
   
class UpdateRolePermission(RBACPermission):
    message = "User is not allowed to update the role"
    async def has_permission(self, source, info: ApplicationInfo, role: RoleUpdateGQLModel) -> bool:
        adminRoleNames = ["administrátor"]
        allowedRoleNames = ["garant"]
        loader = RoleGQLModel.getLoader(info)
        rolerow = await loader.load(role.id)
        _role = await self.resolveUserRole(info, 
            rbacobject=rolerow.group_id, 
            adminRoleNames=adminRoleNames, 
            allowedRoleNames=allowedRoleNames)
        
        if not _role: return False
        return True

class InsertRolePermission(RBACPermission):
    message = "User is not allowed create new role"
    async def has_permission(self, source, info: ApplicationInfo, role: RoleInsertGQLModel) -> bool:
        adminRoleNames = ["administrátor"]
        allowedRoleNames = ["garant"]
        _role = await self.resolveUserRole(info, 
            rbacobject=role.group_id, 
            adminRoleNames=adminRoleNames, 
            allowedRoleNames=allowedRoleNames)
        
        if not _role: return False
        return True

@strawberry.interface(description="Mutations for roles")
class RoleMutations:
    @strawberry.mutation(
        description="""Updates a role.""",
        permission_classes=[
            OnlyForAuthentized, 
            # UpdateRolePermission
        ],
        extensions=[
            UserAccessControlExtension[UpdateError, RoleGQLModel](roles=["administrátor", "personalista"]),
            UserRoleProviderExtension[UpdateError, RoleGQLModel](),
            RbacProviderExtension[UpdateError, RoleGQLModel](),
            LoadDataExtension[UpdateError, RoleGQLModel]()
        ]
    )
    async def role_update(
        self, 
        info: ApplicationInfo, 
        role: RoleUpdateGQLModel,
        user_roles: typing.List[dict],
        rbacobject_id: IDType,
        db_row: typing.Any
    ) -> typing.Union[RoleGQLModel, UpdateError[RoleGQLModel]]:
        service = info.ServiceCtx.Services.RoleService
        return await service.ExecuteServiceMethod(
            service.UpdateEntity(ctx=info.ServiceCtx, entity=role),
            Error=service.CreateErrorCallback(ErrorClass=UpdateError[RoleGQLModel], code='f8c7b6e5-ca7f-4087-b1e2-91a2b3c4d5e6', location='role_update', _input=role, _entity=RoleGQLModel.from_dataclass(db_row)),
            OK=RoleGQLModel.from_dataclass,
        )


    @strawberry.mutation(
        description="""User with role sets deputy.""",
        permission_classes=[
            OnlyForAuthentized, 
            # InsertRolePermission
        ],
        extensions=[
            # UserAccessControlExtension[InsertError, RoleGQLModel](roles=["administrátor", "personalista"]),
            # UserRoleProviderExtension[InsertError, RoleGQLModel](),
            # RbacProviderExtension[InsertError, RoleGQLModel](),
            LoadDataExtension[InsertError, RoleGQLModel](primary_key_name="deputy_role_id")
        ]
    )
    async def role_create_deputy(
        self, 
        info: ApplicationInfo, 
        role: RoleDeputyGQLModel,
        # user_roles: typing.List[dict],
        # rbacobject_id: IDType,
        db_row: typing.Any
    ) -> typing.Union[RoleGQLModel, InsertError[RoleGQLModel]]:
        service = info.ServiceCtx.Services.RoleService
        return await service.ExecuteServiceMethod(
            service.CreateDeputy(ctx=info.ServiceCtx, entity=role, db_row=db_row),
            Error=service.CreateErrorCallback(ErrorClass=InsertError[RoleGQLModel], code='a9d8c7f6-db80-4198-c2f3-a2b3c4d5e6f7', location='role_create_deputy', _input=role),
            OK=RoleGQLModel.from_dataclass,
        )

    @strawberry.mutation(
        description="""Inserts a new role.""",
        permission_classes=[
            OnlyForAuthentized, 
            # InsertRolePermission
        ],
        extensions=[
            UserAccessControlExtension[InsertError, RoleGQLModel](roles=["administrátor", "personalista"]),
            UserRoleProviderExtension[InsertError, RoleGQLModel](),
            InsertRoleRbacProviderExtension[InsertError, RoleGQLModel](),
            
            # those two are replaced by one above
            # RbacProviderExtension[InsertError, RoleGQLModel](),
            # LoadDataExtension[InsertError, RoleGQLModel](
            #     getLoader=GroupGQLModel.getLoader,
            #     primary_key_name="group_id"
            # ),
        ]
    )
    async def role_insert(
        self, 
        info: ApplicationInfo, 
        role: RoleInsertGQLModel,
        user_roles: typing.List[dict],
        rbacobject_id: IDType,
    ) -> typing.Union[RoleGQLModel, InsertError[RoleGQLModel]]:
        service = info.ServiceCtx.Services.RoleService
        return await service.ExecuteServiceMethod(
            service.InsertRole(ctx=info.ServiceCtx, entity=role),
            Error=service.CreateErrorCallback(ErrorClass=InsertError[RoleGQLModel], code='b0e9d8a7-ec91-42a9-d3a4-b3c4d5e6f708', location='role_insert', _input=role),
            OK=RoleGQLModel.from_dataclass,
        )

    @strawberry.mutation(
        description="""Deletes a role. For disabling role use update role.""",
        permission_classes=[
            OnlyForAuthentized, 
            # OnlyForAdmins
        ],
        extensions=[
            UserAbsoluteAccessControlExtension[DeleteError, RoleGQLModel](roles=["superadmin"])
        ]
    )
    async def role_delete(
        self, 
        info: ApplicationInfo, 
        role: RoleDeleteGQLModel,
        user_roles: typing.List[dict]
    ) -> typing.Optional[DeleteError[RoleGQLModel]]:
        service = info.ServiceCtx.Services.RoleService
        return await service.ExecuteServiceMethod(
            service.DeleteEntity(ctx=info.ServiceCtx, entity=role),
            Error=service.CreateErrorCallback(ErrorClass=DeleteError[RoleGQLModel], code='c1f0e9b8-fda2-43b0-e4b5-c4d5e6f70819', location='role_delete', _input=role),
            OK=lambda result: None,
        )



    # @strawberry.mutation(
    #     description="Nastavit si zastupce"
    # )
    # async def role_set_deputy(self, info: strawberry.types.Info, role: RoleDeputyGQLModel) -> typing.Union[InsertError[RoleGQLModel], RoleGQLModel]:
    #     pass