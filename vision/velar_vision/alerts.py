"""Sends alerts to Telegram. Only text and, optionally, a stick-figure image."""

from __future__ import annotations

import logging

import requests

from .config import AlertConfig

log = logging.getLogger("velar.alerts")


class Alerter:
    def __init__(self, config: AlertConfig):
        self.config = config
        self.enabled = bool(config.telegram_token and config.telegram_chat_id)
        if not self.enabled:
            log.warning(
                "Telegram no está configurado: las alertas solo se muestran en consola"
            )

    def send(self, text: str, skeleton_png: bytes | None = None) -> bool:
        """Returns True when the alert reached Telegram."""
        log.warning("ALERTA: %s", text)
        if not self.enabled:
            return False
        base = f"https://api.telegram.org/bot{self.config.telegram_token}"
        try:
            if skeleton_png and self.config.attach_skeleton:
                response = requests.post(
                    f"{base}/sendPhoto",
                    data={"chat_id": self.config.telegram_chat_id, "caption": text},
                    files={"photo": ("silueta.png", skeleton_png, "image/png")},
                    timeout=15,
                )
            else:
                response = requests.post(
                    f"{base}/sendMessage",
                    data={"chat_id": self.config.telegram_chat_id, "text": text},
                    timeout=15,
                )
            response.raise_for_status()
            return True
        except requests.RequestException as error:
            # Never log the URL: it contains the bot token.
            log.error("No se pudo enviar la alerta a Telegram (%s)", type(error).__name__)
            return False
