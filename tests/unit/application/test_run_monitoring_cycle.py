import pytest

from src.application.monitor_water_level import MonitorWaterLevel
from src.application.notification_policy import NotificationPolicy
from src.application.notify_water_level import NotifyWaterLevel
from src.application.run_monitoring_cycle import RunMonitoringCycle
from src.domain.water_level_policy import WaterLevelPolicy
from src.domain.water_tank import WaterTank
from tests.fakes.fake_notifier import FakeNotifier
from tests.fakes.fake_water_level_reader import FakeWaterLevelReader


@pytest.mark.parametrize(
    "level, expected_status, expected_volume, messages_count",
    [
        (40, "NORMAL", 580, 0),
        (59, "FULL", 855.5, 1),
        (61, "CRITICAL", 884.5, 1),
        (62.5, "OVERFLOW", 906.25, 1),
    ],
)
def test_should_execute_monitoring_cycle(
    tank: WaterTank,
    level: float,
    expected_status: str,
    expected_volume: float,
    messages_count: int,
) -> None:

    # Given
    reader = FakeWaterLevelReader(level)
    notifier = FakeNotifier()

    monitor = MonitorWaterLevel(
        tank,
        WaterLevelPolicy(tank, 20, 55, 61),
    )

    notification = NotifyWaterLevel(
        policy=NotificationPolicy(),
        notifier=notifier,
    )

    cycle = RunMonitoringCycle(
        reader=reader,
        monitor=monitor,
        notification=notification,
    )

    # When
    report = cycle.execute(
        net_flow_lph=460,
        pump_running=True,
    )

    # Then
    assert report.level_cm == level
    assert report.status == expected_status
    assert report.volume_l == pytest.approx(expected_volume)
    assert len(notifier.get_messages()) == messages_count


def test_should_preserve_notification_state_between_cycles(
    tank: WaterTank,
) -> None:

    # Given
    reader = FakeWaterLevelReader(59)
    notifier = FakeNotifier()

    monitor = MonitorWaterLevel(
        tank,
        WaterLevelPolicy(tank, 20, 55, 61),
    )

    notification = NotifyWaterLevel(
        policy=NotificationPolicy(),
        notifier=notifier,
    )

    cycle = RunMonitoringCycle(
        reader=reader,
        monitor=monitor,
        notification=notification,
    )

    # When
    for level in [59, 60, 61, 61.5]:
        reader.set_level_cm(level)
        cycle.execute(pump_running=True)

    # Then
    messages = notifier.get_messages()

    assert len(messages) == 2
    assert "FULL" in messages[0]
    assert "CRITICAL" in messages[1]
