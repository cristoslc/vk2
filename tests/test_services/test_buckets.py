"""Tests for BucketService."""

from unittest.mock import MagicMock

import pytest

from vk.services.buckets import BucketService
from tests.conftest import SAMPLE_BUCKET


def test_list_buckets(mock_client: MagicMock) -> None:
    mock_client.get_all.return_value = [SAMPLE_BUCKET]
    svc = BucketService(mock_client)
    buckets = svc.list(1, 5)
    assert len(buckets) == 1
    assert buckets[0].title == "Do Now"


def test_resolve_by_name(mock_client: MagicMock) -> None:
    mock_client.get_all.return_value = [SAMPLE_BUCKET]
    svc = BucketService(mock_client)
    b = svc.resolve_by_name(1, 5, "do now")
    assert b.id == 3


def test_resolve_by_name_not_found(mock_client: MagicMock) -> None:
    mock_client.get_all.return_value = [SAMPLE_BUCKET]
    svc = BucketService(mock_client)
    with pytest.raises(ValueError, match="No bucket matching"):
        svc.resolve_by_name(1, 5, "nonexistent")
