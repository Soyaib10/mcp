"""Environment settings for the rooms MCP server."""

import os
from dataclasses import dataclass

from dotenv import load_dotenv

load_dotenv()


@dataclass(frozen=True)
class Settings:
    booking_api_url: str
    booking_api_key: str | None
    issuer_url: str = "http://127.0.0.1:8000/"

    @property
    def server_url(self) -> str:
        return f"{self.issuer_url.rstrip('/')}/mcp"


def load_settings() -> Settings:
    return Settings(
        booking_api_url=os.environ.get("BOOKING_API_URL", "https://booking.example.com"),
        booking_api_key=os.environ.get("BOOKING_API_KEY") or None,
    )
