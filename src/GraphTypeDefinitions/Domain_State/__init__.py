import strawberry

from .StateGQLModel import (
    StateGQLModel,
    StateMachineGQLModel,
    StateTransitionGQLModel,
    StateDataAccessType,
    StateQueries,
    StateMachineQueries,
    StateTransitionsQueries,
    StateMutations,
    StateMachineMutations,
    StateTransitionMutations,
)


@strawberry.interface(description='State domain queries')
class Query_Domain_State(
    StateMachineQueries,
    StateQueries,
    StateTransitionsQueries,
):
    pass


@strawberry.interface(description='State domain mutations')
class Mutation_Domain_State(
    StateMutations,
    StateMachineMutations,
    StateTransitionMutations,
):
    pass


__all__ = [
    'StateGQLModel',
    'StateMachineGQLModel',
    'StateTransitionGQLModel',
    'StateDataAccessType',
    'Query_Domain_State',
    'Mutation_Domain_State',
]
