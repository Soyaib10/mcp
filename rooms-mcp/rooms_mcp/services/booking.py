"""Room booking rules, independent of MCP and HTTP."""

import re
from collections.abc import Awaitable, Callable
from datetime import date

from rooms_mcp.clients.booking_api import BookingApiClient, BookingApiError
from rooms_mcp.services.holds import Hold, HoldNotFound, HoldStore

ProgressCallback = Callable[[float, float | None], Awaitable[None]]


class ServiceUnavailable(Exception):
    def __init__(self, status: int | None = None) -> None:
        self.status = status
        super().__init__(f"booking service unavailable (status={status})")


class RoomNotFound(Exception):
    def __init__(self, room_id: int) -> None:
        self.room_id = room_id
        super().__init__(f"room {room_id} not found")


class RoomAlreadyBooked(Exception):
    def __init__(self, room_id: int) -> None:
        self.room_id = room_id
        super().__init__(f"room {room_id} already booked")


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
    def __init__(
        self, api: BookingApiClient, holds: HoldStore | None = None
    ) -> None:
        self.api = api
        self.holds = holds if holds is not None else HoldStore()

    async def find_available_rooms(
        self,
        day: date,
        hour: int,
        people: int,
        progress: ProgressCallback | None = None,
    ) -> list[dict]:
        try:
            rooms = await self.api.list_rooms()
            if progress is not None:
                await progress(1, 2)
            bookings = await self.api.list_bookings(day.isoformat())
            if progress is not None:
                await progress(2, 2)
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

    async def hold_room(
        self,
        room_id: int,
        day: date,
        hour: int,
        booked_by: str,
        progress: ProgressCallback | None = None,
    ) -> Hold:
        try:
            rooms = await self.api.list_rooms()
            if progress is not None:
                await progress(1, 2)
            bookings = await self.api.list_bookings(day.isoformat())
            if progress is not None:
                await progress(2, 2)
        except BookingApiError as exc:
            raise ServiceUnavailable(exc.status) from exc

        if not any(room["id"] == room_id for room in rooms):
            raise RoomNotFound(room_id)
        if any(
            booking["room_id"] == room_id and booking["hour"] == hour
            for booking in bookings
        ):
            raise RoomAlreadyBooked(room_id)
        return self.holds.create(room_id, day, hour, booked_by)

    async def confirm_booking(self, hold_id: str, booked_by: str) -> Hold:
        hold = self.holds.take(hold_id, booked_by)
        await self.book_room(hold.room_id, hold.day, hold.hour, booked_by)
        return hold

    async def get_agenda(self) -> str:
        try:
            return await self.api.get_agenda()
        except BookingApiError as exc:
            raise ServiceUnavailable(exc.status) from exc
