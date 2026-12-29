from src.application.ports.notification_port import NotificationPort
from tests.fakes.fake_notifier import FakeNotifier


def test_should_record_sent_notification() -> None:
    # Given
    notifier = FakeNotifier()
    message = "Water tank is full"

    # When
    notifier.send(message)

    # Then
    assert notifier.get_messages() == [message]


def test_should_record_notifications_in_order() -> None:
    # Given
    notifier = FakeNotifier()

    # When
    notifier.send("ALMOST_FULL")
    notifier.send("FULL")
    notifier.send("CRITICAL")

    # Then
    assert notifier.get_messages() == [
        "ALMOST_FULL",
        "FULL",
        "CRITICAL",
    ]


def test_should_not_share_messages_between_instances() -> None:
    # Given
    first_notifier = FakeNotifier()
    second_notifier = FakeNotifier()

    # When
    first_notifier.send("FULL")

    # Then
    assert first_notifier.get_messages() == ["FULL"]
    assert second_notifier.get_messages() == []


def test_should_send_using_notification_port() -> None:
    # Given
    fake = FakeNotifier()
    notifier: NotificationPort = fake

    # When
    notifier.send("FULL")

    # Then
    assert fake.get_messages() == ["FULL"]
