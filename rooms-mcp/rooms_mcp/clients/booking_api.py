"""HTTP client for the room booking API."""

import httpx2


class BookingApiError(Exception):
    """The booking API failed or could not be reached."""

    def __init__(self, status: int | None = None, *, uncertain: bool = False) -> None:
        self.status = status
        self.uncertain = uncertain
        super().__init__(f"booking API error (status={status}, uncertain={uncertain})")


class BookingApiClient:
    def __init__(self, base_url: str, api_key: str | None = None) -> None:
        headers = {"Authorization": f"Bearer {api_key}"} if api_key else {}
        self._client = httpx2.AsyncClient(base_url=base_url, headers=headers)

    async def list_rooms(self) -> list[dict]:
        response = await self._get("/rooms")
        return response.json()

    async def list_bookings(self, day: str) -> list[dict]:
        response = await self._get("/bookings", params={"day": day})
        return response.json()

    async def create_booking(
        self, room_id: int, day: str, hour: int, booked_by: str
    ) -> None:
        try:
            response = await self._client.post(
                "/bookings",
                json={
                    "room_id": room_id,
                    "day": day,
                    "hour": hour,
                    "booked_by": booked_by,
                },
            )
        except httpx2.RequestError as exc:
            raise BookingApiError(uncertain=True) from exc
        if response.status_code >= 500:
            raise BookingApiError(status=response.status_code, uncertain=True)
        if response.status_code >= 400:
            raise BookingApiError(status=response.status_code)

    async def get_agenda(self) -> str:
        response = await self._get("/agenda")
        return response.text

    async def _get(self, path: str, **kwargs: object) -> httpx2.Response:
        try:
            response = await self._client.get(path, **kwargs)
        except httpx2.RequestError as exc:
            raise BookingApiError() from exc
        if response.status_code >= 400:
            raise BookingApiError(status=response.status_code)
        return response
