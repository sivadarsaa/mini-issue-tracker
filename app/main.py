from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.exceptions import RequestValidationError
from starlette.exceptions import HTTPException as StarletteHTTPException

from app.core.exceptions import (
    APIException,
    api_exception_handler,
    http_exception_handler,
    unhandled_exception_handler,
    validation_exception_handler,
)
from app.database import close_db, init_db
from app.routers.activity import router as activity_router
from app.routers.auth import router as auth_router
from app.routers.issues import router as issues_router
from app.routers.projects import router as projects_router
from app.routers.users import router as users_router


@asynccontextmanager
async def lifespan(_: FastAPI):
    await init_db()
    yield
    await close_db()


app = FastAPI(
    title="Mini Issue Tracker API",
    version="0.1.0",
    description=(
        "A production-quality lightweight issue tracking backend with JWT authentication, "
        "project membership, issue lifecycle management, and append-only activity history."
    ),
    lifespan=lifespan,
    openapi_tags=[
        {"name": "Authentication", "description": "Registration and login endpoints."},
        {"name": "Users", "description": "Authenticated user profile endpoints."},
        {"name": "Projects", "description": "Project management and membership operations."},
        {"name": "Issues", "description": "Issue creation, retrieval, filtering, updates, and archival."},
        {"name": "Activity", "description": "Append-only issue activity history."},
    ],
)

app.add_exception_handler(APIException, api_exception_handler)
app.add_exception_handler(StarletteHTTPException, http_exception_handler)
app.add_exception_handler(RequestValidationError, validation_exception_handler)
app.add_exception_handler(Exception, unhandled_exception_handler)

app.include_router(auth_router)
app.include_router(users_router)
app.include_router(projects_router)
app.include_router(issues_router)
app.include_router(activity_router)
