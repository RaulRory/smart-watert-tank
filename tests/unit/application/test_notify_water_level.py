from src.application.monitor_water_level import MonitorWaterLevel
from src.application.notification_policy import NotificationPolicy
from src.application.notify_water_level import NotifyWaterLevel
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