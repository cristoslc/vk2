"""Tests for SearchService."""

from unittest.mock import MagicMock

from vk.services.search import SearchService
from tests.conftest import SAMPLE_TASK


def test_search(mock_client: MagicMock) -> None:
    mock_client.get_all.return_value = [SAMPLE_TASK]
    svc = SearchService(mock_client)
    results = svc.search("electric")
    assert len(results) == 1
    assert results[0].title == "Pay electric bill"


def test_search_with_project(mock_client: MagicMock) -> None:
    mock_client.get_all.return_value = [SAMPLE_TASK]
    svc = SearchService(mock_client)
    results = svc.search("electric", project_id=1)
    assert len(results) == 1
    mock_client.get_all.assert_called_once()
