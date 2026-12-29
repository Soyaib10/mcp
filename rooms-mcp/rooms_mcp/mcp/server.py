"""Composition root: wire settings, auth, service, and MCP handlers."""

from mcp.server import MCPServer
from mcp.server.auth.settings import AuthSettings, ClientRegistrationOptions
from pydantic import AnyHttpUrl

from rooms_mcp.auth.provider import InMemoryOAuthProvider
from rooms_mcp.clients.booking_api import BookingApiClient
from rooms_mcp.config import Settings
from rooms_mcp.mcp.prompts import register_prompts
from rooms_mcp.mcp.resources import register_resources
from rooms_mcp.mcp.tools import register_tools
from rooms_mcp.services.booking import BookingService
from rooms_mcp.services.holds import HoldStore


def build_server(settings: Settings) -> MCPServer:
    provider = InMemoryOAuthProvider(issuer=settings.issuer_url)
    mcp = MCPServer(
        "rooms",
        auth=AuthSettings(
            issuer_url=AnyHttpUrl(settings.issuer_url),
            resource_server_url=AnyHttpUrl(settings.server_url),
            validate_token_resource=True,
            client_registration_options=ClientRegistrationOptions(enabled=True),
        ),
        auth_server_provider=provider,
    )
    api = BookingApiClient(settings.booking_api_url, settings.booking_api_key)
    holds = HoldStore()
    service = BookingService(api, holds)
    register_tools(mcp, service)
    register_resources(mcp, service)
    register_prompts(mcp)
    return mcp
