import dataclasses
import typing

from src.Dataloaders import LoaderMap

if typing.TYPE_CHECKING:
    from src.ServiceDefinitions.Domain_UG.UserService import UserService as _UserService
    from src.ServiceDefinitions.Domain_UG.GroupService import GroupService as _GroupService
    from src.ServiceDefinitions.Domain_UG.GroupTypeService import GroupTypeService as _GroupTypeService
    from src.ServiceDefinitions.Domain_UG.MembershipService import MembershipService as _MembershipService
    from src.ServiceDefinitions.Domain_UG.RoleService import RoleService as _RoleService
    from src.ServiceDefinitions.Domain_UG.RoleTypeService import RoleTypeService as _RoleTypeService
    from src.ServiceDefinitions.Domain_UG.RoleTypeListService import RoleTypeListService as _RoleTypeListService
    from src.ServiceDefinitions.Domain_UG.RBACObjectService import RBACObjectService as _RBACObjectService
    from src.ServiceDefinitions.Domain_State.StateService import StateService as _StateService
    from src.ServiceDefinitions.Domain_State.StateMachineService import StateMachineService as _StateMachineService
    from src.ServiceDefinitions.Domain_State.StateTransitionService import StateTransitionService as _StateTransitionService


@dataclasses.dataclass(frozen=True)
class ServiceRegistry:
    @property
    def UserService(self) -> type['_UserService']:
        from src.ServiceDefinitions.Domain_UG.UserService import UserService
        return UserService

    @property
    def GroupService(self) -> type['_GroupService']:
        from src.ServiceDefinitions.Domain_UG.GroupService import GroupService
        return GroupService

    @property
    def GroupTypeService(self) -> type['_GroupTypeService']:
        from src.ServiceDefinitions.Domain_UG.GroupTypeService import GroupTypeService
        return GroupTypeService

    @property
    def MembershipService(self) -> type['_MembershipService']:
        from src.ServiceDefinitions.Domain_UG.MembershipService import MembershipService
        return MembershipService

    @property
    def RoleService(self) -> type['_RoleService']:
        from src.ServiceDefinitions.Domain_UG.RoleService import RoleService
        return RoleService

    @property
    def RoleTypeService(self) -> type['_RoleTypeService']:
        from src.ServiceDefinitions.Domain_UG.RoleTypeService import RoleTypeService
        return RoleTypeService

    @property
    def RoleTypeListService(self) -> type['_RoleTypeListService']:
        from src.ServiceDefinitions.Domain_UG.RoleTypeListService import RoleTypeListService
        return RoleTypeListService

    @property
    def RBACObjectService(self) -> type['_RBACObjectService']:
        from src.ServiceDefinitions.Domain_UG.RBACObjectService import RBACObjectService
        return RBACObjectService

    @property
    def StateService(self) -> type['_StateService']:
        from src.ServiceDefinitions.Domain_State.StateService import StateService
        return StateService

    @property
    def StateMachineService(self) -> type['_StateMachineService']:
        from src.ServiceDefinitions.Domain_State.StateMachineService import StateMachineService
        return StateMachineService

    @property
    def StateTransitionService(self) -> type['_StateTransitionService']:
        from src.ServiceDefinitions.Domain_State.StateTransitionService import StateTransitionService
        return StateTransitionService


SERVICES = ServiceRegistry()


@dataclasses.dataclass
class ServiceContext:
    loaders: LoaderMap
    user: typing.Any = None
    ug_client: typing.Callable[..., typing.Awaitable[typing.Any]] | None = None
    request: typing.Any = None
    session: typing.Any = None
    Services: ServiceRegistry = SERVICES

    # uoishelpers helpers commonly expect info.context to behave like a dict
    # with at least the key "loaders". Keeping these methods lets us pass a
    # typed ServiceContext directly as Strawberry context.
    @property
    def context(self) -> "ServiceContext":
        """``uoishelpers`` input models call ``info.context``; expose self."""
        return self

    def __getitem__(self, key: str) -> typing.Any:
        return getattr(self, key)

    def get(self, key: str, default: typing.Any = None) -> typing.Any:
        return getattr(self, key, default)

    def __contains__(self, key: str) -> bool:
        return hasattr(self, key)
