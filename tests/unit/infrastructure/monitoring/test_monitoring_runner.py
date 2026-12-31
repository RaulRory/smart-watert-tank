from unittest.mock import patch

from src.domain.water_tank import WaterTank
from src.domain.water_level_policy import WaterLevelPolicy

from src.application.monitor_water_level import MonitorWaterLevel
from src.application.notify_water_level import NotifyWaterLevel
from src.application.notification_policy import NotificationPolicy
from src.application.run_monitoring_cycle import RunMonitoringCycle

from src.infrastructure.readers.simulated_water_level_reader import (
    SimulatedWaterLevelReader,
)

from src.infrastructure.monitoring.monitoring_runner import (
    run_monitoring,
)

from tests.fakes.fake_notifier import FakeNotifier

from src.application.ports.notification_port import (
    NotificationDeliveryError,
)

def build_cycle(
    tank: WaterTank,
    levels: list[float],
) -> tuple[RunMonitoringCycle, FakeNotifier]:

    reader = SimulatedWaterLevelReader(levels)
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

    return cycle, notifier

def test_should_execute_multiple_monitoring_cycles(
    tank: WaterTank,
) -> None:

    # Given
    cycle, notifier = build_cycle(
        tank,
        [59, 60, 61],
    )

    conditions = [
        (True, 460.0),
        (True, 460.0),
        (True, 460.0),
    ]

    # When
    with patch(
        "src.infrastructure.monitoring.monitoring_runner.sleep"
    ) as sleep_mock:

        run_monitoring(
            cycle=cycle,
            conditions=conditions,
            interval_seconds=1.2,
        )

    # Then
    messages = notifier.get_messages()

    assert len(messages) == 2
    assert "FULL" in messages[0]
    assert "CRITICAL" in messages[1]

    assert sleep_mock.call_count == 2

def test_should_continue_after_notification_failure(
    tank: WaterTank,
) -> None:

    # Given
    cycle, notifier = build_cycle(
        tank,
        [61, 61, 61],
    )

    conditions = [(True, 460.0)] * 3

    # When
    with (
        patch.object(
            notifier,
            "send",
            side_effect=[
                NotificationDeliveryError("Connection failed"),
                None,
            ],
        ) as send_mock,
        patch(
            "src.infrastructure.monitoring.monitoring_runner.sleep"
        ),
    ):
        run_monitoring(
            cycle=cycle,
            conditions=conditions,
        )

    # Then
    assert send_mock.call_count == 2