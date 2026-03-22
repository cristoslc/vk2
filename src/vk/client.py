"""HTTP client for the Vikunja REST API."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import requests

from vk.config import Config


class VikunjaAPIError(Exception):
    def __init__(self, status_code: int, message: str, code: int = 0):
        self.status_code = status_code
        self.code = code
        super().__init__(f"HTTP {status_code}: {message}")


class VikunjaClient:
    """Stateless HTTP adapter to the Vikunja REST API."""

    def __init__(self, config: Config) -> None:
        self.base_url = config.url
        self.token = config.token
        self._session = requests.Session()
        self._session.headers.update(
            {
                "Authorization": f"Bearer {self.token}",
                "Content-Type": "application/json",
            }
        )

    def _url(self, path: str) -> str:
        return f"{self.base_url}/api/v1{path}"

    def _handle_response(self, resp: requests.Response) -> Any:
        if resp.status_code >= 400:
            try:
                body = resp.json()
                msg = body.get("message", resp.text)
                code = body.get("code", 0)
            except Exception:
                msg = resp.text
                code = 0
            raise VikunjaAPIError(resp.status_code, msg, code)
        if resp.status_code == 204:
            return None
        return resp.json()

    def get(self, path: str, params: dict | None = None) -> Any:
        resp = self._session.get(self._url(path), params=params)
        return self._handle_response(resp)

    def get_all(self, path: str, params: dict | None = None) -> list[dict]:
        """Fetch all pages from a paginated endpoint."""
        params = dict(params or {})
        page = 1
        results: list[dict] = []
        while True:
            params["page"] = page
            resp = self._session.get(self._url(path), params=params)
            self._handle_response(resp)
            data = resp.json()
            if not data:
                break
            results.extend(data)
            # Check x-pagination-total-pages header
            total_pages = int(resp.headers.get("x-pagination-total-pages", "1"))
            if page >= total_pages:
                break
            page += 1
        return results

    def put(self, path: str, json: dict | None = None) -> Any:
        resp = self._session.put(self._url(path), json=json)
        return self._handle_response(resp)

    def post(self, path: str, json: dict | None = None) -> Any:
        resp = self._session.post(self._url(path), json=json)
        return self._handle_response(resp)

    def delete(self, path: str) -> Any:
        resp = self._session.delete(self._url(path))
        return self._handle_response(resp)

    def upload(self, path: str, file_path: Path) -> Any:
        """Upload a file via multipart form."""
        with open(file_path, "rb") as f:
            resp = self._session.put(
                self._url(path),
                files={"files": (file_path.name, f)},
                headers={"Authorization": f"Bearer {self.token}"},
            )
        return self._handle_response(resp)

    def download(self, path: str) -> bytes:
        resp = self._session.get(self._url(path))
        if resp.status_code >= 400:
            raise VikunjaAPIError(resp.status_code, resp.text)
        return resp.content

    # --- Auth-specific methods ---

    def login(self, username: str, password: str) -> str:
        """Authenticate via username/password and return JWT token."""
        resp = self._session.post(
            self._url("/login"),
            json={"username": username, "password": password},
        )
        data = self._handle_response(resp)
        return data["token"]

    def create_api_token(self, jwt_token: str, title: str = "vk-cli") -> str:
        """Create a long-lived API token using a JWT."""
        resp = self._session.put(
            self._url("/tokens"),
            json={
                "title": title,
                "permissions": {"tasks": ["read", "create", "update", "delete"]},
            },
            headers={"Authorization": f"Bearer {jwt_token}"},
        )
        data = self._handle_response(resp)
        return data["token"]
