"""§3.3: при одновременных запросах на один слот успешен ровно один.

Запросы идут параллельно из потоков в настоящий HTTP-сервер (uvicorn), а не через TestClient,
который обрабатывает запросы по одному.
"""

from __future__ import annotations

import socket
import threading
import time
from concurrent.futures import ThreadPoolExecutor

import httpx
import uvicorn
from conftest import TEACHER

from app.main import create_app

STUDENTS = ["u-st-1", "u-st-2", "u-st-3", "u-st-4"]


def _free_port() -> int:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def test_concurrency__one_slot_many_students(store, clock):
    port = _free_port()
    server = uvicorn.Server(uvicorn.Config(create_app(store, clock), port=port, log_level="warning"))
    thread = threading.Thread(target=server.run, daemon=True)
    thread.start()
    base = f"http://127.0.0.1:{port}"
    try:
        for _ in range(100):
            if server.started:
                break
            time.sleep(0.05)
        w = httpx.post(
            f"{base}/api/windows",
            headers={"X-User-Id": TEACHER},
            json={"startsAt": "2026-12-04T12:00:00Z", "endsAt": "2026-12-04T12:15:00Z", "hostId": "u-as-1"},
        ).json()
        slot = w["slots"][0]["id"]
        barrier = threading.Barrier(len(STUDENTS))

        def book(student: str) -> httpx.Response:
            barrier.wait()
            return httpx.post(
                f"{base}/api/bookings",
                headers={"X-User-Id": student},
                json={"slotId": slot, "assignmentId": "hw-3"},
                timeout=10,
            )

        with ThreadPoolExecutor(len(STUDENTS)) as pool:
            responses = list(pool.map(book, STUDENTS))

        codes = sorted(r.status_code for r in responses)
        assert codes == [201, 409, 409, 409], [r.text for r in responses]
        assert {r.json()["code"] for r in responses if r.status_code == 409} == {"SLOT_TAKEN"}
        with store.read() as c:
            assert (
                c.execute(
                    "SELECT COUNT(*) FROM bookings WHERE slot_id = ? AND status = 'active'", (slot,)
                ).fetchone()[0]
                == 1
            )
    finally:
        server.should_exit = True
        thread.join(timeout=5)
