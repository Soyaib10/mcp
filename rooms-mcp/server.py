import os
import re
from datetime import date
from typing import Annotated, Any

import httpx2
from dotenv import load_dotenv
from mcp.server import MCPServer
from mcp.server.mcpserver.exceptions import ToolError
from mcp.types import ToolAnnotations
from pydantic import Field

load_dotenv()

mcp = MCPServer("rooms")
api_key = os.environ.get("BOOKING_API_KEY")
api_url = os.environ.get("BOOKING_API_URL", "https://booking.example.com")
api = httpx2.AsyncClient(
    base_url=api_url,
    headers={"Authorization": f"Bearer {api_key}"} if api_key else {},
)


def sanitize_text(value: str, limit: int = 80) -> str:
    text = re.sub(r"[\x00-\x1f\x7f]", " ", value)
    text = re.sub(r"\s+", " ", text).strip()
    return text[:limit]


@mcp.tool(annotations=ToolAnnotations(read_only_hint=True))
async def find_available_rooms(
    day: Annotated[date, Field(description="Date to search, as YYYY-MM-DD.")],
    hour: Annotated[
        int, Field(ge=0, le=23, description="Hour of the day in 24-hour time.")
    ],
    people: Annotated[
        int, Field(ge=1, description="Number of people who need seats.")
    ] = 1,
) -> dict[str, Any]:
    """Find rooms that are free for one hour and seat enough people.

    Use when someone wants to find or book a meeting room; then call
    book_room with one of the returned room ids.
    """
    rooms_response = await api.get("/rooms")
    rooms_response.raise_for_status()
    rooms = rooms_response.json()

    bookings_response = await api.get("/bookings", params={"day": day.isoformat()})
    bookings_response.raise_for_status()
    bookings = bookings_response.json()

    booked_room_ids = {
        booking["room_id"] for booking in bookings if booking["hour"] == hour
    }

    available_rooms = [
        {"id": room["id"], "name": sanitize_text(room["name"]), "seats": room["seats"]}
        for room in rooms
        if room["id"] not in booked_room_ids and room["seats"] >= people
    ]
    return {"available_rooms": available_rooms}


@mcp.tool(
    annotations=ToolAnnotations(read_only_hint=False, destructive_hint=False)
)
async def book_room(
    room_id: Annotated[
        int, Field(ge=1, description="Room id returned by find_available_rooms.")
    ],
    day: Annotated[date, Field(description="Date to book, as YYYY-MM-DD.")],
    hour: Annotated[
        int, Field(ge=0, le=23, description="Hour of the day in 24-hour time.")
    ],
) -> dict[str, Any]:
    """Book a room for one hour. Use an id from find_available_rooms.

    Only book a room the person has agreed to.
    """
    try:
        response = await api.post(
            "/bookings",
            json={"room_id": room_id, "day": day.isoformat(), "hour": hour},
        )
    except httpx2.RequestError:
        response = None

    if response is None or response.status_code >= 500:
        raise ToolError(
            "The booking may or may not have gone through. "
            "Do not retry or book another room. "
            "Ask the person to check."
        )

    if response.status_code == 404:
        raise ToolError(
            f"No room has the ID {room_id}. "
            "Call find_available_rooms to look up the room's ID."
        )

    if response.status_code >= 400:
        raise ToolError(
            f"Booking failed with status {response.status_code}."
        )

    return {
        "booked": True,
        "room_id": room_id,
        "day": day.isoformat(),
        "hour": hour,
    }


if __name__ == "__main__":
    mcp.run()
