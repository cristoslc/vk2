"""Bucket management service."""

from __future__ import annotations

from vk.client import VikunjaClient
from vk.models import Bucket


class BucketService:
    def __init__(self, client: VikunjaClient) -> None:
        self.client = client

    def list(self, project_id: int, view_id: int) -> list[Bucket]:
        """List buckets for a project view."""
        data = self.client.get_all(f"/projects/{project_id}/views/{view_id}/buckets")
        return [Bucket.from_api(b) for b in data]

    def create(self, project_id: int, view_id: int, title: str) -> Bucket:
        """Create a new bucket in a project view."""
        data = self.client.put(
            f"/projects/{project_id}/views/{view_id}/buckets",
            json={"title": title},
        )
        return Bucket.from_api(data)

    def resolve_by_name(
        self, project_id: int, view_id: int, name: str
    ) -> Bucket:
        """Resolve a bucket by title (case-insensitive)."""
        buckets = self.list(project_id, view_id)
        matches = [b for b in buckets if b.title.lower() == name.lower()]
        if len(matches) == 1:
            return matches[0]
        if not matches:
            raise ValueError(
                f"No bucket matching '{name}'. Available: {[b.title for b in buckets]}"
            )
        raise ValueError(
            f"Ambiguous bucket '{name}'. Matches: {[b.title for b in matches]}"
        )
