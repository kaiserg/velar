"""Loads config.yaml and the .env file."""

from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path

import yaml

from .fall import FallConfig, Zone


@dataclass(frozen=True)
class CameraConfig:
    name: str
    source: str | int
    ignore_zones: tuple[Zone, ...] = ()


@dataclass(frozen=True)
class AlertConfig:
    attach_skeleton: bool = True
    offline_seconds: float = 60.0
    telegram_token: str = ""
    telegram_chat_id: str = ""


@dataclass(frozen=True)
class Config:
    model_path: Path
    cameras: tuple[CameraConfig, ...]
    fps: float = 5.0
    frame_width: int = 640
    fall: FallConfig = field(default_factory=FallConfig)
    alerts: AlertConfig = field(default_factory=AlertConfig)


def load_env(path: Path) -> None:
    """Reads KEY=VALUE lines into the environment without overriding it."""
    if not path.is_file():
        return
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, _, value = line.partition("=")
        os.environ.setdefault(key.strip(), value.strip().strip("\"'"))


def load_config(path: Path) -> Config:
    path = path.resolve()
    load_env(path.parent / ".env")
    raw = yaml.safe_load(path.read_text(encoding="utf-8")) or {}

    cameras = []
    for cam in raw.get("cameras") or []:
        zones = tuple(tuple(float(v) for v in zone) for zone in cam.get("ignore_zones") or [])
        for zone in zones:
            if len(zone) != 4:
                raise ValueError(
                    f"Cámara {cam.get('name')}: cada zona necesita 4 valores [x1, y1, x2, y2]"
                )
        cameras.append(
            CameraConfig(name=str(cam["name"]), source=cam["source"], ignore_zones=zones)
        )
    if not cameras:
        raise ValueError("config.yaml no define ninguna cámara")

    alerts_raw = raw.get("alerts") or {}
    model_path = Path(raw.get("model_path", "models/pose_landmarker_lite.task"))
    if not model_path.is_absolute():
        model_path = path.parent / model_path

    return Config(
        model_path=model_path,
        cameras=tuple(cameras),
        fps=float(raw.get("fps", 5)),
        frame_width=int(raw.get("frame_width", 640)),
        fall=FallConfig(**(raw.get("fall") or {})),
        alerts=AlertConfig(
            attach_skeleton=bool(alerts_raw.get("attach_skeleton", True)),
            offline_seconds=float(alerts_raw.get("offline_seconds", 60)),
            telegram_token=os.environ.get("TELEGRAM_BOT_TOKEN", ""),
            telegram_chat_id=os.environ.get("TELEGRAM_CHAT_ID", ""),
        ),
    )
