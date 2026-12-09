"""Fall detection logic. Pure Python: no camera, no model, easy to test.

A person counts as "down" when their torso is close to horizontal. An alert
fires when someone stays down for `hold_seconds`. Lying on a sofa or bed is
handled with per-camera ignore zones.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from enum import Enum
from typing import Sequence

# MediaPipe pose landmark indices
LEFT_SHOULDER, RIGHT_SHOULDER = 11, 12
LEFT_HIP, RIGHT_HIP = 23, 24


@dataclass(frozen=True)
class Keypoint:
    """A body landmark. x and y are fractions of the image (0 to 1)."""

    x: float
    y: float
    visibility: float = 1.0


class Posture(Enum):
    UPRIGHT = "upright"
    DOWN = "down"
    UNKNOWN = "unknown"


@dataclass(frozen=True)
class FallConfig:
    horizontal_angle_deg: float = 60.0
    hold_seconds: float = 20.0
    grace_seconds: float = 5.0
    recover_seconds: float = 10.0
    min_visibility: float = 0.5


Zone = tuple[float, float, float, float]  # x1, y1, x2, y2 as image fractions


def torso_angle_deg(
    keypoints: Sequence[Keypoint], aspect_ratio: float = 1.0
) -> float:
    """Torso tilt from vertical: 0 is standing straight, 90 is lying flat.

    `aspect_ratio` is image width / height, needed because keypoints are
    normalized and a wide image would otherwise distort the angle.
    """
    shoulder_x = (keypoints[LEFT_SHOULDER].x + keypoints[RIGHT_SHOULDER].x) / 2
    shoulder_y = (keypoints[LEFT_SHOULDER].y + keypoints[RIGHT_SHOULDER].y) / 2
    hip_x = (keypoints[LEFT_HIP].x + keypoints[RIGHT_HIP].x) / 2
    hip_y = (keypoints[LEFT_HIP].y + keypoints[RIGHT_HIP].y) / 2
    dx = (shoulder_x - hip_x) * aspect_ratio
    dy = shoulder_y - hip_y
    return math.degrees(math.atan2(abs(dx), abs(dy)))


def hip_center(keypoints: Sequence[Keypoint]) -> tuple[float, float]:
    return (
        (keypoints[LEFT_HIP].x + keypoints[RIGHT_HIP].x) / 2,
        (keypoints[LEFT_HIP].y + keypoints[RIGHT_HIP].y) / 2,
    )


def in_any_zone(point: tuple[float, float], zones: Sequence[Zone]) -> bool:
    x, y = point
    return any(x1 <= x <= x2 and y1 <= y <= y2 for x1, y1, x2, y2 in zones)


def classify(
    keypoints: Sequence[Keypoint],
    config: FallConfig,
    aspect_ratio: float = 1.0,
) -> Posture:
    torso = (LEFT_SHOULDER, RIGHT_SHOULDER, LEFT_HIP, RIGHT_HIP)
    if len(keypoints) <= max(torso):
        return Posture.UNKNOWN
    if any(keypoints[i].visibility < config.min_visibility for i in torso):
        return Posture.UNKNOWN
    angle = torso_angle_deg(keypoints, aspect_ratio)
    return Posture.DOWN if angle >= config.horizontal_angle_deg else Posture.UPRIGHT


class FallDetector:
    """Tracks one camera and decides when to raise a fall alert.

    Call `update` once per analyzed frame with every person seen in it.
    It returns True exactly once per incident, when someone has been down
    for `hold_seconds`. The alert re-arms after `recover_seconds` with
    nobody down.
    """

    def __init__(self, config: FallConfig, ignore_zones: Sequence[Zone] = ()):
        self.config = config
        self.ignore_zones = tuple(ignore_zones)
        self._down_since: float | None = None
        self._last_down: float | None = None
        self._alerted = False

    def update(
        self,
        now: float,
        people: Sequence[Sequence[Keypoint]],
        aspect_ratio: float = 1.0,
    ) -> bool:
        someone_down = any(
            classify(person, self.config, aspect_ratio) is Posture.DOWN
            and not in_any_zone(hip_center(person), self.ignore_zones)
            for person in people
        )

        if someone_down:
            if self._down_since is None:
                self._down_since = now
            self._last_down = now
        elif self._last_down is not None:
            gap = now - self._last_down
            limit = (
                self.config.recover_seconds
                if self._alerted
                else self.config.grace_seconds
            )
            if gap > limit:
                self._down_since = None
                self._last_down = None
                self._alerted = False

        if (
            someone_down
            and not self._alerted
            and self._down_since is not None
            and now - self._down_since >= self.config.hold_seconds
        ):
            self._alerted = True
            return True
        return False

    @property
    def seconds_down(self) -> float:
        if self._down_since is None or self._last_down is None:
            return 0.0
        return self._last_down - self._down_since
