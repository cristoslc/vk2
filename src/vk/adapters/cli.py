"""Click CLI adapter for vk."""

from __future__ import annotations

import json
import sys

import click

from vk.client import VikunjaClient
from vk.config import get_config
from vk.formatting import (
    format_attachment_list,
    format_bucket_list,
    format_comment,
    format_comment_list,
    format_label,
    format_label_list,
    format_project,
    format_project_list,
    format_task,
    format_task_list,
    to_json,
)
from vk.services.attachments import AttachmentService
from vk.services.auth import AuthService
from vk.services.buckets import BucketService
from vk.services.comments import CommentService
from vk.services.labels import LabelService
from vk.services.projects import ProjectService
from vk.services.search import SearchService
from vk.services.tasks import TaskService


def _get_client(url: str | None = None, token: str | None = None) -> VikunjaClient:
    cfg = get_config(url=url, token=token)
    if not cfg.is_configured:
        click.echo("Error: Not configured. Run 'vk auth login' first.", err=True)
        sys.exit(1)
    return VikunjaClient(cfg)


def _resolve_project(client: VikunjaClient, project: str | None) -> int | None:
    """Resolve project name/ID to an integer ID."""
    if project is None:
        cfg = get_config()
        if cfg.default_project:
            project = cfg.default_project
        else:
            return None
    try:
        return int(project)
    except ValueError:
        svc = ProjectService(client)
        return svc.resolve_by_name(project).id


def _resolve_bucket(
    client: VikunjaClient, project_id: int, bucket: str, view_id: int | None = None
) -> tuple[int, int]:
    """Resolve bucket name/ID. Returns (bucket_id, view_id)."""
    psvc = ProjectService(client)
    if view_id is None:
        cfg = get_config()
        view = psvc.resolve_kanban_view(project_id, cfg.kanban_view)
        view_id = view.id

    try:
        bucket_id = int(bucket)
    except ValueError:
        bsvc = BucketService(client)
        b = bsvc.resolve_by_name(project_id, view_id, bucket)
        bucket_id = b.id

    return bucket_id, view_id


@click.group()
def cli() -> None:
    """vk — Vikunja CLI and MCP server."""
    pass


# --- Auth ---


@cli.group()
def auth() -> None:
    """Authentication commands."""
    pass


@auth.command("login")
@click.option("--url", help="Vikunja instance URL")
@click.option("--token", help="API token")
def auth_login(url: str | None, token: str | None) -> None:
    """Login to a Vikunja instance."""
    if not url:
        url = click.prompt("Vikunja URL")
    if not token:
        token = click.prompt("API token", hide_input=True)

    cfg = get_config(url=url, token=token)
    svc = AuthService(cfg)
    svc.login_with_token(url, token)

    # Verify
    status = svc.status()
    if status["authenticated"]:
        path = cfg.save()
        click.echo(f"Authenticated as {status.get('username', '?')}. Config saved to {path}")
    else:
        click.echo(f"Authentication failed: {status.get('reason', 'unknown')}", err=True)
        sys.exit(1)


@auth.command("status")
def auth_status() -> None:
    """Check authentication status."""
    cfg = get_config()
    svc = AuthService(cfg)
    status = svc.status()
    if status["authenticated"]:
        click.echo(f"Authenticated to {status['url']} as {status['username']}")
    else:
        click.echo(f"Not authenticated: {status.get('reason', 'not configured')}")


# --- Project ---


@cli.group()
def project() -> None:
    """Project commands."""
    pass


@project.command("list")
@click.option("--json", "as_json", is_flag=True, help="JSON output")
def project_list(as_json: bool) -> None:
    """List all projects."""
    client = _get_client()
    svc = ProjectService(client)
    projects = svc.list()
    click.echo(format_project_list(projects, compact=not as_json))


@project.command("get")
@click.argument("project_id", type=int)
@click.option("--json", "as_json", is_flag=True, help="JSON output")
def project_get(project_id: int, as_json: bool) -> None:
    """Get project details."""
    client = _get_client()
    svc = ProjectService(client)
    p = svc.get(project_id)
    click.echo(format_project(p, compact=not as_json))


@project.command("create")
@click.option("--title", required=True, help="Project title")
@click.option("--json", "as_json", is_flag=True, help="JSON output")
def project_create(title: str, as_json: bool) -> None:
    """Create a new project."""
    client = _get_client()
    svc = ProjectService(client)
    p = svc.create(title)
    click.echo(format_project(p, compact=not as_json))


# --- Bucket ---


@cli.group()
def bucket() -> None:
    """Bucket commands."""
    pass


@bucket.command("list")
@click.argument("project")
@click.option("--view", help="View name or ID")
@click.option("--json", "as_json", is_flag=True, help="JSON output")
def bucket_list(project: str, view: str | None, as_json: bool) -> None:
    """List buckets in a project view."""
    client = _get_client()
    project_id = _resolve_project(client, project)
    if project_id is None:
        click.echo("Error: project required", err=True)
        sys.exit(1)

    psvc = ProjectService(client)
    view_obj = psvc.resolve_kanban_view(project_id, view or "Kanban")
    bsvc = BucketService(client)
    buckets = bsvc.list(project_id, view_obj.id)
    click.echo(format_bucket_list(buckets, compact=not as_json))


@bucket.command("create")
@click.argument("project")
@click.option("--title", required=True, help="Bucket title")
@click.option("--view", help="View name or ID")
@click.option("--json", "as_json", is_flag=True, help="JSON output")
def bucket_create(project: str, title: str, view: str | None, as_json: bool) -> None:
    """Create a new bucket."""
    client = _get_client()
    project_id = _resolve_project(client, project)
    if project_id is None:
        click.echo("Error: project required", err=True)
        sys.exit(1)

    psvc = ProjectService(client)
    view_obj = psvc.resolve_kanban_view(project_id, view or "Kanban")
    bsvc = BucketService(client)
    b = bsvc.create(project_id, view_obj.id, title)
    from vk.formatting import format_bucket
    click.echo(format_bucket(b, compact=not as_json))


# --- Task ---


@cli.group()
def task() -> None:
    """Task commands."""
    pass


@task.command("list")
@click.argument("project", required=False)
@click.option("--bucket", help="Filter by bucket name or ID")
@click.option("--done/--no-done", default=None, help="Filter by done status")
@click.option("--json", "as_json", is_flag=True, help="JSON output")
def task_list(project: str | None, bucket: str | None, done: bool | None, as_json: bool) -> None:
    """List tasks."""
    client = _get_client()
    project_id = _resolve_project(client, project)
    svc = TaskService(client)
    tasks = svc.list(project_id=project_id, done=done)

    if bucket and project_id:
        bucket_id, _ = _resolve_bucket(client, project_id, bucket)
        tasks = [t for t in tasks if t.bucket_id == bucket_id]

    click.echo(format_task_list(tasks, compact=not as_json))


@task.command("get")
@click.argument("task_id", type=int)
@click.option("--json", "as_json", is_flag=True, help="JSON output")
def task_get(task_id: int, as_json: bool) -> None:
    """Get task details."""
    client = _get_client()
    svc = TaskService(client)
    t = svc.get(task_id)
    click.echo(format_task(t, compact=not as_json))


@task.command("create")
@click.option("--title", required=True, help="Task title")
@click.option("--project", required=True, help="Project name or ID")
@click.option("--bucket", help="Bucket name or ID")
@click.option("--due", help="Due date (YYYY-MM-DD)")
@click.option("--priority", type=int, default=0, help="Priority (0-5)")
@click.option("--description", help="Task description")
@click.option("--json", "as_json", is_flag=True, help="JSON output")
def task_create(
    title: str,
    project: str,
    bucket: str | None,
    due: str | None,
    priority: int,
    description: str | None,
    as_json: bool,
) -> None:
    """Create a new task."""
    client = _get_client()
    project_id = _resolve_project(client, project)
    if project_id is None:
        click.echo("Error: project required", err=True)
        sys.exit(1)

    bucket_id = 0
    view_id = None
    if bucket:
        bucket_id, view_id = _resolve_bucket(client, project_id, bucket)

    svc = TaskService(client)
    t = svc.create(
        title=title,
        project_id=project_id,
        description=description or "",
        priority=priority,
        due_date=due or "",
        bucket_id=0,  # Don't pass bucket_id to create; move after
    )

    # Move to bucket if specified
    if bucket_id and view_id:
        svc.move(t.id, bucket_id, project_id, view_id)

    click.echo(format_task(t, compact=not as_json))


@task.command("update")
@click.argument("task_id", type=int)
@click.option("--title", help="New title")
@click.option("--done/--no-done", default=None, help="Mark done/undone")
@click.option("--priority", type=int, help="Priority (0-5)")
@click.option("--due", help="Due date (YYYY-MM-DD)")
@click.option("--description", help="Task description")
@click.option("--json", "as_json", is_flag=True, help="JSON output")
def task_update(
    task_id: int,
    title: str | None,
    done: bool | None,
    priority: int | None,
    due: str | None,
    description: str | None,
    as_json: bool,
) -> None:
    """Update a task."""
    client = _get_client()
    svc = TaskService(client)
    t = svc.update(
        task_id,
        title=title,
        done=done,
        priority=priority,
        due_date=due,
        description=description,
    )
    click.echo(format_task(t, compact=not as_json))


@task.command("move")
@click.argument("task_id", type=int)
@click.option("--bucket", required=True, help="Bucket name or ID")
@click.option("--view", help="View name or ID")
@click.option("--json", "as_json", is_flag=True, help="JSON output")
def task_move(task_id: int, bucket: str, view: str | None, as_json: bool) -> None:
    """Move a task to a bucket."""
    client = _get_client()
    svc = TaskService(client)
    t = svc.get(task_id)
    project_id = t.project_id

    psvc = ProjectService(client)
    view_obj = psvc.resolve_kanban_view(project_id, view or "Kanban")
    bucket_id, _ = _resolve_bucket(client, project_id, bucket, view_obj.id)

    svc.move(task_id, bucket_id, project_id, view_obj.id)
    click.echo(f"Moved task #{task_id} to bucket #{bucket_id}")


@task.command("delete")
@click.argument("task_id", type=int)
@click.option("--force", is_flag=True, help="Skip confirmation")
def task_delete(task_id: int, force: bool) -> None:
    """Delete a task."""
    if not force:
        click.confirm(f"Delete task #{task_id}?", abort=True)
    client = _get_client()
    svc = TaskService(client)
    svc.delete(task_id)
    click.echo(f"Deleted task #{task_id}")


# --- Comment ---


@cli.group()
def comment() -> None:
    """Comment commands."""
    pass


@comment.command("list")
@click.argument("task_id", type=int)
@click.option("--json", "as_json", is_flag=True, help="JSON output")
def comment_list(task_id: int, as_json: bool) -> None:
    """List comments on a task."""
    client = _get_client()
    svc = CommentService(client)
    comments = svc.list(task_id)
    click.echo(format_comment_list(comments, compact=not as_json))


@comment.command("add")
@click.argument("task_id", type=int)
@click.option("--text", required=True, help="Comment text")
@click.option("--json", "as_json", is_flag=True, help="JSON output")
def comment_add(task_id: int, text: str, as_json: bool) -> None:
    """Add a comment to a task."""
    client = _get_client()
    svc = CommentService(client)
    c = svc.add(task_id, text)
    click.echo(format_comment(c, compact=not as_json))


# --- Attach ---


@cli.group()
def attach() -> None:
    """Attachment commands."""
    pass


@attach.command("list")
@click.argument("task_id", type=int)
@click.option("--json", "as_json", is_flag=True, help="JSON output")
def attach_list(task_id: int, as_json: bool) -> None:
    """List attachments on a task."""
    client = _get_client()
    svc = AttachmentService(client)
    attachments = svc.list(task_id)
    click.echo(format_attachment_list(attachments, compact=not as_json))


@attach.command("add")
@click.argument("task_id", type=int)
@click.option("--file", "file_path", required=True, type=click.Path(exists=True), help="File to attach")
@click.option("--json", "as_json", is_flag=True, help="JSON output")
def attach_add(task_id: int, file_path: str, as_json: bool) -> None:
    """Upload a file attachment to a task."""
    client = _get_client()
    svc = AttachmentService(client)
    from vk.formatting import format_attachment
    att = svc.add(task_id, file_path)
    click.echo(format_attachment(att, compact=not as_json))


@attach.command("get")
@click.argument("task_id", type=int)
@click.argument("attachment_id", type=int)
@click.option("--output", type=click.Path(), help="Output file path")
def attach_get(task_id: int, attachment_id: int, output: str | None) -> None:
    """Download an attachment."""
    client = _get_client()
    svc = AttachmentService(client)
    content = svc.download(task_id, attachment_id, output)
    if output:
        click.echo(f"Saved to {output}")
    else:
        sys.stdout.buffer.write(content)


# --- Search ---


@cli.command("search")
@click.argument("query")
@click.option("--project", help="Project name or ID")
@click.option("--done/--no-done", default=None, help="Filter by done status")
@click.option("--json", "as_json", is_flag=True, help="JSON output")
def search(query: str, project: str | None, done: bool | None, as_json: bool) -> None:
    """Search tasks by keyword."""
    client = _get_client()
    project_id = _resolve_project(client, project) if project else None
    svc = SearchService(client)
    tasks = svc.search(query, project_id=project_id, done=done)
    click.echo(format_task_list(tasks, compact=not as_json))


# --- Label ---


@cli.group()
def label() -> None:
    """Label commands."""
    pass


@label.command("list")
@click.option("--json", "as_json", is_flag=True, help="JSON output")
def label_list(as_json: bool) -> None:
    """List all labels."""
    client = _get_client()
    svc = LabelService(client)
    labels = svc.list()
    click.echo(format_label_list(labels, compact=not as_json))


@label.command("create")
@click.option("--title", required=True, help="Label title")
@click.option("--color", help="Hex color (e.g., ff0000)")
@click.option("--json", "as_json", is_flag=True, help="JSON output")
def label_create(title: str, color: str | None, as_json: bool) -> None:
    """Create a new label."""
    client = _get_client()
    svc = LabelService(client)
    l = svc.create(title, hex_color=color or "")
    click.echo(format_label(l, compact=not as_json))


# --- MCP ---


@cli.group()
def mcp() -> None:
    """MCP server commands."""
    pass


@mcp.command("stdio")
def mcp_stdio() -> None:
    """Launch MCP server (stdio transport)."""
    from vk.adapters.mcp_stdio import run_stdio
    run_stdio()


@mcp.command("http")
@click.option("--port", default=8456, help="HTTP port")
def mcp_http(port: int) -> None:
    """Launch MCP server (HTTP/SSE transport)."""
    from vk.adapters.mcp_http import run_http
    run_http(port)
