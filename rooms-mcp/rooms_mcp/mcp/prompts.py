"""MCP prompts: reusable instruction templates."""

from mcp.server import MCPServer


def register_prompts(mcp: MCPServer) -> None:
    @mcp.prompt()
    def book_team_meeting(day: str) -> str:
        """Book an 8-person team meeting room on day, formatted YYYY-MM-DD."""
        return (
            f"Find a meeting room for 8 people on {day}. "
            "Try hour 9, then hour 10, then hour 11. "
            "Book the first available room and report the room and time."
        )
