"""Search service."""

from __future__ import annotations

from vk.client import VikunjaClient
from vk.models import Task


class SearchService:
    def __init__(self, client: VikunjaClient) -> None:
        self.client = client

    def search(
        self,
        query: str,
        project_id: int | None = None,
        done: bool | None = None,
    ) -> list[Task]:
        """Search tasks by keyword."""
        params: dict = {"s": query}
        if done is not None:
            filter_value = "done = true" if done else "done = false"
            params["filter"] = filter_value
        if project_id:
            data = self.client.get_all(f"/projects/{project_id}/tasks", params=params)
        else:
            data = self.client.get_all("/tasks/all", params=params)
        return [Task.from_api(t) for t in data]
