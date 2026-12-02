from __future__ import annotations

import typing

import strawberry

from src.ServiceDefinitions.ServiceContext import ServiceContext


class ApplicationInfo(strawberry.Info):
    """Strawberry ``Info`` used by every resolver in this project.

    It adds typed accessors for the per-operation ``ServiceContext`` so that
    resolvers do not have to reach into a loosely typed ``info.context`` dict.
    """

    @property
    def ServiceCtx(self) -> ServiceContext:
        context = self.context

        service_ctx = getattr(context, 'ServiceCtx', None)
        if isinstance(service_ctx, ServiceContext):
            return service_ctx

        if isinstance(context, ServiceContext):
            return context

        if isinstance(context, dict):
            service_ctx = context.get('ServiceCtx') or context.get('service_ctx')
            if isinstance(service_ctx, ServiceContext):
                return service_ctx

        raise RuntimeError('GraphQL context does not contain ServiceContext')

    @property
    def loaders(self):
        try:
            return self.ServiceCtx.loaders
        except RuntimeError:
            context = self.context
            get = getattr(context, 'get', None)
            loaders = get('loaders') if get is not None else None
            if loaders is None:
                raise
            return loaders

    @property
    def user(self) -> typing.Any:
        try:
            return self.ServiceCtx.user
        except RuntimeError:
            context = self.context
            get = getattr(context, 'get', None)
            return get('user') if get is not None else None
