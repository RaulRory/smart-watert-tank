import pytest

from src.application.monitor_water_level import MonitorWaterLevel
from src.application.notification_policy import NotificationPolicy
from src.application.notify_water_level import NotifyWaterLevel
from src.application.ports.notification_port import (
    NotificationDeliveryError,
)
from src.domain.water_level_policy import WaterLevelPolicy
from src.domain.water_tank import WaterTank
from tests.fakes.fake_notifier import FakeNotifier


def test_should_notify_when_water_level_is_critical(
    tank: WaterTank,
) -> None:
    # Given
    level_policy = WaterLevelPolicy(tank, 20, 55, 61)

    monitor = MonitorWaterLevel(tank, level_policy)

    report = monitor.execute(
        level=61,
        net_flow_lph=460,
    )

    notifier = FakeNotifier()

    notification = NotifyWaterLevel(
        policy=NotificationPolicy(),
        notifier=notifier,
    )

    # When
    notification.execute(
        report=report,
        pump_running=True,
    )

    # Then
    messages = notifier.get_messages()
    assert len(messages) == 1
    assert "URGENTE" in messages[0]
    assert "CRITICAL" in messages[0]
    assert "61.00 cm" in messages[0]


def test_should_not_notify_when_water_level_is_normal(
    tank: WaterTank,
) -> None:
    # Given
    monitor = MonitorWaterLevel(
        tank,
        WaterLevelPolicy(tank, 20, 55, 61),
    )

    report = monitor.execute(level=26)

    notifier = FakeNotifier()

    notification = NotifyWaterLevel(
        NotificationPolicy(),
        notifier,
    )

    # When
    notification.execute(report)

    # Then
    assert notifier.get_messages() == []


def test_should_notify_critical_level_even_when_pump_is_off(
    tank: WaterTank,
) -> None:
    monitor = MonitorWaterLevel(
        tank,
        WaterLevelPolicy(tank, 20, 55, 61),
    )

    report = monitor.execute(level=61)

    notifier = FakeNotifier()

    notification = NotifyWaterLevel(
        NotificationPolicy(),
        notifier,
    )

    notification.execute(
        report=report,
        pump_running=False,
    )

    messages = notifier.get_messages()
    assert len(messages) == 1
    assert "URGENTE" in messages[0]


@pytest.mark.parametrize(
    "readings, expected_statuses",
    [
        (
            [(59, True), (60, True)],
            ["FULL"],
        ),
        (
            [(59, True), (61, True), (62.5, True)],
            ["FULL", "CRITICAL", "OVERFLOW"],
        ),
        (
            [(61, True), (40, True), (61, True)],
            ["CRITICAL", "CRITICAL"],
        ),
        (
            [
                (59, False),
                (59, True),
                (59, True),
                (59, False),
                (59, True),
            ],
            ["FULL", "FULL"],
        ),
    ],
)
def test_should_notify_only_when_alert_changes(
    tank: WaterTank,
    readings: list[tuple[float, bool]],
    expected_statuses: list[str],
) -> None:
    # Given
    level_policy = WaterLevelPolicy(tank, 20, 55, 61)

    monitor = MonitorWaterLevel(tank, level_policy)

    notifier = FakeNotifier()

    notification = NotifyWaterLevel(
        policy=NotificationPolicy(),
        notifier=notifier,
    )

    # When
    for level, pump_running in readings:
        report = monitor.execute(
            level=level,
            net_flow_lph=460,
        )

        notification.execute(
            report=report,
            pump_running=pump_running,
        )

    # Then
    messages = notifier.get_messages()

    assert len(messages) == len(expected_statuses)

    for message, status in zip(messages, expected_statuses):
        assert status in message


class FailOnceNotifier(FakeNotifier):
    def __init__(self) -> None:
        super().__init__()
        self._should_fail = True

    def send(self, message: str) -> None:
        if self._should_fail:
            self._should_fail = False

            raise NotificationDeliveryError("Temporary connection failure")

        super().send(message)


def test_should_allow_new_attempt_after_delivery_failure(
    tank: WaterTank,
) -> None:
    # Given
    level_policy = WaterLevelPolicy(tank, 20, 55, 61)

    monitor = MonitorWaterLevel(tank, level_policy)

    report = monitor.execute(
        level=61,
        net_flow_lph=460,
    )

    notifier = FailOnceNotifier()

    notification = NotifyWaterLevel(
        policy=NotificationPolicy(),
        notifier=notifier,
    )

    # When
    with pytest.raises(NotificationDeliveryError):
        notification.execute(report, pump_running=True)

    notification.execute(report, pump_running=True)
    notification.execute(report, pump_running=True)

    # Then
    assert len(notifier.get_messages()) == 1
