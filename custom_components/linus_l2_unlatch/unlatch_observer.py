"""Observe a confirmed latch retraction without sending BLE commands."""
from __future__ import annotations

import asyncio
import logging
from collections.abc import Callable
from typing import Any

_LOGGER = logging.getLogger(__name__)


def is_unlatched_status(frame: bytes) -> bool:
    """Accept only the verified lock-only status notification, not an ACK."""
    return (
        len(frame) == 18
        and frame[0] == 0xBB
        and frame[1] == 0x02
        and frame[4] == 0x02
        and frame[8] == 0x0A
    )


class UnlatchObserver:
    """Temporarily observe the shared session without altering its normal parser."""

    def __init__(self) -> None:
        self._cancel: Callable[[], None] | None = None

    def cancel(self) -> None:
        """Restore the original callback and cancel the timeout."""
        if self._cancel is not None:
            self._cancel()

    def arm(self, session: Any, on_confirmed: Callable[[], None]) -> bool:
        """Observe one open operation for at most 15 seconds."""
        self.cancel()
        original = getattr(session, "_state_callback", None)
        if not callable(original):
            return False

        timer: asyncio.TimerHandle | None = None

        def restore() -> None:
            if timer is not None:
                timer.cancel()
            if getattr(session, "_state_callback", None) is observe:
                session._state_callback = original
            if self._cancel is restore:
                self._cancel = None

        def observe(frame: bytes) -> None:
            # Preserve all of the library's ordinary processing.
            original(frame)
            if self._cancel is not restore or not is_unlatched_status(frame):
                return
            restore()
            try:
                on_confirmed()
            except Exception:
                # Reporting must never interrupt the normal BLE session.
                _LOGGER.exception("Failed to publish confirmed unlatch")

        session._state_callback = observe
        self._cancel = restore
        timer = asyncio.get_running_loop().call_later(15, restore)
        return True
