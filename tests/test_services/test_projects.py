"""Tests for ProjectService."""

from unittest.mock import MagicMock

from vk.services.projects import ProjectService
from tests.conftest import SAMPLE_PROJECT, SAMPLE_VIEW


def test_list_projects(mock_client: MagicMock) -> None:
    mock_client.get_all.return_value = [SAMPLE_PROJECT]
    svc = ProjectService(mock_client)
    projects = svc.list()
    assert len(projects) == 1
    assert projects[0].title == "Household Tasks"


def test_get_project(mock_client: MagicMock) -> None:
    mock_client.get.return_value = SAMPLE_PROJECT
    svc = ProjectService(mock_client)
    p = svc.get(1)
    assert p.id == 1


def test_resolve_by_name(mock_client: MagicMock) -> None:
    mock_client.get_all.return_value = [SAMPLE_PROJECT]
    svc = ProjectService(mock_client)
    p = svc.resolve_by_name("household tasks")
    assert p.id == 1


def test_resolve_kanban_view(mock_client: MagicMock) -> None:
    mock_client.get_all.return_value = [SAMPLE_VIEW]
    svc = ProjectService(mock_client)
    view = svc.resolve_kanban_view(1)
    assert view.id == 5
    assert view.view_kind == 3
