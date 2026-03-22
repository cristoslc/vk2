"""Tests for LabelService."""

from unittest.mock import MagicMock

from vk.services.labels import LabelService
from tests.conftest import SAMPLE_LABEL


def test_list_labels(mock_client: MagicMock) -> None:
    mock_client.get_all.return_value = [SAMPLE_LABEL]
    svc = LabelService(mock_client)
    labels = svc.list()
    assert len(labels) == 1
    assert labels[0].title == "bills"


def test_create_label(mock_client: MagicMock) -> None:
    mock_client.put.return_value = SAMPLE_LABEL
    svc = LabelService(mock_client)
    label = svc.create("bills", hex_color="ff0000")
    assert label.title == "bills"
