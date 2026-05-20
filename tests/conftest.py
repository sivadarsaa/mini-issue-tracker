import asyncio
import os
from collections.abc import AsyncIterator, Awaitable, Callable
from pathlib import Path
from typing import Any

import pytest
import pytest_asyncio
from asgi_lifespan import LifespanManager
from dotenv import load_dotenv
from httpx import ASGITransport, AsyncClient
from tortoise import connections

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")

os.environ["DATABASE_URL"] = os.getenv(
    "TEST_DATABASE_URL",
    os.getenv(
        "DATABASE_URL",
        "postgres://issue_tracker_user:replace-with-a-local-development-password@localhost:5432/issue_tracker_test",
    ),
)
os.environ["SECRET_KEY"] = os.getenv(
    "SECRET_KEY",
    "test-secret-key-that-is-at-least-thirty-two-characters",
)
os.environ["ACCESS_TOKEN_EXPIRE_MINUTES"] = os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "60")
os.environ["ALGORITHM"] = os.getenv("ALGORITHM", "HS256")
os.environ["TESTING"] = "true"

from app.main import app  # noqa: E402


@pytest.fixture(scope="session")
def event_loop_policy() -> asyncio.AbstractEventLoopPolicy:
    return asyncio.WindowsSelectorEventLoopPolicy()


@pytest_asyncio.fixture
async def client() -> AsyncIterator[AsyncClient]:
    async with LifespanManager(app):
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://testserver") as async_client:
            yield async_client


@pytest_asyncio.fixture(autouse=True)
async def reset_database(client: AsyncClient) -> AsyncIterator[None]:
    connection = connections.get("default")
    await connection.execute_script(
        """
        TRUNCATE TABLE
            "issue_activities",
            "issues",
            "project_members",
            "projects",
            "users"
        RESTART IDENTITY CASCADE;
        """
    )
    yield
    await connection.execute_script(
        """
        TRUNCATE TABLE
            "issue_activities",
            "issues",
            "project_members",
            "projects",
            "users"
        RESTART IDENTITY CASCADE;
        """
    )


@pytest_asyncio.fixture
async def create_authenticated_user(
    client: AsyncClient,
) -> Callable[..., Awaitable[dict[str, Any]]]:
    async def _create_authenticated_user(
        *,
        email: str,
        username: str,
        password: str = "StrongPass123",
    ) -> dict[str, Any]:
        response = await client.post(
            "/auth/register",
            json={"email": email, "username": username, "password": password},
        )
        assert response.status_code == 201, response.text
        payload = response.json()
        login_response = await client.post(
            "/auth/login",
            json={"email": email, "password": password},
        )
        assert login_response.status_code == 200, login_response.text
        token = login_response.json()["access_token"]
        return {
            "user": payload,
            "token": token,
            "headers": {"Authorization": f"Bearer {token}"},
            "password": password,
        }

    return _create_authenticated_user


@pytest_asyncio.fixture
async def create_project(
    client: AsyncClient,
) -> Callable[..., Awaitable[dict[str, Any]]]:
    async def _create_project(*, headers: dict[str, str], name: str, description: str = "") -> dict[str, Any]:
        response = await client.post(
            "/projects",
            json={"name": name, "description": description},
            headers=headers,
        )
        assert response.status_code == 201, response.text
        return response.json()

    return _create_project


@pytest_asyncio.fixture
async def create_issue(
    client: AsyncClient,
) -> Callable[..., Awaitable[dict[str, Any]]]:
    async def _create_issue(
        *,
        project_id: str,
        headers: dict[str, str],
        title: str,
        description: str = "",
        status: str = "TODO",
        priority: str = "MEDIUM",
        due_date: str | None = None,
        assignee_id: str | None = None,
    ) -> dict[str, Any]:
        payload: dict[str, Any] = {
            "title": title,
            "description": description,
            "status": status,
            "priority": priority,
            "due_date": due_date,
            "assignee_id": assignee_id,
        }
        response = await client.post(
            f"/projects/{project_id}/issues",
            json=payload,
            headers=headers,
        )
        assert response.status_code == 201, response.text
        return response.json()

    return _create_issue
