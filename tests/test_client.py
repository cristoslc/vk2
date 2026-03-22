"""Tests for VikunjaClient."""

from __future__ import annotations

import pytest
import responses

from vk.client import VikunjaClient, VikunjaAPIError
from vk.config import Config


@pytest.fixture
def client() -> VikunjaClient:
    cfg = Config(url="http://localhost:3456", token="tk_test")
    cfg._resolved = True
    return VikunjaClient(cfg)


@responses.activate
def test_get(client: VikunjaClient) -> None:
    responses.add(
        responses.GET,
        "http://localhost:3456/api/v1/projects/1",
        json={"id": 1, "title": "Test"},
        status=200,
    )
    result = client.get("/projects/1")
    assert result["id"] == 1


@responses.activate
def test_get_all_pagination(client: VikunjaClient) -> None:
    responses.add(
        responses.GET,
        "http://localhost:3456/api/v1/projects",
        json=[{"id": 1, "title": "A"}],
        status=200,
        headers={"x-pagination-total-pages": "2"},
    )
    responses.add(
        responses.GET,
        "http://localhost:3456/api/v1/projects",
        json=[{"id": 2, "title": "B"}],
        status=200,
        headers={"x-pagination-total-pages": "2"},
    )
    result = client.get_all("/projects")
    assert len(result) == 2


@responses.activate
def test_error_handling(client: VikunjaClient) -> None:
    responses.add(
        responses.GET,
        "http://localhost:3456/api/v1/tasks/999",
        json={"message": "not found", "code": 404},
        status=404,
    )
    with pytest.raises(VikunjaAPIError) as exc_info:
        client.get("/tasks/999")
    assert exc_info.value.status_code == 404


@responses.activate
def test_put(client: VikunjaClient) -> None:
    responses.add(
        responses.PUT,
        "http://localhost:3456/api/v1/projects",
        json={"id": 3, "title": "New"},
        status=200,
    )
    result = client.put("/projects", json={"title": "New"})
    assert result["id"] == 3


@responses.activate
def test_post(client: VikunjaClient) -> None:
    responses.add(
        responses.POST,
        "http://localhost:3456/api/v1/tasks/1",
        json={"id": 1, "title": "Updated", "done": True},
        status=200,
    )
    result = client.post("/tasks/1", json={"done": True})
    assert result["done"] is True


@responses.activate
def test_delete(client: VikunjaClient) -> None:
    responses.add(
        responses.DELETE,
        "http://localhost:3456/api/v1/tasks/1",
        status=204,
    )
    result = client.delete("/tasks/1")
    assert result is None
