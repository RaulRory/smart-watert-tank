import json
from unittest.mock import patch
from urllib.error import HTTPError, URLError
from urllib.request import Request

import pytest

from src.application.ports.notification_port import (
    NotificationDeliveryError,
)
from src.infrastructure.notifications.telegram_notifier import (
    TelegramNotifier,
)


def test_should_send_notification() -> None:
    notifier = TelegramNotifier(
        token="123:TEST_TOKEN",
        chat_id=1234,
    )

    message = "Caixa-d'água cheia"

    with patch(
        "src.infrastructure.notifications.telegram_notifier.urlopen"
    ) as http_mock:
        response = http_mock.return_value.__enter__.return_value
        response.read.return_value = b'{"ok": true}'

        notifier.send(message)

        request = http_mock.call_args.args[0]

        assert isinstance(request, Request)
        assert request.get_method() == "POST"

        assert request.full_url == (
            "https://api.telegram.org/bot123:TEST_TOKEN/sendMessage"
        )

        assert request.data is not None

        assert json.loads(request.data) == {
            "chat_id": 1234,
            "text": f"<b>{message}</b>",
            "parse_mode": "HTML",
        }

        assert http_mock.call_args.kwargs["timeout"] == 5.0


@pytest.mark.parametrize(
    "body",
    [
        b'{"ok": false}',
        b"invalid json",
        b"[]",
    ],
)
def test_should_raise_when_response_is_invalid(
    body: bytes,
) -> None:
    notifier = TelegramNotifier(
        token="123:TEST_TOKEN",
        chat_id=1234,
    )

    with patch(
        "src.infrastructure.notifications.telegram_notifier.urlopen"
    ) as http_mock:
        response = http_mock.return_value.__enter__.return_value
        response.read.return_value = body

        with pytest.raises(NotificationDeliveryError):
            notifier.send("Test message")


@pytest.mark.parametrize(
    "error",
    [
        TimeoutError(),
        URLError("Connection failed"),
        HTTPError(
            url="https://example.invalid",
            code=401,
            msg="Unauthorized",
            hdrs=None,
            fp=None,
        ),
    ],
)
def test_should_raise_when_connection_fails(
    error: OSError,
) -> None:
    notifier = TelegramNotifier(
        token="123:TEST_TOKEN",
        chat_id=1234,
    )

    with patch(
        "src.infrastructure.notifications.telegram_notifier.urlopen",
        side_effect=error,
    ):
        with pytest.raises(NotificationDeliveryError):
            notifier.send("Test message")
