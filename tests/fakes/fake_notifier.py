from src.application.ports.notification_port import NotificationPort


class FakeNotifier(NotificationPort):
    def __init__(self) -> None:
        self._messages: list[str] = []

    def send(self, message: str) -> None:
        self._messages.append(message)

    def get_messages(self) -> list[str]:
        return self._messages.copy()
