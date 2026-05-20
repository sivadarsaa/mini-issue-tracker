import pytest
from httpx import AsyncClient

from app.core.security import verify_password
from app.models.user import User


@pytest.mark.asyncio
async def test_register_user_returns_user_profile(client: AsyncClient) -> None:
    response = await client.post(
        "/auth/register",
        json={
            "email": "alex@example.com",
            "username": "alex",
            "password": "StrongPass123",
        },
    )

    assert response.status_code == 201
    payload = response.json()
    assert payload["email"] == "alex@example.com"
    assert payload["username"] == "alex"
    assert payload["id"]


@pytest.mark.asyncio
async def test_register_hashes_password_in_database(client: AsyncClient) -> None:
    password = "StrongPass123"
    response = await client.post(
        "/auth/register",
        json={
            "email": "hash@example.com",
            "username": "hashuser",
            "password": password,
        },
    )

    assert response.status_code == 201
    user = await User.get(email="hash@example.com")
    assert user.password_hash != password
    assert verify_password(password, user.password_hash) is True


@pytest.mark.asyncio
async def test_register_rejects_duplicate_email_and_username(
    client: AsyncClient,
    create_authenticated_user,
) -> None:
    await create_authenticated_user(email="alex@example.com", username="alex")

    duplicate_email = await client.post(
        "/auth/register",
        json={
            "email": "alex@example.com",
            "username": "alex2",
            "password": "StrongPass123",
        },
    )
    duplicate_username = await client.post(
        "/auth/register",
        json={
            "email": "alex2@example.com",
            "username": "alex",
            "password": "StrongPass123",
        },
    )

    assert duplicate_email.status_code == 409
    assert duplicate_email.json()["error"]["code"] == "conflict"
    assert duplicate_username.status_code == 409
    assert duplicate_username.json()["error"]["code"] == "conflict"


@pytest.mark.asyncio
async def test_login_and_get_current_user(
    client: AsyncClient,
    create_authenticated_user,
) -> None:
    created = await create_authenticated_user(email="jules@example.com", username="jules")

    login_response = await client.post(
        "/auth/login",
        json={"email": "jules@example.com", "password": created["password"]},
    )
    assert login_response.status_code == 200
    token_payload = login_response.json()
    assert token_payload["access_token"]

    me_response = await client.get(
        "/users/me",
        headers={"Authorization": f"Bearer {token_payload['access_token']}"},
    )
    assert me_response.status_code == 200
    assert me_response.json()["email"] == "jules@example.com"


@pytest.mark.asyncio
async def test_users_me_requires_authentication(client: AsyncClient) -> None:
    response = await client.get("/users/me")

    assert response.status_code == 401
    assert response.json()["error"]["code"] == "unauthorized"
    assert response.headers["www-authenticate"] == "Bearer"


@pytest.mark.asyncio
async def test_invalid_token_returns_401(client: AsyncClient) -> None:
    response = await client.get(
        "/users/me",
        headers={"Authorization": "Bearer definitely-invalid-token"},
    )

    assert response.status_code == 401
    assert response.json()["error"]["code"] == "unauthorized"
    assert response.headers["www-authenticate"] == "Bearer"


@pytest.mark.asyncio
async def test_login_rejects_invalid_password(
    client: AsyncClient,
    create_authenticated_user,
) -> None:
    await create_authenticated_user(email="maya@example.com", username="maya")

    response = await client.post(
        "/auth/login",
        json={"email": "maya@example.com", "password": "WrongPass123"},
    )

    assert response.status_code == 401
    assert response.json()["error"]["code"] == "unauthorized"
