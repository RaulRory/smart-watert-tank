import pytest

from src.application.ports.water_level_reader_port import (
    WaterLevelReadError,
)
from src.infrastructure.sensors.ultrasonic_distance_reader import (
    UltrasonicDistanceReader,
)
from src.infrastructure.sensors.ultrasonic_water_level_reader import (
    UltrasonicWaterLevelReader,
)


@pytest.mark.parametrize(
    ("pulse_us", "expected_level"),
    [
        (3499, 30),
        (1808, 59),
        (1749, 60),
    ],
)
def test_should_read_water_level_from_ultrasonic_distance(
    pulse_us: int,
    expected_level: float,
) -> None:
    # Given
    distance_reader = UltrasonicDistanceReader(
        read_pulse_us=lambda: pulse_us,
    )

    reader = UltrasonicWaterLevelReader(
        distance_reader=distance_reader,
        sensor_height_cm=90,
        tank_height_cm=67,
    )

    # When
    level = reader.read_level_cm()

    # Then
    assert level == pytest.approx(expected_level, abs=0.02)


def test_should_raise_error_when_sensor_reading_fails() -> None:
    # Given
    distance_reader = UltrasonicDistanceReader(
        read_pulse_us=lambda: -2,
    )

    reader = UltrasonicWaterLevelReader(
        distance_reader=distance_reader,
        sensor_height_cm=90,
        tank_height_cm=67,
    )

    # When / Then
    with pytest.raises(WaterLevelReadError):
        reader.read_level_cm()


@pytest.mark.parametrize("pulse_us", [5831, 1167])
def test_should_reject_level_outside_tank_dimensions(
    pulse_us: int,
) -> None:
    # Given
    distance_reader = UltrasonicDistanceReader(
        read_pulse_us=lambda: pulse_us,
    )

    reader = UltrasonicWaterLevelReader(
        distance_reader=distance_reader,
        sensor_height_cm=90,
        tank_height_cm=67,
    )

    # When / Then
    with pytest.raises(WaterLevelReadError):
        reader.read_level_cm()
