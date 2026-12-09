"""Reads a camera stream in a background thread, keeping only the newest frame.

Frames live in memory only. Nothing here writes video or images to disk.
"""

from __future__ import annotations

import threading
import time

import cv2
import numpy as np


class LatestFrameReader:
    """Always hands out the most recent frame, so analysis never lags behind."""

    def __init__(self, source: str | int, reconnect_seconds: float = 5.0):
        self.source = source
        self.reconnect_seconds = reconnect_seconds
        self._frame: np.ndarray | None = None
        self._frame_time = 0.0
        self._lock = threading.Lock()
        self._stop = threading.Event()
        self._thread = threading.Thread(target=self._run, daemon=True)

    def start(self) -> "LatestFrameReader":
        self._thread.start()
        return self

    def stop(self) -> None:
        self._stop.set()
        self._thread.join(timeout=5)

    def read(self) -> tuple[np.ndarray | None, float]:
        """Returns (frame, time it was captured). The frame is handed out once."""
        with self._lock:
            frame, self._frame = self._frame, None
            return frame, self._frame_time

    @property
    def last_frame_time(self) -> float:
        with self._lock:
            return self._frame_time

    def _run(self) -> None:
        while not self._stop.is_set():
            capture = cv2.VideoCapture(self.source)
            while not self._stop.is_set():
                ok, frame = capture.read()
                if not ok:
                    break
                with self._lock:
                    self._frame = frame
                    self._frame_time = time.time()
            capture.release()
            self._stop.wait(self.reconnect_seconds)
