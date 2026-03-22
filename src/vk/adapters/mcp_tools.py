"""Shared MCP tool definitions — generated from core service methods."""

from __future__ import annotations

from typing import Any

from vk.client import VikunjaClient
from vk.config import get_config
from vk.formatting import to_json
from vk.services.attachments import AttachmentService
from vk.services.buckets import BucketService
from vk.services.comments import CommentService
from vk.services.labels import LabelService
from vk.services.projects import ProjectService
from vk.services.search import SearchService
from vk.services.tasks import TaskService


def _client() -> VikunjaClient:
    cfg = get_config()
    return VikunjaClient(cfg)


TOOL_DEFINITIONS: list[dict[str, Any]] = [
    {
        "name": "vk_project_list",
        "description": "List all Vikunja projects",
        "inputSchema": {"type": "object", "properties": {}},
    },
    {
        "name": "vk_project_get",
        "description": "Get a project by ID",
        "inputSchema": {
            "type": "object",
            "properties": {"project_id": {"type": "integer", "description": "Project ID"}},
            "required": ["project_id"],
        },
    },
    {
        "name": "vk_bucket_list",
        "description": "List buckets in a project kanban view",
        "inputSchema": {
            "type": "object",
            "properties": {
                "project_id": {"type": "integer", "description": "Project ID"},
                "view_id": {"type": "integer", "description": "View ID (optional, defaults to Kanban)"},
            },
            "required": ["project_id"],
        },
    },
    {
        "name": "vk_task_list",
        "description": "List tasks in a project",
        "inputSchema": {
            "type": "object",
            "properties": {
                "project_id": {"type": "integer", "description": "Project ID"},
                "done": {"type": "boolean", "description": "Filter by done status"},
            },
        },
    },
    {
        "name": "vk_task_get",
        "description": "Get a task by ID",
        "inputSchema": {
            "type": "object",
            "properties": {"task_id": {"type": "integer", "description": "Task ID"}},
            "required": ["task_id"],
        },
    },
    {
        "name": "vk_task_create",
        "description": "Create a new task",
        "inputSchema": {
            "type": "object",
            "properties": {
                "title": {"type": "string", "description": "Task title"},
                "project_id": {"type": "integer", "description": "Project ID"},
                "description": {"type": "string", "description": "Task description"},
                "priority": {"type": "integer", "description": "Priority (0-5)"},
                "due_date": {"type": "string", "description": "Due date (YYYY-MM-DD)"},
                "bucket_id": {"type": "integer", "description": "Bucket ID to place task in"},
            },
            "required": ["title", "project_id"],
        },
    },
    {
        "name": "vk_task_update",
        "description": "Update a task",
        "inputSchema": {
            "type": "object",
            "properties": {
                "task_id": {"type": "integer", "description": "Task ID"},
                "title": {"type": "string", "description": "New title"},
                "done": {"type": "boolean", "description": "Mark done/undone"},
                "priority": {"type": "integer", "description": "Priority (0-5)"},
                "due_date": {"type": "string", "description": "Due date (YYYY-MM-DD)"},
                "description": {"type": "string", "description": "Task description"},
            },
            "required": ["task_id"],
        },
    },
    {
        "name": "vk_task_move",
        "description": "Move a task to a bucket",
        "inputSchema": {
            "type": "object",
            "properties": {
                "task_id": {"type": "integer", "description": "Task ID"},
                "bucket_id": {"type": "integer", "description": "Target bucket ID"},
                "project_id": {"type": "integer", "description": "Project ID"},
                "view_id": {"type": "integer", "description": "View ID"},
            },
            "required": ["task_id", "bucket_id", "project_id", "view_id"],
        },
    },
    {
        "name": "vk_comment_list",
        "description": "List comments on a task",
        "inputSchema": {
            "type": "object",
            "properties": {"task_id": {"type": "integer", "description": "Task ID"}},
            "required": ["task_id"],
        },
    },
    {
        "name": "vk_comment_add",
        "description": "Add a comment to a task",
        "inputSchema": {
            "type": "object",
            "properties": {
                "task_id": {"type": "integer", "description": "Task ID"},
                "text": {"type": "string", "description": "Comment text"},
            },
            "required": ["task_id", "text"],
        },
    },
    {
        "name": "vk_attach_list",
        "description": "List attachments on a task",
        "inputSchema": {
            "type": "object",
            "properties": {"task_id": {"type": "integer", "description": "Task ID"}},
            "required": ["task_id"],
        },
    },
    {
        "name": "vk_attach_add",
        "description": "Attach a file to a task",
        "inputSchema": {
            "type": "object",
            "properties": {
                "task_id": {"type": "integer", "description": "Task ID"},
                "file_path": {"type": "string", "description": "Path to file"},
            },
            "required": ["task_id", "file_path"],
        },
    },
    {
        "name": "vk_search",
        "description": "Search tasks by keyword",
        "inputSchema": {
            "type": "object",
            "properties": {
                "query": {"type": "string", "description": "Search query"},
                "project_id": {"type": "integer", "description": "Limit to project"},
                "done": {"type": "boolean", "description": "Filter by done status"},
            },
            "required": ["query"],
        },
    },
    {
        "name": "vk_label_list",
        "description": "List all labels",
        "inputSchema": {"type": "object", "properties": {}},
    },
    {
        "name": "vk_label_create",
        "description": "Create a label",
        "inputSchema": {
            "type": "object",
            "properties": {
                "title": {"type": "string", "description": "Label title"},
                "hex_color": {"type": "string", "description": "Hex color"},
            },
            "required": ["title"],
        },
    },
]


def handle_tool_call(name: str, args: dict[str, Any]) -> str:
    """Execute a tool call and return JSON result."""
    client = _client()

    if name == "vk_project_list":
        svc = ProjectService(client)
        return to_json(svc.list())

    elif name == "vk_project_get":
        svc = ProjectService(client)
        return to_json(svc.get(args["project_id"]))

    elif name == "vk_bucket_list":
        project_id = args["project_id"]
        view_id = args.get("view_id")
        if view_id is None:
            psvc = ProjectService(client)
            view = psvc.resolve_kanban_view(project_id)
            view_id = view.id
        svc = BucketService(client)
        return to_json(svc.list(project_id, view_id))

    elif name == "vk_task_list":
        svc = TaskService(client)
        return to_json(svc.list(
            project_id=args.get("project_id"),
            done=args.get("done"),
        ))

    elif name == "vk_task_get":
        svc = TaskService(client)
        return to_json(svc.get(args["task_id"]))

    elif name == "vk_task_create":
        svc = TaskService(client)
        return to_json(svc.create(
            title=args["title"],
            project_id=args["project_id"],
            description=args.get("description", ""),
            priority=args.get("priority", 0),
            due_date=args.get("due_date", ""),
            bucket_id=args.get("bucket_id", 0),
        ))

    elif name == "vk_task_update":
        svc = TaskService(client)
        return to_json(svc.update(
            args["task_id"],
            title=args.get("title"),
            done=args.get("done"),
            priority=args.get("priority"),
            due_date=args.get("due_date"),
            description=args.get("description"),
        ))

    elif name == "vk_task_move":
        svc = TaskService(client)
        svc.move(args["task_id"], args["bucket_id"], args["project_id"], args["view_id"])
        return '{"status": "ok"}'

    elif name == "vk_comment_list":
        svc = CommentService(client)
        return to_json(svc.list(args["task_id"]))

    elif name == "vk_comment_add":
        svc = CommentService(client)
        return to_json(svc.add(args["task_id"], args["text"]))

    elif name == "vk_attach_list":
        svc = AttachmentService(client)
        return to_json(svc.list(args["task_id"]))

    elif name == "vk_attach_add":
        svc = AttachmentService(client)
        return to_json(svc.add(args["task_id"], args["file_path"]))

    elif name == "vk_search":
        svc = SearchService(client)
        return to_json(svc.search(
            args["query"],
            project_id=args.get("project_id"),
            done=args.get("done"),
        ))

    elif name == "vk_label_list":
        svc = LabelService(client)
        return to_json(svc.list())

    elif name == "vk_label_create":
        svc = LabelService(client)
        return to_json(svc.create(args["title"], hex_color=args.get("hex_color", "")))

    else:
        return f'{{"error": "Unknown tool: {name}"}}'
