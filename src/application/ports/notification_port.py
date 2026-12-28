class NotificationPort:
    def send(self, message: str) -> None:
        raise NotImplementedError(
            "Notification adapter must implement send"
        )