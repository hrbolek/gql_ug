from __future__ import annotations

import os

import aiohttp
import graphql
import strawberry
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from starlette.requests import Request

from uoishelpers.authenticationMiddleware import createAuthentizationSentinel
from uoishelpers.schema import WhoAmIExtension


JWTPUBLICKEYURL = os.environ.get("JWTPUBLICKEYURL", "http://localhost:8000/oauth/publickey")
JWTRESOLVEUSERPATHURL = os.environ.get("JWTRESOLVEUSERPATHURL", "http://localhost:8000/oauth/userinfo")


class Item(BaseModel):
    query: str
    variables: dict = {}
    operationName: str = None


me_query = """{
  me {
    id
    fullname
    email
    roles(where: {valid: {_eq: true}}, limit: 1000) {
      valid
      group { id name }
      roletype { id name }
    }
  }
}"""


class UGWhoAmIExtension(WhoAmIExtension):
    """UG specific WhoAmI extension.

    Resolves the acting user against the UG subgraph and stores it in the
    GraphQL context under the ``user`` key. It also exposes ``ug_client`` so
    other subgraphs can query UG through the same authenticated channel.
    """

    def __init__(self, *, execution_context=None):
        """Create the extension.

        Strawberry instantiates extensions without arguments and assigns
        ``execution_context`` afterwards (see ``Schema.execute``). The keyword
        argument is accepted for compatibility with both the old positional
        signature and the current keyword-only one.
        """
        self.execution_context = execution_context
        self.sentinel = createAuthentizationSentinel(
            queriesWOAuthentization=[],
            JWTPUBLICKEY=JWTPUBLICKEYURL,
            JWTRESOLVEUSERPATH=JWTRESOLVEUSERPATHURL,
            onAuthenticationError=lambda item: JSONResponse(
                {"data": None, "errors": ["Unauthenticated", item.query, f"{item.variables}"]},
                status_code=401,
            ),
        )

    async def ug_query(self, query, variables={}, is_UGWhoAmIExtension=False):
        await self.authorize()
        context = self.execution_context.context
        if is_UGWhoAmIExtension:
            print("is_UGWhoAmIExtension")
        else:
            print("not is_UGWhoAmIExtension")
        print(f"query for gql_ug with \n{query}\nvariables\n{variables}")

        from src.GraphTypeDefinitions.schema import readonlyschema

        result = await readonlyschema.execute(query=query, variable_values=variables, context_value=context)
        result = strawberry.asdict(result)
        return result

    async def authorize(self):
        user = self.execution_context.context.get("user")
        if user is not None:
            return
        request = self.execution_context.context.get("request")
        item = Item(variables={}, query="")
        await self.sentinel(request, item)

    async def on_execute(self):
        from graphql import print_ast

        query_sdl = "{\n  _service {\n    sdl\n  }\n}"
        queries = [
            query_sdl,
            "{\n  __schema {\n    types {\n      name\n    }\n  }\n}",
            "query __ApolloGetServiceDefinition__ {\n  _service {\n    sdl\n  }\n}",
            """query __ApolloGetServiceDefinition__ {
  _service {
    sdl
  }
}""",
        ]

        graphql_document = self.execution_context.graphql_document
        query_str = print_ast(graphql_document)
        to_pass = query_str in queries

        context = self.execution_context
        context.context["ug_client"] = self.ug_query
        context.context["query_str"] = query_str

        if not to_pass:
            whoami = await self.ug_query(query=me_query, is_UGWhoAmIExtension=True)
            data = whoami.get("data", None)
            if data is None:
                raise graphql.GraphQLError(
                    "UGWhoAmIExtension: Unauthenticated",
                    extensions={
                        "code": "dc7c8f84-c726-43dc-a99b-f373942326cd",
                        "details": "You are not logged in",
                    },
                )
            user = data.get("me", None)
            if user is None:
                raise graphql.GraphQLError(
                    "UGWhoAmIExtension: Unauthenticated",
                    extensions={
                        "code": "dc7c8f84-c726-43dc-a99b-f373942326cd",
                        "details": "You are not logged in",
                    },
                )
            context.context["user"] = user

        yield


__all__ = ['UGWhoAmIExtension', 'Item', 'me_query']
