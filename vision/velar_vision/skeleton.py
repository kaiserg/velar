"""Draws stick figures on a black canvas.

This is the only image Velar ever produces. The camera frame is never drawn,
saved or sent: an alert shows posture, not the person.
"""

from __future__ import annotations

from typing import Sequence

import cv2
import numpy as np

from .fall import Keypoint

# Pairs of MediaPipe pose landmarks joined by a line
BONES = (
    (11, 12), (11, 23), (12, 24), (23, 24),  # torso
    (11, 13), (13, 15), (12, 14), (14, 16),  # arms
    (23, 25), (25, 27), (24, 26), (26, 28),  # legs
)
HEAD = 0  # nose


def draw_skeletons(
    people: Sequence[Sequence[Keypoint]],
    width: int = 640,
    height: int = 480,
    min_visibility: float = 0.3,
) -> np.ndarray:
    canvas = np.zeros((height, width, 3), dtype=np.uint8)

    def to_pixel(kp: Keypoint) -> tuple[int, int]:
        return int(kp.x * width), int(kp.y * height)

    for person in people:
        for a, b in BONES:
            if len(person) <= max(a, b):
                continue
            if min(person[a].visibility, person[b].visibility) < min_visibility:
                continue
            cv2.line(canvas, to_pixel(person[a]), to_pixel(person[b]), (255, 255, 255), 3)
        if len(person) > HEAD and person[HEAD].visibility >= min_visibility:
            cv2.circle(canvas, to_pixel(person[HEAD]), 14, (255, 255, 255), 3)
    return canvas


def to_png(canvas: np.ndarray) -> bytes:
    ok, encoded = cv2.imencode(".png", canvas)
    if not ok:
        raise RuntimeError("No se pudo codificar la silueta")
    return encoded.tobytes()
