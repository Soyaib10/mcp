"""Room booking rules, independent of MCP and HTTP."""

import re
from datetime import date

from rooms_mcp.clients.booking_api import BookingApiClient, BookingApiError


class ServiceUnavailable(Exception):
    def __init__(self, status: int | None = None) -> None:
        self.status = status
        super().__init__(f"booking service unavailable (status={status})")


class RoomNotFound(Exception):
    def __init__(self, room_id: int) -> None:
        self.room_id = room_id
        super().__init__(f"room {room_id} not found")


class BookingFailed(Exception):
    def __init__(self, status: int | None) -> None:
        self.status = status
        super().__init__(f"booking failed (status={status})")


class BookingUncertain(Exception):
    """The booking may or may not have gone through."""


def sanitize_text(value: str, limit: int = 80) -> str:
    text = re.sub(r"[\x00-\x1f\x7f]", " ", value)
    text = re.sub(r"\s+", " ", text).strip()
    return text[:limit]


class BookingService:
    def __init__(self, api: BookingApiClient) -> None:
        self.api = api

    async def find_available_rooms(
        self, day: date, hour: int, people: int
    ) -> list[dict]:
        try:
            rooms = await self.api.list_rooms()
            bookings = await self.api.list_bookings(day.isoformat())
        except BookingApiError as exc:
            raise ServiceUnavailable(exc.status) from exc

        booked_room_ids = {
            booking["room_id"] for booking in bookings if booking["hour"] == hour
        }
        return [
            {"id": room["id"], "name": sanitize_text(room["name"]), "seats": room["seats"]}
            for room in rooms
            if room["id"] not in booked_room_ids and room["seats"] >= people
        ]

    async def book_room(
        self, room_id: int, day: date, hour: int, booked_by: str
    ) -> None:
        try:
            await self.api.create_booking(room_id, day.isoformat(), hour, booked_by)
        except BookingApiError as exc:
            if exc.uncertain:
                raise BookingUncertain() from exc
            if exc.status == 404:
                raise RoomNotFound(room_id) from exc
            raise BookingFailed(exc.status) from exc

    async def get_agenda(self) -> str:
        try:
            return await self.api.get_agenda()
        except BookingApiError as exc:
            raise ServiceUnavailable(exc.status) from exc
