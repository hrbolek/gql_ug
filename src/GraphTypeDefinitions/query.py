import strawberry

from src.GraphTypeDefinitions.Domain_UG import Query_Domain_UG
from src.GraphTypeDefinitions.Domain_State import Query_Domain_State


@strawberry.type(description='Root query')
class Query(Query_Domain_UG, Query_Domain_State):
    pass
