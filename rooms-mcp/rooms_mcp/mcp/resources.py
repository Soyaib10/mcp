"""MCP resources: read-only data exposed by URI."""

from mcp.server import MCPServer
from mcp.server.mcpserver.exceptions import ResourceError

from rooms_mcp.services.booking import BookingService, ServiceUnavailable


def register_resources(mcp: MCPServer, service: BookingService) -> None:
    @mcp.resource(
        "agenda://spring-workshop",
        name="spring-workshop-agenda",
        description="Latest agenda for the spring workshop, with session times.",
        mime_type="text/markdown",
    )
    async def spring_workshop_agenda() -> str:
        """Return the current spring workshop agenda as markdown."""
        try:
            return await service.get_agenda()
        except ServiceUnavailable as exc:
            if exc.status is None or exc.status >= 500:
                raise ResourceError(
                    "The room service is not responding. "
                    "Cannot load the agenda. Try again later."
                )
            raise ResourceError(
                f"Could not load the agenda (status {exc.status}). Try again later."
            )
