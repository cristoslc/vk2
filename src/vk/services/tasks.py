"""Task management service."""

from __future__ import annotations

from datetime import datetime

from vk.client import VikunjaClient
from vk.models import Task


class TaskService:
    def __init__(self, client: VikunjaClient) -> None:
        self.client = client

    def list(
        self,
        project_id: int | None = None,
        done: bool | None = None,
        page: int | None = None,
    ) -> list[Task]:
        """List tasks, optionally filtered by project and done status."""
        params: dict = {}
        if done is not None:
            filter_value = "done = true" if done else "done = false"
            params["filter"] = filter_value

        if project_id:
            path = f"/projects/{project_id}/tasks"
        else:
            path = "/tasks/all"

        if page is not None:
            data = self.client.get(path, params={**params, "page": page})
            if isinstance(data, list):
                return [Task.from_api(t) for t in data]
            return []

        data = self.client.get_all(path, params=params)
        return [Task.from_api(t) for t in data]

    def get(self, task_id: int) -> Task:
        """Get a task by ID."""
        data = self.client.get(f"/tasks/{task_id}")
        return Task.from_api(data)

    def create(
        self,
        title: str,
        project_id: int,
        *,
        description: str = "",
        priority: int = 0,
        due_date: str = "",
        bucket_id: int = 0,
    ) -> Task:
        """Create a new task in a project."""
        body: dict = {"title": title}
        if description:
            body["description"] = description
        if priority:
            body["priority"] = priority
        if due_date:
            body["due_date"] = _normalize_date(due_date)
        data = self.client.put(f"/projects/{project_id}/tasks", json=body)
        task = Task.from_api(data)

        # If a bucket was specified, move the task there
        if bucket_id:
            self.move(task.id, bucket_id, project_id)

        return task

    def update(
        self,
        task_id: int,
        *,
        title: str | None = None,
        done: bool | None = None,
        priority: int | None = None,
        due_date: str | None = None,
        description: str | None = None,
    ) -> Task:
        """Update a task's fields."""
        body: dict = {}
        if title is not None:
            body["title"] = title
        if done is not None:
            body["done"] = done
        if priority is not None:
            body["priority"] = priority
        if due_date is not None:
            body["due_date"] = _normalize_date(due_date)
        if description is not None:
            body["description"] = description
        data = self.client.post(f"/tasks/{task_id}", json=body)
        return Task.from_api(data)

    def move(
        self,
        task_id: int,
        bucket_id: int,
        project_id: int,
        view_id: int | None = None,
    ) -> None:
        """Move a task to a bucket in a project view."""
        if view_id is None:
            # We need the view_id — caller should provide it
            # For now, this will be resolved by the adapter layer
            raise ValueError("view_id is required for task move")
        self.client.post(
            f"/projects/{project_id}/views/{view_id}/buckets/{bucket_id}/tasks",
            json={"task_id": task_id},
        )

    def delete(self, task_id: int) -> None:
        """Delete a task."""
        self.client.delete(f"/tasks/{task_id}")


def _normalize_date(date_str: str) -> str:
    """Normalize a date string to ISO format."""
    if "T" in date_str:
        return date_str
    try:
        dt = datetime.strptime(date_str, "%Y-%m-%d")
        return dt.strftime("%Y-%m-%dT00:00:00Z")
    except ValueError:
        return date_str
