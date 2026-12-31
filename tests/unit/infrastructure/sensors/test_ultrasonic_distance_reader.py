import pytest

from src.application.ports.water_level_reader_port import (
    WaterLevelReadError,
)
from src.infrastructure.sensors.ultrasonic_distance_reader import (
    UltrasonicDistanceReader,
)


@pytest.mark.parametrize(
    "pulse_us, expected_distance_cm",
    [
        (1749, 30),
        (3499, 60),
        (5831, 100),
    ],
)
def test_should_convert_pulse_to_distance(
    pulse_us: int,
    expected_distance_cm: float,
) -> None:
    # Given
    reader = UltrasonicDistanceReader(
        read_pulse_us=lambda: pulse_us,
    )

    # When
    distance = reader.read_distance_cm()

    # Then
    assert distance == pytest.approx(
        expected_distance_cm,
        abs=0.02,
    )


def test_should_read_a_new_pulse_on_every_call() -> None:
    # Given
    pulses = iter([1749, 3499, 5831])

    reader = UltrasonicDistanceReader(
        read_pulse_us=lambda: next(pulses),
    )

    # When
    first = reader.read_distance_cm()
    second = reader.read_distance_cm()
    third = reader.read_distance_cm()

    # Then
    assert first == pytest.approx(30, abs=0.02)
    assert second == pytest.approx(60, abs=0.02)
    assert third == pytest.approx(100, abs=0.02)


@pytest.mark.parametrize("pulse_us", [-2, -1, 0])
def test_should_reject_non_positive_pulses(
    pulse_us: int,
) -> None:
    # Given
    reader = UltrasonicDistanceReader(
        read_pulse_us=lambda: pulse_us,
    )

    # When / Then
    with pytest.raises(WaterLevelReadError):
        reader.read_distance_cm()
