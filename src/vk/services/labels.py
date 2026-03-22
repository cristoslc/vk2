"""Label service."""

from __future__ import annotations

from vk.client import VikunjaClient
from vk.models import Label


class LabelService:
    def __init__(self, client: VikunjaClient) -> None:
        self.client = client

    def list(self) -> list[Label]:
        """List all labels."""
        data = self.client.get_all("/labels")
        return [Label.from_api(l) for l in data]

    def create(self, title: str, hex_color: str = "") -> Label:
        """Create a new label."""
        body: dict = {"title": title}
        if hex_color:
            body["hex_color"] = hex_color
        data = self.client.put("/labels", json=body)
        return Label.from_api(data)
