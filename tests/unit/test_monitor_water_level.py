import pytest

from src.application.monitor_water_level import MonitorWaterLevel
from src.domain.water_level_policy import WaterLevelPolicy
from src.domain.water_level_status import WaterLevelStatus
from src.domain.water_tank import WaterTank


def test_should_monitor_water_level(tank: WaterTank) -> None:
    # Given
    policy = WaterLevelPolicy(
        tank=tank,
        low_level=20,
        almost_full_level=55,
        critical_level=61,
    )

    monitor = MonitorWaterLevel(tank, policy)

    # When
    report = monitor.execute(
        level=26,
        net_flow_lph=460,
    )

    # Then
    assert report.level_cm == 26
    assert report.volume_l == 377
    assert report.remaining_volume_l == 478.5
    assert report.fill_percentage == pytest.approx(44.07, abs=0.01)
    assert report.status == WaterLevelStatus.NORMAL

    assert report.filling_time_minutes == pytest.approx(
        62.41, abs=0.01
    )

    assert report.time_until_overflow_minutes == pytest.approx(
        69.03, abs=0.01
    )
    
@pytest.mark.parametrize(
    "level, expected_volume, expected_status",
    [
        (20, 290.0, WaterLevelStatus.LOW_LEVEL),
        (26, 377.0, WaterLevelStatus.NORMAL),
        (55, 797.5, WaterLevelStatus.ALMOST_FULL),
        (59, 855.5, WaterLevelStatus.FULL),
        (61, 884.5, WaterLevelStatus.CRITICAL),
        (62.5, 906.25, WaterLevelStatus.OVERFLOW),
    ],
)
def test_should_report_water_level(
    monitor: MonitorWaterLevel,
    level: float,
    expected_volume: float,
    expected_status: str,
) -> None:
    # When
    report = monitor.execute(level, 460)

    # Then
    assert report.volume_l == pytest.approx(expected_volume)
    assert report.status == expected_status

def test_should_monitor_without_known_flow_rate(monitor: MonitorWaterLevel) -> None:
    # When
    report = monitor.execute(level=26)

    # Then
    assert report.volume_l == 377
    assert report.status == WaterLevelStatus.NORMAL
    assert report.filling_time_minutes is None
    assert report.time_until_overflow_minutes is None

@pytest.mark.parametrize("level", [-1, 68])
def test_should_reject_invalid_water_level(monitor: MonitorWaterLevel, level: float) -> None:
    with pytest.raises(ValueError):
        monitor.execute(level, 460)

@pytest.mark.parametrize(
    "flow_rate",
    [float("nan"), float("inf"), float("-inf")],
)
def test_should_reject_invalid_flow_rate(monitor: MonitorWaterLevel, flow_rate: float) -> None:
    with pytest.raises(ValueError):
        monitor.execute(26, flow_rate)
