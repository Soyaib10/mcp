"""Tiny local mock of the booking API for testing rooms-mcp.

Run:  uv run dev/mock_booking_api.py
Then set BOOKING_API_URL=http://127.0.0.1:8001 in .env.
Data lives in memory and resets when the server stops.
"""

import json
import os
import threading
from datetime import date
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

HOST = "127.0.0.1"
PORT = int(os.environ.get("MOCK_PORT", "8001"))

ROOMS = [
    {"id": 1, "name": "Sunrise Hall", "seats": 6},
    {"id": 2, "name": "Quiet Room", "seats": 3},
    {"id": 3, "name": "Board Room", "seats": 12},
    {"id": 4, "name": "Workshop Room", "seats": 20},
]

BOOKINGS = [
    {"id": 1, "room_id": 2, "day": "2027-03-02", "hour": 10},
]

AGENDA = """# Spring Workshop Agenda

All sessions are on 2027-03-02.

| Time  | Session                     |
|-------|-----------------------------|
| 10:00 | Opening and welcome         |
| 11:00 | Building MCP servers        |
| 13:00 | Testing tools with Inspector |
"""

_lock = threading.Lock()


class BookingHandler(BaseHTTPRequestHandler):
    def _send_json(self, status: int, body) -> None:
        payload = json.dumps(body).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(payload)))
        self.end_headers()
        self.wfile.write(payload)

    def _send_text(self, status: int, body: str, content_type: str) -> None:
        payload = body.encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(payload)))
        self.end_headers()
        self.wfile.write(payload)

    def _read_json(self):
        length = int(self.headers.get("Content-Length", "0"))
        raw = self.rfile.read(length) if length else b"{}"
        return json.loads(raw)

    def do_GET(self):
        parsed = urlparse(self.path)
        if parsed.path == "/rooms":
            self._send_json(200, ROOMS)
            return
        if parsed.path == "/bookings":
            day = parse_qs(parsed.query).get("day", [None])[0]
            with _lock:
                result = [b for b in BOOKINGS if day is None or b["day"] == day]
            self._send_json(200, result)
            return
        if parsed.path == "/agenda":
            self._send_text(200, AGENDA, "text/markdown")
            return
        self._send_json(404, {"error": "not found"})

    def do_POST(self):
        parsed = urlparse(self.path)
        if parsed.path != "/bookings":
            self._send_json(404, {"error": "not found"})
            return

        try:
            body = self._read_json()
        except (json.JSONDecodeError, ValueError):
            self._send_json(400, {"error": "body must be valid JSON"})
            return

        room_id = body.get("room_id")
        day = body.get("day")
        hour = body.get("hour")
        booked_by = body.get("booked_by")

        if not isinstance(booked_by, str) or not booked_by:
            self._send_json(400, {"error": "booked_by must be a non-empty string"})
            return
        if not isinstance(room_id, int) or room_id < 1:
            self._send_json(400, {"error": "room_id must be a positive integer"})
            return
        if not isinstance(hour, int) or not 0 <= hour <= 23:
            self._send_json(400, {"error": "hour must be an integer from 0 to 23"})
            return
        try:
            date.fromisoformat(day)
        except (TypeError, ValueError):
            self._send_json(400, {"error": "day must be a date in YYYY-MM-DD format"})
            return

        if not any(r["id"] == room_id for r in ROOMS):
            self._send_json(404, {"error": f"no room with id {room_id}"})
            return

        with _lock:
            for b in BOOKINGS:
                if b["room_id"] == room_id and b["day"] == day and b["hour"] == hour:
                    self._send_json(
                        409, {"error": "room already booked for that day and hour"}
                    )
                    return
            booking = {
                "id": len(BOOKINGS) + 1,
                "room_id": room_id,
                "day": day,
                "hour": hour,
                "booked_by": booked_by,
            }
            BOOKINGS.append(booking)
        self._send_json(201, booking)


if __name__ == "__main__":
    server = ThreadingHTTPServer((HOST, PORT), BookingHandler)
    print(f"Mock booking API on http://{HOST}:{PORT} (Ctrl+C to stop)")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
