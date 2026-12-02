import strawberry

from .UserGQLModel import UserGQLModel, UserQueries, UserMutations
from .GroupGQLModel import GroupGQLModel, GroupQueries, GroupMutations
from .GroupTypeGQLModel import GroupTypeGQLModel, GroupTypeQueries, GroupTypeMutations
from .MembershipGQLModel import MembershipGQLModel, MembershipQueries, MembershipMutations
from .RoleGQLModel import RoleGQLModel, RoleQueries, RoleMutations
from .RoleTypeGQLModel import RoleTypeGQLModel, RoleTypeQueries, RoleTypeMutations
from .RoleTypeListGQLModel import RoleTypeListGQLModel
from .RBACObjectGQLModel import (
    RBACObjectGQLModel,
    RBACObjectGQLInterface,
    RBACStateObjectGQLModel,
    RBACMutations,
)


@strawberry.interface(description='UG domain queries')
class Query_Domain_UG(
    GroupQueries,
    GroupTypeQueries,
    UserQueries,
    MembershipQueries,
    RoleQueries,
    RoleTypeQueries,
):
    from .RBACObjectGQLModel import rbac_by_id
    from .RoleTypeListGQLModel import role_type_list_by_id


@strawberry.interface(description='UG domain mutations')
class Mutation_Domain_UG(
    GroupMutations,
    GroupTypeMutations,
    UserMutations,
    MembershipMutations,
    RoleMutations,
    RoleTypeMutations,
    RBACMutations,
):
    from .RoleTypeListGQLModel import (
        role_type_list_add as role_type_list_add_role,
        role_type_list_remove as role_type_list_remove_role,
        role_type_list_insert,
    )


__all__ = [
    'UserGQLModel',
    'GroupGQLModel',
    'GroupTypeGQLModel',
    'MembershipGQLModel',
    'RoleGQLModel',
    'RoleTypeGQLModel',
    'RoleTypeListGQLModel',
    'RBACObjectGQLModel',
    'RBACObjectGQLInterface',
    'RBACStateObjectGQLModel',
    'Query_Domain_UG',
    'Mutation_Domain_UG',
]
