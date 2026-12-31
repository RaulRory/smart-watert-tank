import json

from html import escape
from http.client import HTTPException
from urllib.error import HTTPError
from urllib.request import Request, urlopen

from src.application.ports.notification_port import (
    NotificationDeliveryError,
    NotificationPort,
)


class TelegramNotifier(NotificationPort):

    def __init__(
        self,
        token: str,
        chat_id: int,
        timeout_seconds: float = 5.0,
    ) -> None:
        self._token = token
        self._chat_id = chat_id
        self._timeout_seconds = timeout_seconds

    def send(self, message: str) -> None:
        url = (
            f"https://api.telegram.org/bot"
            f"{self._token}/sendMessage"
        )

        payload = json.dumps({
            "chat_id": self._chat_id,
            "text": self._format_message(message),
            "parse_mode": "HTML",
        }).encode("utf-8")

        request = Request(
            url,
            data=payload,
            headers={
                "Content-Type": "application/json",
            },
            method="POST",
        )

        try:
            with urlopen(
                request,
                timeout=self._timeout_seconds,
            ) as response:
                result = json.loads(response.read())

        except HTTPError as error:
            raise NotificationDeliveryError(
                f"Telegram HTTP error: {error.code}"
            ) from None

        except (OSError, HTTPException):
            raise NotificationDeliveryError(
                "Telegram connection failed"
            ) from None

        except (json.JSONDecodeError, UnicodeDecodeError):
            raise NotificationDeliveryError(
                "Invalid Telegram response"
            ) from None

        if not isinstance(result, dict) or result.get("ok") is not True:
            raise NotificationDeliveryError(
                "Telegram rejected the message"
            )

    def _format_message(self, message: str) -> str:
        lines = message.split("\n")

        return "\n".join(
            f"<b>{escape(line, quote=False)}</b>"
            if index < 2
            else escape(line, quote=False)
            for index, line in enumerate(lines)
        )