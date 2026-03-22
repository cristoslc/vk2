"""Output formatting for CLI and MCP adapters."""

from __future__ import annotations

import json
from dataclasses import asdict
from datetime import datetime
from typing import Any


def to_json(obj: Any) -> str:
    """Serialize a domain object or list to JSON."""
    if isinstance(obj, list):
        return json.dumps([_serialize(item) for item in obj], indent=2)
    return json.dumps(_serialize(obj), indent=2)


def format_task(task: Any, compact: bool = True) -> str:
    if not compact:
        return to_json(task)
    parts = []
    status = "[x]" if task.done else "[ ]"
    parts.append(f"{status} #{task.id} {task.title}")
    if task.priority:
        parts.append(f"  P{task.priority}")
    if task.due_date:
        parts.append(f"  due:{_fmt_date(task.due_date)}")
    if task.labels:
        label_str = ", ".join(l.title for l in task.labels)
        parts.append(f"  [{label_str}]")
    if task.description:
        desc = task.description[:80]
        if len(task.description) > 80:
            desc += "..."
        parts.append(f"  {desc}")
    return "\n".join(parts)


def format_task_list(tasks: list, compact: bool = True) -> str:
    if not compact:
        return to_json(tasks)
    if not tasks:
        return "No tasks found."
    return "\n\n".join(format_task(t) for t in tasks)


def format_project(project: Any, compact: bool = True) -> str:
    if not compact:
        return to_json(project)
    archived = " (archived)" if project.is_archived else ""
    return f"#{project.id} {project.title}{archived}"


def format_project_list(projects: list, compact: bool = True) -> str:
    if not compact:
        return to_json(projects)
    if not projects:
        return "No projects found."
    return "\n".join(format_project(p) for p in projects)


def format_bucket(bucket: Any, compact: bool = True) -> str:
    if not compact:
        return to_json(bucket)
    limit_str = f" (limit: {bucket.limit})" if bucket.limit else ""
    return f"#{bucket.id} {bucket.title} [{bucket.count} tasks]{limit_str}"


def format_bucket_list(buckets: list, compact: bool = True) -> str:
    if not compact:
        return to_json(buckets)
    if not buckets:
        return "No buckets found."
    return "\n".join(format_bucket(b) for b in buckets)


def format_comment(comment: Any, compact: bool = True) -> str:
    if not compact:
        return to_json(comment)
    date = _fmt_date(comment.created) if comment.created else "?"
    return f"[{date}] {comment.comment}"


def format_comment_list(comments: list, compact: bool = True) -> str:
    if not compact:
        return to_json(comments)
    if not comments:
        return "No comments."
    return "\n\n".join(format_comment(c) for c in comments)


def format_attachment(att: Any, compact: bool = True) -> str:
    if not compact:
        return to_json(att)
    size = _fmt_size(att.file_size)
    return f"#{att.id} {att.file_name} ({size})"


def format_attachment_list(attachments: list, compact: bool = True) -> str:
    if not compact:
        return to_json(attachments)
    if not attachments:
        return "No attachments."
    return "\n".join(format_attachment(a) for a in attachments)


def format_label(label: Any, compact: bool = True) -> str:
    if not compact:
        return to_json(label)
    color = f" {label.hex_color}" if label.hex_color else ""
    return f"#{label.id} {label.title}{color}"


def format_label_list(labels: list, compact: bool = True) -> str:
    if not compact:
        return to_json(labels)
    if not labels:
        return "No labels."
    return "\n".join(format_label(l) for l in labels)


def _serialize(obj: Any) -> Any:
    if hasattr(obj, "__dataclass_fields__"):
        d = asdict(obj)
        return {k: _serialize(v) for k, v in d.items()}
    if isinstance(obj, datetime):
        return obj.isoformat()
    return obj


def _fmt_date(dt: datetime | None) -> str:
    if dt is None:
        return ""
    return dt.strftime("%Y-%m-%d")


def _fmt_size(size: int) -> str:
    for unit in ("B", "KB", "MB", "GB"):
        if size < 1024:
            return f"{size}{unit}"
        size //= 1024
    return f"{size}TB"
