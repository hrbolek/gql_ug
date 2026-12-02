import logging
import logging.handlers
import os
import socket

from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.responses import FileResponse
from strawberry.fastapi import GraphQLRouter

from src.DBDefinitions import ComposeConnectionString
from src.DBDefinitions.runtime import Database, DatabaseSettings
from src.DBDefinitions.seed import backupDB
from src.GraphTypeDefinitions.GraphQLContext import GraphQLContext
from src.GraphTypeDefinitions.schema import schema


# region logging setup

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s.%(msecs)03d\t%(levelname)s:\t%(message)s',
    datefmt='%Y-%m-%dT%I:%M:%S')
SYSLOGHOST = os.getenv("SYSLOGHOST", None)
if SYSLOGHOST is not None:
    [address, strport, *_] = SYSLOGHOST.split(':')
    assert len(_) == 0, f"SYSLOGHOST {SYSLOGHOST} has unexpected structure, try `localhost:514` or similar (514 is UDP port)"
    port = int(strport)
    my_logger = logging.getLogger()
    my_logger.setLevel(logging.INFO)
    handler = logging.handlers.SysLogHandler(address=(address, port), socktype=socket.SOCK_DGRAM)
    my_logger.addHandler(handler)

# endregion

# region DB setup

connectionString = ComposeConnectionString()


def database_settings() -> DatabaseSettings:
    return DatabaseSettings(
        connection_string=connectionString,
        make_drop=os.getenv("DEMODATA", None) in ["True", "true"],
        make_up=True,
        seed_data=True,
    )


async def RunOnceAndReturnSessionMaker():
    """Inicializuje asynchronni db engine, databazi a vraci asynchronni SessionMaker.

    DatabaseRuntime je singleton, takze opakovana volani vraci jiz inicializovany
    session maker.
    """
    logging.info(f'starting engine for "{connectionString}"')
    session_maker = await Database().start(database_settings())
    logging.info("all done")
    return session_maker

# endregion

# region API endpoints


async def get_context(request: Request):
    return GraphQLContext(
        request=request,
        session_maker_factory=RunOnceAndReturnSessionMaker,
    )


@asynccontextmanager
async def lifespan(app: FastAPI):
    initializedEngine = await RunOnceAndReturnSessionMaker()
    try:
        yield
    finally:
        await backupDB(initializedEngine)
        await Database().stop()


app = FastAPI(lifespan=lifespan)

from prometheus_fastapi_instrumentator import Instrumentator
Instrumentator().instrument(app, metric_namespace="gql_ug").expose(app, endpoint="/metrics")

graphql_app = GraphQLRouter(
    schema,
    context_getter=get_context
)

app.include_router(graphql_app, prefix="/gql")


@app.get("/voyager", response_class=FileResponse)
async def voyager():
    return os.path.realpath("./src/Htmls/voyager.html")


@app.get("/doc", response_class=FileResponse)
async def doc():
    return os.path.realpath("./src/Htmls/liveschema.html")


@app.get("/ui", response_class=FileResponse)
async def ui():
    return os.path.realpath("./src/Htmls/livedata.html")


@app.get("/test", response_class=FileResponse)
async def test():
    return os.path.realpath("./src/Htmls/tests.html")


logging.info("All initialization is done")

# endregion

# region ENV setup tests


def envAssertDefined(name, default=None):
    result = os.getenv(name, None)
    assert result is not None, f"{name} environment variable must be explicitly defined"
    return result


DEMO = envAssertDefined("DEMO", None)
JWTPUBLICKEYURL = envAssertDefined("JWTPUBLICKEYURL", None)
JWTRESOLVEUSERPATHURL = envAssertDefined("JWTRESOLVEUSERPATHURL", None)
print(f"DEMO = {DEMO} is type {type(DEMO)}")
assert (DEMO in ["True", "true", "False", "false"]), "DEMO environment variable can have only `True` or `False` values"
DEMO = DEMO in ["True", "true"]

if DEMO:
    print("####################################################")
    print("#                                                  #")
    print("# RUNNING IN DEMO                                  #")
    print("#                                                  #")
    print("####################################################")

    logging.info("####################################################")
    logging.info("#                                                  #")
    logging.info("# RUNNING IN DEMO                                  #")
    logging.info("#                                                  #")
    logging.info("####################################################")
else:
    print("####################################################")
    print("#                                                  #")
    print("# RUNNING DEPLOYMENT                               #")
    print("#                                                  #")
    print("####################################################")

    logging.info("####################################################")
    logging.info("#                                                  #")
    logging.info("# RUNNING DEPLOYMENT                               #")
    logging.info("#                                                  #")
    logging.info("####################################################")

logging.info(f"DEMO = {DEMO}")
logging.info(f"SYSLOGHOST = {SYSLOGHOST}")
logging.info(f"JWTPUBLICKEYURL = {JWTPUBLICKEYURL}")
logging.info(f"JWTRESOLVEUSERPATHURL = {JWTRESOLVEUSERPATHURL}")
# endregion
