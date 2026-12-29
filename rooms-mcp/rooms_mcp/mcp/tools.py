"""MCP tools: thin wrappers that map requests to the booking service."""

from datetime import date
from typing import Annotated, Any

from mcp.server import MCPServer
from mcp.server.auth.middleware.auth_context import get_access_token
from mcp.server.mcpserver import Context
from mcp.server.mcpserver.exceptions import ToolError
from mcp.types import ToolAnnotations
from pydantic import Field

from rooms_mcp.services.booking import (
    BookingFailed,
    BookingService,
    BookingUncertain,
    RoomAlreadyBooked,
    RoomNotFound,
    ServiceUnavailable,
)
from rooms_mcp.services.holds import HoldNotFound


def register_tools(mcp: MCPServer, service: BookingService) -> None:
    @mcp.tool(annotations=ToolAnnotations(read_only_hint=True))
    async def find_available_rooms(
        ctx: Context,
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
            rooms = await service.find_available_rooms(
                day, hour, people, ctx.report_progress
            )
        except ServiceUnavailable as exc:
            if exc.status is None or exc.status >= 500:
                raise ToolError(
                    "The room service is not responding. "
                    "Cannot check availability. Try again later."
                )
            raise ToolError(
                f"Could not check availability (status {exc.status}). Try again later."
            )
        return {"available_rooms": rooms}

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
        token = get_access_token()
        if token is None or token.subject is None:
            raise ToolError("Sign in required to book a room.")

        try:
            await service.book_room(room_id, day, hour, token.subject)
        except BookingUncertain:
            raise ToolError(
                "The booking may or may not have gone through. "
                "Do not retry or book another room. "
                "Ask the person to check."
            )
        except RoomNotFound:
            raise ToolError(
                f"No room has the ID {room_id}. "
                "Call find_available_rooms to look up the room's ID."
            )
        except BookingFailed as exc:
            raise ToolError(f"Booking failed with status {exc.status}.")
        return {
            "booked": True,
            "room_id": room_id,
            "day": day.isoformat(),
            "hour": hour,
        }

    @mcp.tool(
        annotations=ToolAnnotations(read_only_hint=False, destructive_hint=False)
    )
    async def hold_room(
        ctx: Context,
        room_id: Annotated[
            int, Field(ge=1, description="Room id returned by find_available_rooms.")
        ],
        day: Annotated[date, Field(description="Date to hold, as YYYY-MM-DD.")],
        hour: Annotated[
            int,
            Field(
                ge=0,
                le=23,
                description="Hour of the day in 24-hour time (2 p.m. is 14).",
            ),
        ],
    ) -> dict[str, Any]:
        """Temporarily hold a room before confirming the booking.

        Returns a hold_id handle valid for a few minutes. Pass that hold_id
        to confirm_booking once the person agrees to book.
        """
        token = get_access_token()
        if token is None or token.subject is None:
            raise ToolError("Sign in required to hold a room.")

        try:
            hold = await service.hold_room(
                room_id, day, hour, token.subject, ctx.report_progress
            )
        except ServiceUnavailable as exc:
            if exc.status is None or exc.status >= 500:
                raise ToolError(
                    "The room service is not responding. "
                    "Cannot hold the room. Try again later."
                )
            raise ToolError(
                f"Could not hold the room (status {exc.status}). Try again later."
            )
        except RoomNotFound:
            raise ToolError(
                f"No room has the ID {room_id}. "
                "Call find_available_rooms to look up the room's ID."
            )
        except RoomAlreadyBooked:
            raise ToolError(
                f"Room {room_id} is already booked for {day.isoformat()} at {hour}:00. "
                "Call find_available_rooms to pick another room or hour."
            )
        return {
            "hold_id": hold.hold_id,
            "room_id": hold.room_id,
            "day": hold.day.isoformat(),
            "hour": hold.hour,
            "expires_in": service.holds.ttl_seconds,
        }

    @mcp.tool(
        annotations=ToolAnnotations(read_only_hint=False, destructive_hint=False)
    )
    async def confirm_booking(
        hold_id: Annotated[
            str, Field(min_length=1, description="Hold id returned by hold_room.")
        ],
    ) -> dict[str, Any]:
        """Confirm a room hold and create the booking.

        Only confirm a hold the person has agreed to book. Each hold_id can
        only be used once by the person who created it.
        """
        token = get_access_token()
        if token is None or token.subject is None:
            raise ToolError("Sign in required to confirm a booking.")

        try:
            hold = await service.confirm_booking(hold_id, token.subject)
        except HoldNotFound:
            raise ToolError(
                "Hold not found or expired. "
                "Call find_available_rooms and hold_room to create a new hold."
            )
        except BookingUncertain:
            raise ToolError(
                "The booking may or may not have gone through. "
                "Do not retry or book another room. "
                "Ask the person to check."
            )
        except RoomNotFound:
            raise ToolError(
                "The held room no longer exists. "
                "Call find_available_rooms to pick another room."
            )
        except BookingFailed as exc:
            raise ToolError(f"Booking failed with status {exc.status}.")
        return {
            "booked": True,
            "room_id": hold.room_id,
            "day": hold.day.isoformat(),
            "hour": hold.hour,
        }
