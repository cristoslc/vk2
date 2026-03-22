"""Shared test fixtures — mock Vikunja client."""

from __future__ import annotations

from unittest.mock import MagicMock

import pytest

from vk.client import VikunjaClient
from vk.config import Config


@pytest.fixture
def mock_config() -> Config:
    cfg = Config(url="http://localhost:3456", token="tk_test_token")
    cfg._resolved = True
    return cfg


@pytest.fixture
def mock_client(mock_config: Config) -> MagicMock:
    """A MagicMock that mimics VikunjaClient."""
    client = MagicMock(spec=VikunjaClient)
    client.base_url = mock_config.url
    client.token = mock_config.token
    return client


# --- Sample API response data ---

SAMPLE_PROJECT = {
    "id": 1,
    "title": "Household Tasks",
    "description": "Family task board",
    "is_archived": False,
    "created": "2024-01-01T00:00:00Z",
    "updated": "2024-01-01T00:00:00Z",
}

SAMPLE_TASK = {
    "id": 42,
    "title": "Pay electric bill",
    "project_id": 1,
    "description": "Due by end of month",
    "done": False,
    "priority": 2,
    "due_date": "2024-02-28T00:00:00Z",
    "bucket_id": 3,
    "labels": [{"id": 1, "title": "bills", "hex_color": "ff0000"}],
    "created": "2024-01-15T00:00:00Z",
    "updated": "2024-01-20T00:00:00Z",
}

SAMPLE_BUCKET = {
    "id": 3,
    "title": "Do Now",
    "project_id": 1,
    "project_view_id": 5,
    "limit": 0,
    "count": 4,
}

SAMPLE_COMMENT = {
    "id": 10,
    "comment": "Called the utility company",
    "task_id": 42,
    "author": {"id": 1, "username": "admin"},
    "created": "2024-01-16T00:00:00Z",
}

SAMPLE_VIEW = {
    "id": 5,
    "title": "Kanban",
    "project_id": 1,
    "view_kind": 3,
    "default_bucket_id": 1,
    "done_bucket_id": 4,
}

SAMPLE_LABEL = {
    "id": 1,
    "title": "bills",
    "hex_color": "ff0000",
    "created": "2024-01-01T00:00:00Z",
}
