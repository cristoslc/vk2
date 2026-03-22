"""Attachment service."""

from __future__ import annotations

from pathlib import Path

from vk.client import VikunjaClient
from vk.models import Attachment


class AttachmentService:
    def __init__(self, client: VikunjaClient) -> None:
        self.client = client

    def list(self, task_id: int) -> list[Attachment]:
        """List attachments on a task."""
        data = self.client.get(f"/tasks/{task_id}/attachments")
        if isinstance(data, list):
            return [Attachment.from_api(a) for a in data]
        return []

    def add(self, task_id: int, file_path: str) -> Attachment:
        """Upload a file attachment to a task."""
        p = Path(file_path)
        if not p.is_file():
            raise FileNotFoundError(f"File not found: {file_path}")
        data = self.client.upload(f"/tasks/{task_id}/attachments", p)
        if isinstance(data, dict) and "success" in data:
            # Vikunja returns {"success": {...}} on upload
            return Attachment.from_api(data["success"])
        return Attachment.from_api(data)

    def download(self, task_id: int, attachment_id: int, output_path: str | None = None) -> bytes:
        """Download an attachment. If output_path is given, save to file."""
        content = self.client.download(
            f"/tasks/{task_id}/attachments/{attachment_id}"
        )
        if output_path:
            Path(output_path).write_bytes(content)
        return content
