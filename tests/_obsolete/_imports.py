import types

import gql_ug

GraphTypeDefinitions: types.ModuleType = src.GraphTypeDefinitions
DBDefinitions: types.ModuleType = src.DBDefinitions
Dataloaders: types.ModuleType = src.Dataloaders
DBFeeder: types.ModuleType = src.DBDefinitions.seed

# schema = GraphTypeDefinitions.schema

from src.GraphTypeDefinitions import schema