import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_create_project_adds_owner_as_member(
    client: AsyncClient,
    create_authenticated_user,
    create_project,
) -> None:
    owner = await create_authenticated_user(email="owner@example.com", username="owner")

    project = await create_project(
        headers=owner["headers"],
        name="Payments",
        description="Payments team work.",
    )

    assert project["name"] == "Payments"
    assert project["owner"]["id"] == owner["user"]["id"]
    assert {member["id"] for member in project["members"]} == {owner["user"]["id"]}


@pytest.mark.asyncio
async def test_list_projects_returns_owned_and_member_projects(
    client: AsyncClient,
    create_authenticated_user,
    create_project,
) -> None:
    owner = await create_authenticated_user(email="owner@example.com", username="owner")
    member = await create_authenticated_user(email="member@example.com", username="member")
    outsider = await create_authenticated_user(email="outsider@example.com", username="outsider")

    owned_project = await create_project(headers=member["headers"], name="Member Owned")
    shared_project = await create_project(headers=owner["headers"], name="Shared Project")
    await client.post(
        f"/projects/{shared_project['id']}/members",
        json={"user_id": member["user"]["id"]},
        headers=owner["headers"],
    )
    await create_project(headers=outsider["headers"], name="Hidden Project")

    response = await client.get("/projects?page=1&page_size=20", headers=member["headers"])

    assert response.status_code == 200
    payload = response.json()
    assert payload["total"] == 2
    assert {project["name"] for project in payload["data"]} == {
        "Member Owned",
        "Shared Project",
    }
    assert owned_project["id"] in {project["id"] for project in payload["data"]}


@pytest.mark.asyncio
async def test_project_detail_returns_403_for_non_member(
    client: AsyncClient,
    create_authenticated_user,
    create_project,
) -> None:
    owner = await create_authenticated_user(email="owner@example.com", username="owner")
    outsider = await create_authenticated_user(email="outsider@example.com", username="outsider")
    project = await create_project(headers=owner["headers"], name="Internal")

    response = await client.get(f"/projects/{project['id']}", headers=outsider["headers"])

    assert response.status_code == 403
    assert response.json()["error"]["code"] == "forbidden"


@pytest.mark.asyncio
async def test_only_owner_can_manage_members(
    client: AsyncClient,
    create_authenticated_user,
    create_project,
) -> None:
    owner = await create_authenticated_user(email="owner@example.com", username="owner")
    member = await create_authenticated_user(email="member@example.com", username="member")
    target = await create_authenticated_user(email="target@example.com", username="target")
    project = await create_project(headers=owner["headers"], name="Infra")

    add_by_non_owner = await client.post(
        f"/projects/{project['id']}/members",
        json={"user_id": target["user"]["id"]},
        headers=member["headers"],
    )
    assert add_by_non_owner.status_code == 403

    add_by_owner = await client.post(
        f"/projects/{project['id']}/members",
        json={"user_id": member["user"]["id"]},
        headers=owner["headers"],
    )
    assert add_by_owner.status_code == 201

    remove_by_non_owner = await client.delete(
        f"/projects/{project['id']}/members/{member['user']['id']}",
        headers=member["headers"],
    )
    assert remove_by_non_owner.status_code == 403

    remove_by_owner = await client.delete(
        f"/projects/{project['id']}/members/{member['user']['id']}",
        headers=owner["headers"],
    )
    assert remove_by_owner.status_code == 200
    assert {user["id"] for user in remove_by_owner.json()["members"]} == {owner["user"]["id"]}


@pytest.mark.asyncio
async def test_projects_list_uses_default_pagination_and_enforces_max_page_size(
    client: AsyncClient,
    create_authenticated_user,
    create_project,
) -> None:
    owner = await create_authenticated_user(email="owner@example.com", username="owner")
    for index in range(25):
        await create_project(headers=owner["headers"], name=f"Project {index}")

    default_page = await client.get("/projects?page=1", headers=owner["headers"])
    assert default_page.status_code == 200
    payload = default_page.json()
    assert payload["page"] == 1
    assert payload["page_size"] == 20
    assert len(payload["data"]) == 20
    assert payload["total"] == 25

    too_large = await client.get("/projects?page=1&page_size=101", headers=owner["headers"])
    assert too_large.status_code == 422
    assert too_large.json()["error"]["code"] == "validation_error"
