"""Project management service."""

from __future__ import annotations

from vk.client import VikunjaClient
from vk.models import Project, View


class ProjectService:
    def __init__(self, client: VikunjaClient) -> None:
        self.client = client

    def list(self) -> list[Project]:
        """List all projects."""
        data = self.client.get_all("/projects")
        return [Project.from_api(p) for p in data]

    def get(self, project_id: int) -> Project:
        """Get a project by ID."""
        data = self.client.get(f"/projects/{project_id}")
        return Project.from_api(data)

    def create(self, title: str, description: str = "") -> Project:
        """Create a new project."""
        data = self.client.put("/projects", json={"title": title, "description": description})
        return Project.from_api(data)

    def resolve_by_name(self, name: str) -> Project:
        """Resolve a project by title (case-insensitive). Raises ValueError on ambiguity."""
        projects = self.list()
        matches = [p for p in projects if p.title.lower() == name.lower()]
        if len(matches) == 1:
            return matches[0]
        if not matches:
            # Try substring match
            matches = [p for p in projects if name.lower() in p.title.lower()]
        if len(matches) == 1:
            return matches[0]
        if not matches:
            raise ValueError(f"No project matching '{name}'. Available: {[p.title for p in projects]}")
        raise ValueError(f"Ambiguous project '{name}'. Matches: {[p.title for p in matches]}")

    def list_views(self, project_id: int) -> list[View]:
        """List views for a project."""
        data = self.client.get_all(f"/projects/{project_id}/views")
        return [View.from_api(v) for v in data]

    def resolve_kanban_view(self, project_id: int, view_name: str = "Kanban") -> View:
        """Find the kanban view for a project."""
        views = self.list_views(project_id)
        # Try exact name match first
        for v in views:
            if v.title.lower() == view_name.lower():
                return v
        # Fall back to first kanban-type view (view_kind=3 is kanban)
        for v in views:
            if v.view_kind == 3:
                return v
        raise ValueError(f"No kanban view found for project {project_id}")
