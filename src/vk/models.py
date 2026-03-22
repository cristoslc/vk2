"""Domain dataclasses for Vikunja resources."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime


@dataclass
class Project:
    id: int
    title: str
    description: str = ""
    is_archived: bool = False
    created: datetime | None = None
    updated: datetime | None = None

    @classmethod
    def from_api(cls, data: dict) -> Project:
        return cls(
            id=data["id"],
            title=data["title"],
            description=data.get("description", ""),
            is_archived=data.get("is_archived", False),
            created=_parse_dt(data.get("created")),
            updated=_parse_dt(data.get("updated")),
        )


@dataclass
class Bucket:
    id: int
    title: str
    project_id: int = 0
    view_id: int = 0
    limit: int = 0
    count: int = 0

    @classmethod
    def from_api(cls, data: dict) -> Bucket:
        return cls(
            id=data["id"],
            title=data["title"],
            project_id=data.get("project_id", 0),
            view_id=data.get("project_view_id", 0),
            limit=data.get("limit", 0),
            count=data.get("count", 0),
        )


@dataclass
class Task:
    id: int
    title: str
    project_id: int = 0
    description: str = ""
    done: bool = False
    priority: int = 0
    due_date: datetime | None = None
    bucket_id: int = 0
    labels: list[Label] = field(default_factory=list)
    created: datetime | None = None
    updated: datetime | None = None

    @classmethod
    def from_api(cls, data: dict) -> Task:
        labels = [Label.from_api(l) for l in data.get("labels", []) or []]
        return cls(
            id=data["id"],
            title=data["title"],
            project_id=data.get("project_id", 0),
            description=data.get("description", ""),
            done=data.get("done", False),
            priority=data.get("priority", 0),
            due_date=_parse_dt(data.get("due_date")),
            bucket_id=data.get("bucket_id", 0),
            labels=labels,
            created=_parse_dt(data.get("created")),
            updated=_parse_dt(data.get("updated")),
        )


@dataclass
class Comment:
    id: int
    comment: str
    task_id: int = 0
    author_id: int = 0
    created: datetime | None = None

    @classmethod
    def from_api(cls, data: dict) -> Comment:
        author = data.get("author", {}) or {}
        return cls(
            id=data["id"],
            comment=data.get("comment", ""),
            task_id=data.get("task_id", 0),
            author_id=author.get("id", 0),
            created=_parse_dt(data.get("created")),
        )


@dataclass
class Attachment:
    id: int
    task_id: int
    file_name: str = ""
    file_size: int = 0
    created: datetime | None = None

    @classmethod
    def from_api(cls, data: dict) -> Attachment:
        file_info = data.get("file", {}) or {}
        return cls(
            id=data["id"],
            task_id=data.get("task_id", 0),
            file_name=file_info.get("name", ""),
            file_size=file_info.get("size", 0),
            created=_parse_dt(data.get("created")),
        )


@dataclass
class Label:
    id: int
    title: str
    hex_color: str = ""
    created: datetime | None = None

    @classmethod
    def from_api(cls, data: dict) -> Label:
        return cls(
            id=data["id"],
            title=data["title"],
            hex_color=data.get("hex_color", ""),
            created=_parse_dt(data.get("created")),
        )


@dataclass
class View:
    id: int
    title: str
    project_id: int = 0
    view_kind: int = 0
    default_bucket_id: int = 0
    done_bucket_id: int = 0

    @classmethod
    def from_api(cls, data: dict) -> View:
        return cls(
            id=data["id"],
            title=data["title"],
            project_id=data.get("project_id", 0),
            view_kind=data.get("view_kind", 0),
            default_bucket_id=data.get("default_bucket_id", 0),
            done_bucket_id=data.get("done_bucket_id", 0),
        )


def _parse_dt(value: str | None) -> datetime | None:
    if not value or value == "0001-01-01T00:00:00Z":
        return None
    try:
        return datetime.fromisoformat(value.replace("Z", "+00:00"))
    except (ValueError, AttributeError):
        return None
