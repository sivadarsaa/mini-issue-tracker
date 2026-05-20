import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_create_issue_sets_reporter_and_assignee(
    client: AsyncClient,
    create_authenticated_user,
    create_project,
    create_issue,
) -> None:
    owner = await create_authenticated_user(email="owner@example.com", username="owner")
    assignee = await create_authenticated_user(email="assignee@example.com", username="assignee")
    project = await create_project(headers=owner["headers"], name="Platform")
    await client.post(
        f"/projects/{project['id']}/members",
        json={"user_id": assignee["user"]["id"]},
        headers=owner["headers"],
    )

    issue = await create_issue(
        project_id=project["id"],
        headers=owner["headers"],
        title="Implement audit trail",
        description="Add issue event history.",
        status="TODO",
        priority="HIGH",
        assignee_id=assignee["user"]["id"],
    )

    assert issue["reporter"]["id"] == owner["user"]["id"]
    assert issue["assignee"]["id"] == assignee["user"]["id"]
    assert issue["status"] == "TODO"
    assert issue["priority"] == "HIGH"


@pytest.mark.asyncio
async def test_list_issues_supports_filtering_sorting_and_pagination(
    client: AsyncClient,
    create_authenticated_user,
    create_project,
    create_issue,
) -> None:
    owner = await create_authenticated_user(email="owner@example.com", username="owner")
    member = await create_authenticated_user(email="member@example.com", username="member")
    project = await create_project(headers=owner["headers"], name="API")
    await client.post(
        f"/projects/{project['id']}/members",
        json={"user_id": member["user"]["id"]},
        headers=owner["headers"],
    )

    await create_issue(
        project_id=project["id"],
        headers=owner["headers"],
        title="Old bug",
        status="DONE",
        priority="LOW",
        due_date="2026-05-20",
    )
    matching_issue = await create_issue(
        project_id=project["id"],
        headers=owner["headers"],
        title="Target issue",
        status="IN_PROGRESS",
        priority="CRITICAL",
        due_date="2026-05-25",
        assignee_id=member["user"]["id"],
    )
    await create_issue(
        project_id=project["id"],
        headers=owner["headers"],
        title="Future task",
        status="IN_PROGRESS",
        priority="HIGH",
        due_date="2026-06-10",
        assignee_id=member["user"]["id"],
    )

    response = await client.get(
        (
            f"/projects/{project['id']}/issues?"
            "status=IN_PROGRESS&priority=CRITICAL&"
            f"assignee_id={member['user']['id']}&due_before=2026-05-31&due_after=2026-05-21&"
            "sort_by=due_date&order=asc&page=1&page_size=1"
        ),
        headers=owner["headers"],
    )

    assert response.status_code == 200
    payload = response.json()
    assert payload["total"] == 1
    assert payload["page"] == 1
    assert payload["page_size"] == 1
    assert payload["data"][0]["id"] == matching_issue["id"]


@pytest.mark.asyncio
async def test_only_reporter_or_owner_can_archive_issue(
    client: AsyncClient,
    create_authenticated_user,
    create_project,
    create_issue,
) -> None:
    owner = await create_authenticated_user(email="owner@example.com", username="owner")
    reporter = await create_authenticated_user(email="reporter@example.com", username="reporter")
    other_member = await create_authenticated_user(email="other@example.com", username="other")
    project = await create_project(headers=owner["headers"], name="Ops")

    await client.post(
        f"/projects/{project['id']}/members",
        json={"user_id": reporter["user"]["id"]},
        headers=owner["headers"],
    )
    await client.post(
        f"/projects/{project['id']}/members",
        json={"user_id": other_member["user"]["id"]},
        headers=owner["headers"],
    )

    issue = await create_issue(
        project_id=project["id"],
        headers=reporter["headers"],
        title="Rotate credentials",
    )

    forbidden_delete = await client.delete(
        f"/projects/{project['id']}/issues/{issue['id']}",
        headers=other_member["headers"],
    )
    assert forbidden_delete.status_code == 403

    allowed_delete = await client.delete(
        f"/projects/{project['id']}/issues/{issue['id']}",
        headers=owner["headers"],
    )
    assert allowed_delete.status_code == 200

    detail_after_delete = await client.get(
        f"/projects/{project['id']}/issues/{issue['id']}",
        headers=owner["headers"],
    )
    assert detail_after_delete.status_code == 404


@pytest.mark.asyncio
async def test_non_member_issue_access_returns_403_not_404(
    client: AsyncClient,
    create_authenticated_user,
    create_project,
    create_issue,
) -> None:
    owner = await create_authenticated_user(email="owner@example.com", username="owner")
    outsider = await create_authenticated_user(email="outsider@example.com", username="outsider")
    project = await create_project(headers=owner["headers"], name="Backoffice")
    issue = await create_issue(project_id=project["id"], headers=owner["headers"], title="Review logs")

    response = await client.get(
        f"/projects/{project['id']}/issues/{issue['id']}",
        headers=outsider["headers"],
    )

    assert response.status_code == 403
    assert response.json()["error"]["code"] == "forbidden"


@pytest.mark.asyncio
async def test_archived_issues_are_excluded_from_normal_issue_lists(
    client: AsyncClient,
    create_authenticated_user,
    create_project,
    create_issue,
) -> None:
    owner = await create_authenticated_user(email="owner@example.com", username="owner")
    project = await create_project(headers=owner["headers"], name="Reporting")
    issue = await create_issue(project_id=project["id"], headers=owner["headers"], title="Old item")

    delete_response = await client.delete(
        f"/projects/{project['id']}/issues/{issue['id']}",
        headers=owner["headers"],
    )
    assert delete_response.status_code == 200

    list_response = await client.get(
        f"/projects/{project['id']}/issues",
        headers=owner["headers"],
    )
    assert list_response.status_code == 200
    assert list_response.json()["total"] == 0
    assert list_response.json()["data"] == []


@pytest.mark.asyncio
async def test_issue_sorting_supports_priority_and_status_orders(
    client: AsyncClient,
    create_authenticated_user,
    create_project,
    create_issue,
) -> None:
    owner = await create_authenticated_user(email="owner@example.com", username="owner")
    project = await create_project(headers=owner["headers"], name="Queue")

    low_issue = await create_issue(
        project_id=project["id"],
        headers=owner["headers"],
        title="Low",
        priority="LOW",
        status="DONE",
    )
    medium_issue = await create_issue(
        project_id=project["id"],
        headers=owner["headers"],
        title="Medium",
        priority="MEDIUM",
        status="IN_PROGRESS",
    )
    critical_issue = await create_issue(
        project_id=project["id"],
        headers=owner["headers"],
        title="Critical",
        priority="CRITICAL",
        status="TODO",
    )

    priority_response = await client.get(
        f"/projects/{project['id']}/issues?sort_by=priority&order=desc",
        headers=owner["headers"],
    )
    assert priority_response.status_code == 200
    assert [issue["id"] for issue in priority_response.json()["data"][:3]] == [
        critical_issue["id"],
        medium_issue["id"],
        low_issue["id"],
    ]

    status_response = await client.get(
        f"/projects/{project['id']}/issues?sort_by=status&order=asc",
        headers=owner["headers"],
    )
    assert status_response.status_code == 200
    assert [issue["id"] for issue in status_response.json()["data"][:3]] == [
        critical_issue["id"],
        medium_issue["id"],
        low_issue["id"],
    ]
