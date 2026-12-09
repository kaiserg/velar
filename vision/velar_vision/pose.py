"""Pose estimation with MediaPipe (Apache 2.0), running fully on this machine."""

from __future__ import annotations

from pathlib import Path

import cv2
import mediapipe as mp
import numpy as np
from mediapipe.tasks.python import BaseOptions, vision

from .fall import Keypoint


class PoseEstimator:
    def __init__(self, model_path: Path, max_people: int = 3):
        if not model_path.is_file():
            raise FileNotFoundError(
                f"No se encontró el modelo en {model_path}. "
                "Descargalo con: python vision/scripts/download_model.py"
            )
        options = vision.PoseLandmarkerOptions(
            base_options=BaseOptions(model_asset_path=str(model_path)),
            running_mode=vision.RunningMode.VIDEO,
            num_poses=max_people,
        )
        self._landmarker = vision.PoseLandmarker.create_from_options(options)
        self._last_timestamp_ms = 0

    def detect(self, frame_bgr: np.ndarray, timestamp: float) -> list[list[Keypoint]]:
        """Returns one list of keypoints per person found in the frame."""
        # MediaPipe requires strictly increasing timestamps.
        timestamp_ms = max(int(timestamp * 1000), self._last_timestamp_ms + 1)
        self._last_timestamp_ms = timestamp_ms

        rgb = cv2.cvtColor(frame_bgr, cv2.COLOR_BGR2RGB)
        image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb)
        result = self._landmarker.detect_for_video(image, timestamp_ms)
        return [
            [Keypoint(lm.x, lm.y, lm.visibility or 0.0) for lm in person]
            for person in result.pose_landmarks
        ]

    def close(self) -> None:
        self._landmarker.close()
