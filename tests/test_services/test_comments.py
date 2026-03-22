"""Tests for CommentService."""

from unittest.mock import MagicMock

from vk.services.comments import CommentService
from tests.conftest import SAMPLE_COMMENT


def test_list_comments(mock_client: MagicMock) -> None:
    mock_client.get_all.return_value = [SAMPLE_COMMENT]
    svc = CommentService(mock_client)
    comments = svc.list(42)
    assert len(comments) == 1
    assert comments[0].comment == "Called the utility company"


def test_add_comment(mock_client: MagicMock) -> None:
    mock_client.put.return_value = SAMPLE_COMMENT
    svc = CommentService(mock_client)
    c = svc.add(42, "Called the utility company")
    assert c.id == 10
    mock_client.put.assert_called_once_with(
        "/tasks/42/comments",
        json={"comment": "Called the utility company"},
    )
