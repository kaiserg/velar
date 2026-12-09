"""Velar vision service: watches camera streams and alerts on suspected falls.

Run from the repo root:  python -m velar_vision --config config.yaml
"""

from __future__ import annotations

import argparse
import logging
import threading
import time
from datetime import datetime
from pathlib import Path

import cv2

from .alerts import Alerter
from .config import CameraConfig, Config, load_config
from .fall import FallDetector
from .pose import PoseEstimator
from .skeleton import draw_skeletons, to_png
from .stream import LatestFrameReader

log = logging.getLogger("velar")


def watch_camera(
    camera: CameraConfig,
    config: Config,
    alerter: Alerter,
    stop: threading.Event,
    show: bool = False,
) -> None:
    estimator = PoseEstimator(config.model_path)
    detector = FallDetector(config.fall, camera.ignore_zones)
    reader = LatestFrameReader(camera.source).start()
    interval = 1.0 / config.fps
    started = time.time()
    offline_alerted = False
    log.info("Cámara '%s' iniciada", camera.name)

    try:
        while not stop.is_set():
            loop_start = time.time()
            frame, frame_time = reader.read()

            last_seen = reader.last_frame_time or started
            offline = loop_start - last_seen > config.alerts.offline_seconds
            if offline and not offline_alerted:
                alerter.send(f"La cámara '{camera.name}' dejó de responder.")
                offline_alerted = True
            elif not offline and offline_alerted and frame is not None:
                alerter.send(f"La cámara '{camera.name}' volvió a responder.")
                offline_alerted = False

            if frame is not None:
                height, width = frame.shape[:2]
                if width > config.frame_width:
                    scale = config.frame_width / width
                    frame = cv2.resize(frame, (config.frame_width, int(height * scale)))
                    height, width = frame.shape[:2]

                people = estimator.detect(frame, frame_time)
                del frame  # the image is discarded as soon as it is analyzed

                if detector.update(frame_time, people, aspect_ratio=width / height):
                    hour = datetime.fromtimestamp(frame_time).strftime("%H:%M")
                    seconds = int(config.fall.hold_seconds)
                    skeleton = to_png(draw_skeletons(people, width, height))
                    alerter.send(
                        f"Posible caída en '{camera.name}' a las {hour}: "
                        f"hay una persona en el suelo desde hace {seconds} segundos.",
                        skeleton,
                    )

                if show:
                    cv2.imshow(f"velar: {camera.name}", draw_skeletons(people, width, height))
                    if cv2.waitKey(1) & 0xFF == ord("q"):
                        stop.set()

            stop.wait(max(0.0, interval - (time.time() - loop_start)))
    finally:
        reader.stop()
        estimator.close()


def main() -> None:
    parser = argparse.ArgumentParser(description="Velar: detección local de caídas")
    parser.add_argument("--config", type=Path, default=Path("config.yaml"))
    parser.add_argument(
        "--show",
        action="store_true",
        help="muestra la silueta en una ventana (solo con una cámara y opencv-python con interfaz)",
    )
    parser.add_argument(
        "--test-alert", action="store_true", help="envía una alerta de prueba y termina"
    )
    args = parser.parse_args()

    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(name)s %(message)s")
    config = load_config(args.config)
    alerter = Alerter(config.alerts)

    if args.test_alert:
        delivered = alerter.send("Alerta de prueba de Velar.")
        raise SystemExit(0 if delivered else 1)

    stop = threading.Event()
    if args.show:
        # OpenCV windows must run on the main thread.
        if len(config.cameras) > 1:
            parser.error("--show solo funciona con una cámara configurada")
        try:
            watch_camera(config.cameras[0], config, alerter, stop, show=True)
        except KeyboardInterrupt:
            pass
        return

    threads = [
        threading.Thread(
            target=watch_camera, args=(camera, config, alerter, stop), daemon=True
        )
        for camera in config.cameras
    ]
    for thread in threads:
        thread.start()
    try:
        while any(thread.is_alive() for thread in threads):
            time.sleep(1)
    except KeyboardInterrupt:
        log.info("Deteniendo Velar")
        stop.set()
        for thread in threads:
            thread.join(timeout=10)


if __name__ == "__main__":
    main()
