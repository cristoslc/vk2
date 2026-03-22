"""Tests for TaskService."""

from unittest.mock import MagicMock

from vk.services.tasks import TaskService
from tests.conftest import SAMPLE_TASK


def test_list_tasks(mock_client: MagicMock) -> None:
    mock_client.get_all.return_value = [SAMPLE_TASK]
    svc = TaskService(mock_client)
    tasks = svc.list(project_id=1)
    assert len(tasks) == 1
    assert tasks[0].id == 42
    assert tasks[0].title == "Pay electric bill"
    mock_client.get_all.assert_called_once()


def test_get_task(mock_client: MagicMock) -> None:
    mock_client.get.return_value = SAMPLE_TASK
    svc = TaskService(mock_client)
    task = svc.get(42)
    assert task.id == 42
    assert task.priority == 2
    assert task.done is False


def test_create_task(mock_client: MagicMock) -> None:
    mock_client.put.return_value = SAMPLE_TASK
    svc = TaskService(mock_client)
    task = svc.create(title="Pay electric bill", project_id=1)
    assert task.title == "Pay electric bill"
    mock_client.put.assert_called_once()


def test_update_task(mock_client: MagicMock) -> None:
    updated = {**SAMPLE_TASK, "done": True}
    mock_client.post.return_value = updated
    svc = TaskService(mock_client)
    task = svc.update(42, done=True)
    assert task.done is True


def test_delete_task(mock_client: MagicMock) -> None:
    mock_client.delete.return_value = None
    svc = TaskService(mock_client)
    svc.delete(42)
    mock_client.delete.assert_called_once_with("/tasks/42")
