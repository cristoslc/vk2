"""Configuration and token resolution for Vikunja."""

from __future__ import annotations

import json
import os
from dataclasses import dataclass, field
from pathlib import Path


@dataclass
class Config:
    url: str = ""
    token: str = ""
    default_project: str = ""
    kanban_view: str = "Kanban"

    _resolved: bool = field(default=False, repr=False)

    def resolve(
        self,
        *,
        url: str | None = None,
        token: str | None = None,
    ) -> Config:
        """Resolve config from explicit args > env vars > config files."""
        if self._resolved:
            return self

        # Explicit arguments take priority
        self.url = url or ""
        self.token = token or ""

        # Environment variables
        if not self.url:
            self.url = os.environ.get("VK_URL", "")
        if not self.token:
            self.token = os.environ.get("VK_TOKEN", "")

        # Config files
        if not self.url or not self.token:
            file_cfg = _load_config_file()
            if not self.url:
                self.url = file_cfg.get("url", "")
            if not self.token:
                self.token = file_cfg.get("token", "")
            if not self.default_project:
                self.default_project = file_cfg.get("default_project", "")
            if not self.kanban_view:
                self.kanban_view = file_cfg.get("kanban_view", "Kanban")

        self.url = self.url.rstrip("/")
        self._resolved = True
        return self

    def save(self, path: Path | None = None) -> Path:
        """Save config to a JSON file."""
        if path is None:
            path = _find_config_write_path()
        path.parent.mkdir(parents=True, exist_ok=True)
        data = {
            "url": self.url,
            "token": self.token,
        }
        if self.default_project:
            data["default_project"] = self.default_project
        if self.kanban_view and self.kanban_view != "Kanban":
            data["kanban_view"] = self.kanban_view
        path.write_text(json.dumps(data, indent=2) + "\n")
        return path

    @property
    def is_configured(self) -> bool:
        return bool(self.url and self.token)


def _load_config_file() -> dict:
    """Load config from .vk-config.json (walk up to git root) or ~/.config/vk/config.json."""
    # Walk up from cwd looking for .vk-config.json
    cwd = Path.cwd()
    for parent in [cwd, *cwd.parents]:
        candidate = parent / ".vk-config.json"
        if candidate.is_file():
            return json.loads(candidate.read_text())
        # Stop at git root
        if (parent / ".git").exists():
            break

    # Fall back to XDG config
    xdg = Path(os.environ.get("XDG_CONFIG_HOME", Path.home() / ".config"))
    global_cfg = xdg / "vk" / "config.json"
    if global_cfg.is_file():
        return json.loads(global_cfg.read_text())

    return {}


def _find_config_write_path() -> Path:
    """Determine where to write config."""
    # Prefer git root
    cwd = Path.cwd()
    for parent in [cwd, *cwd.parents]:
        if (parent / ".git").exists():
            return parent / ".vk-config.json"

    # Fall back to XDG
    xdg = Path(os.environ.get("XDG_CONFIG_HOME", Path.home() / ".config"))
    return xdg / "vk" / "config.json"


def get_config(
    *,
    url: str | None = None,
    token: str | None = None,
) -> Config:
    """Get a resolved Config instance."""
    return Config().resolve(url=url, token=token)
