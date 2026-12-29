"""In-memory hold store for passing state between tool calls.

Learning only: holds live in memory and clear when the server restarts.
"""

import secrets
import time
from collections.abc import Callable
from dataclasses import dataclass
from datetime import date

DEFAULT_HOLD_TTL = 300  # 5 minutes


class HoldNotFound(Exception):
    """Hold does not exist, expired, or belongs to another user."""

    def __init__(self, hold_id: str) -> None:
        self.hold_id = hold_id
        super().__init__(f"hold {hold_id} not found or expired")


@dataclass(frozen=True)
class Hold:
    hold_id: str
    room_id: int
    day: date
    hour: int
    owner: str
    expires_at: float


class HoldStore:
    def __init__(
        self,
        ttl_seconds: int = DEFAULT_HOLD_TTL,
        clock: Callable[[], float] = time.monotonic,
    ) -> None:
        self.ttl_seconds = ttl_seconds
        self._clock = clock
        self._holds: dict[str, Hold] = {}

    def create(self, room_id: int, day: date, hour: int, owner: str) -> Hold:
        now = self._clock()
        self._prune(now)
        hold_id = f"hold_{secrets.token_urlsafe(16)}"
        hold = Hold(
            hold_id=hold_id,
            room_id=room_id,
            day=day,
            hour=hour,
            owner=owner,
            expires_at=now + self.ttl_seconds,
        )
        self._holds[hold_id] = hold
        return hold

    def take(self, hold_id: str, owner: str) -> Hold:
        now = self._clock()
        hold = self._holds.get(hold_id)
        if hold is None or hold.owner != owner:
            raise HoldNotFound(hold_id)
        self._holds.pop(hold_id, None)
        if hold.expires_at < now:
            raise HoldNotFound(hold_id)
        return hold

    def _prune(self, now: float) -> None:
        expired = [hid for hid, h in self._holds.items() if h.expires_at < now]
        for hid in expired:
            self._holds.pop(hid, None)
