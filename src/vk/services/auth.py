"""Auth service — login, token management."""

from __future__ import annotations

from vk.client import VikunjaClient
from vk.config import Config


class AuthService:
    def __init__(self, config: Config) -> None:
        self.config = config

    def login_with_token(self, url: str, token: str) -> Config:
        """Configure auth with an existing API token."""
        self.config.url = url.rstrip("/")
        self.config.token = token
        self.config._resolved = True
        return self.config

    def login_with_credentials(self, url: str, username: str, password: str) -> Config:
        """Login with username/password, obtain JWT, then create API token."""
        self.config.url = url.rstrip("/")
        self.config.token = ""
        self.config._resolved = True

        # Use a temporary client with no auth to login
        client = VikunjaClient(self.config)
        jwt_token = client.login(username, password)

        # Create a long-lived API token
        api_token = client.create_api_token(jwt_token)
        self.config.token = api_token
        return self.config

    def status(self) -> dict:
        """Check auth status by calling the Vikunja API."""
        if not self.config.is_configured:
            return {"authenticated": False, "reason": "Not configured"}
        try:
            client = VikunjaClient(self.config)
            user = client.get("/user")
            return {
                "authenticated": True,
                "url": self.config.url,
                "username": user.get("username", ""),
                "email": user.get("email", ""),
            }
        except Exception as e:
            return {"authenticated": False, "reason": str(e)}
