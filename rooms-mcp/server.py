import os
import re
from datetime import date
from typing import Annotated, Any

import httpx2
from dotenv import load_dotenv
from mcp.server import MCPServer
from mcp.server.mcpserver.exceptions import ResourceError, ToolError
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
        int,
        Field(
            ge=0,
            le=23,
            description="Hour of the day in 24-hour time (2 p.m. is 14).",
        ),
    ],
    people: Annotated[
        int, Field(ge=1, description="Number of people who need seats.")
    ] = 1,
) -> dict[str, Any]:
    """Find rooms that are free for one hour and seat enough people.

    Returns each room's id, name, and seat count. Does not show
    equipment or who booked a room.

    Use before book_room to get a valid room id.
    """
    try:
        rooms_response = await api.get("/rooms")
    except httpx2.RequestError:
        raise ToolError(
            "The room service is not responding. "
            "Cannot check availability. Try again later."
        )

    if rooms_response.status_code >= 500:
        raise ToolError(
            "The room service is not responding. "
            "Cannot check availability. Try again later."
        )
    if rooms_response.status_code >= 400:
        raise ToolError(
            f"Could not check availability "
            f"(status {rooms_response.status_code}). Try again later."
        )
    rooms = rooms_response.json()

    try:
        bookings_response = await api.get(
            "/bookings", params={"day": day.isoformat()}
        )
    except httpx2.RequestError:
        raise ToolError(
            "The room service is not responding. "
            "Cannot check availability. Try again later."
        )

    if bookings_response.status_code >= 500:
        raise ToolError(
            "The room service is not responding. "
            "Cannot check availability. Try again later."
        )
    if bookings_response.status_code >= 400:
        raise ToolError(
            f"Could not check availability "
            f"(status {bookings_response.status_code}). Try again later."
        )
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
        int,
        Field(
            ge=0,
            le=23,
            description="Hour of the day in 24-hour time (2 p.m. is 14).",
        ),
    ],
) -> dict[str, Any]:
    """Book a room for one hour. Use an id from find_available_rooms.

    Only book a room the person has agreed to. Returns booked, room_id,
    day, and hour. It cannot book more than one hour or reserve equipment.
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


@mcp.prompt()
def book_team_meeting(day: str) -> str:
    """Book an 8-person team meeting room on day, formatted YYYY-MM-DD."""
    return (
        f"Find a meeting room for 8 people on {day}. "
        "Try hour 9, then hour 10, then hour 11. "
        "Book the first available room and report the room and time."
    )


@mcp.resource(
    "agenda://spring-workshop",
    name="spring-workshop-agenda",
    description="Latest agenda for the spring workshop, with session times.",
    mime_type="text/markdown",
)
async def spring_workshop_agenda() -> str:
    """Return the current spring workshop agenda as markdown."""
    try:
        response = await api.get("/agenda")
    except httpx2.RequestError:
        raise ResourceError(
            "The room service is not responding. "
            "Cannot load the agenda. Try again later."
        )

    if response.status_code >= 500:
        raise ResourceError(
            "The room service is not responding. "
            "Cannot load the agenda. Try again later."
        )
    if response.status_code >= 400:
        raise ResourceError(
            f"Could not load the agenda "
            f"(status {response.status_code}). Try again later."
        )

    return response.text


if __name__ == "__main__":
    mcp.run(transport="streamable-http")
