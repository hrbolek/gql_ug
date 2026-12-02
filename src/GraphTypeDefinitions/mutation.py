import strawberry

from src.GraphTypeDefinitions.Domain_UG import Mutation_Domain_UG
from src.GraphTypeDefinitions.Domain_State import Mutation_Domain_State


@strawberry.type(description='Root mutation')
class Mutation(Mutation_Domain_UG, Mutation_Domain_State):
    pass
