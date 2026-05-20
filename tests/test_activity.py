import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_issue_updates_create_activity_logs_for_tracked_fields(
    client: AsyncClient,
    create_authenticated_user,
    create_project,
    create_issue,
) -> None:
    owner = await create_authenticated_user(email="owner@example.com", username="owner")
    assignee = await create_authenticated_user(email="assignee@example.com", username="assignee")
    project = await create_project(headers=owner["headers"], name="Search")
    await client.post(
        f"/projects/{project['id']}/members",
        json={"user_id": assignee["user"]["id"]},
        headers=owner["headers"],
    )

    issue = await create_issue(
        project_id=project["id"],
        headers=owner["headers"],
        title="Tune indexing",
        description="Initial description",
    )

    update_response = await client.patch(
        f"/projects/{project['id']}/issues/{issue['id']}",
        json={
            "title": "Tune indexing pipeline",
            "description": "Updated description",
            "status": "IN_PROGRESS",
            "priority": "CRITICAL",
            "assignee_id": assignee["user"]["id"],
            "due_date": "2026-06-15",
        },
        headers=owner["headers"],
    )
    assert update_response.status_code == 200

    activity_response = await client.get(
        f"/projects/{project['id']}/issues/{issue['id']}/activity?page=1&page_size=10",
        headers=owner["headers"],
    )

    assert activity_response.status_code == 200
    payload = activity_response.json()
    assert payload["total"] == 5
    assert {entry["field"] for entry in payload["data"]} == {
        "title",
        "description",
        "status",
        "priority",
        "assignee",
    }
    activity_by_field = {entry["field"]: entry for entry in payload["data"]}
    assert activity_by_field["title"]["old_value"] == "Tune indexing"
    assert activity_by_field["title"]["new_value"] == "Tune indexing pipeline"
    assert activity_by_field["description"]["old_value"] == "Initial description"
    assert activity_by_field["description"]["new_value"] == "Updated description"
    assert activity_by_field["status"]["old_value"] == "TODO"
    assert activity_by_field["status"]["new_value"] == "IN_PROGRESS"
    assert activity_by_field["priority"]["old_value"] == "MEDIUM"
    assert activity_by_field["priority"]["new_value"] == "CRITICAL"


@pytest.mark.asyncio
async def test_activity_endpoint_is_newest_first_paginated_and_permissioned(
    client: AsyncClient,
    create_authenticated_user,
    create_project,
    create_issue,
) -> None:
    owner = await create_authenticated_user(email="owner@example.com", username="owner")
    outsider = await create_authenticated_user(email="outsider@example.com", username="outsider")
    project = await create_project(headers=owner["headers"], name="Core")
    issue = await create_issue(project_id=project["id"], headers=owner["headers"], title="Improve cache")

    first_update = await client.patch(
        f"/projects/{project['id']}/issues/{issue['id']}",
        json={"status": "IN_PROGRESS"},
        headers=owner["headers"],
    )
    assert first_update.status_code == 200

    second_update = await client.patch(
        f"/projects/{project['id']}/issues/{issue['id']}",
        json={"priority": "HIGH", "title": "Improve cache invalidation"},
        headers=owner["headers"],
    )
    assert second_update.status_code == 200

    activity_page = await client.get(
        f"/projects/{project['id']}/issues/{issue['id']}/activity?page=1&page_size=2",
        headers=owner["headers"],
    )
    assert activity_page.status_code == 200
    payload = activity_page.json()
    assert payload["total"] == 3
    assert len(payload["data"]) == 2
    assert payload["data"][0]["field"] in {"priority", "title"}

    forbidden = await client.get(
        f"/projects/{project['id']}/issues/{issue['id']}/activity",
        headers=outsider["headers"],
    )
    assert forbidden.status_code == 403
