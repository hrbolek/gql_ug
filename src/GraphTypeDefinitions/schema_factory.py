from __future__ import annotations

import os
import typing

import strawberry
from strawberry.extensions import ParserCache, ValidationCache
from strawberry.schema.config import StrawberryConfig

from src.GraphTypeDefinitions.ApplicationInfo import ApplicationInfo
from src.GraphTypeDefinitions.BaseGQLModel import IDType, Relation
from src.GraphTypeDefinitions.default_resolver import gql_default_resolver
from src.GraphTypeDefinitions.mutation import Mutation
from src.GraphTypeDefinitions.query import Query
from src.GraphTypeDefinitions.SessionCommitExtension import SessionCommitExtension
from src.GraphTypeDefinitions.Domain_UG import (
    RBACObjectGQLModel,
    RBACStateObjectGQLModel,
)
from src.GraphTypeDefinitions.Domain_State import StateGQLModel


ExtensionSpec = typing.Any


def get_production_extensions() -> list[ExtensionSpec]:
    """Return production schema extensions.

    Keep this in one place so tests can build the same schema with a fake
    WhoAmI extension instead of calling the external UG microservice.
    """

    from uoishelpers.gqlpermissions.ApplyPermissionCheckRoleDirectiveMixin import PermissionCheckRoleDirective
    from uoishelpers.gqlpermissions.RolePermissionSchemaExtension import RolePermissionSchemaExtension
    from uoishelpers.schema import PrometheusExtension, ProfilingExtension

    from src.GraphTypeDefinitions.UGWhoAmIExtension import UGWhoAmIExtension

    extensions: list[ExtensionSpec] = [
        SessionCommitExtension,
        UGWhoAmIExtension,
        RolePermissionSchemaExtension,
        PrometheusExtension(prefix="prom"),
        ParserCache(1000),
        ValidationCache(1000),
    ]

    if os.getenv("PROFILING", None) in ["True", "true", True]:
        print("ProfilingExtension is enabled")
        extensions.insert(0, ProfilingExtension)

    return extensions


def create_schema(
    *,
    extensions: list[ExtensionSpec] | None = None,
    include_cache_extensions: bool = False,
):
    """Create Strawberry federation schema.

    Parameters
    ----------
    extensions:
        Exact extension list to use.  When omitted, production extensions are
        used, including the real WhoAmIExtension.
    include_cache_extensions:
        Convenience flag for tests that pass their own extension list but still
        want ParserCache and ValidationCache appended.
    """

    from uoishelpers.gqlpermissions.ApplyPermissionCheckRoleDirectiveMixin import PermissionCheckRoleDirective

    selected_extensions = list(extensions) if extensions is not None else get_production_extensions()

    if include_cache_extensions:
        selected_extensions.extend([
            ParserCache(1000),
            ValidationCache(1000),
        ])

    return strawberry.federation.Schema(
        query=Query,
        mutation=Mutation,
        types=[RBACObjectGQLModel, RBACStateObjectGQLModel, StateGQLModel, IDType],
        config=StrawberryConfig(
            default_resolver=gql_default_resolver,
            info_class=ApplicationInfo,
        ),
        extensions=selected_extensions,
        schema_directives=[Relation, PermissionCheckRoleDirective],
    )


def create_readonly_schema():
    """Schema used by UGWhoAmIExtension for internal ``me`` queries."""
    return strawberry.federation.Schema(
        query=Query,
        types=[RBACObjectGQLModel, IDType],
        config=StrawberryConfig(
            default_resolver=gql_default_resolver,
            info_class=ApplicationInfo,
        ),
    )
