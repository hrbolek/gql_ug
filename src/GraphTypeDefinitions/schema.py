from src.GraphTypeDefinitions.schema_factory import create_readonly_schema, create_schema

schema = create_schema()
readonlyschema = create_readonly_schema()

__all__ = ['schema', 'readonlyschema']
