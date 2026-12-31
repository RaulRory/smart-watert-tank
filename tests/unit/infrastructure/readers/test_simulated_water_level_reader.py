import pytest

from src.application.ports.water_level_reader_port import (
    WaterLevelReadError,
)
from src.infrastructure.readers.simulated_water_level_reader import (
    SimulatedWaterLevelReader,
)


@pytest.mark.parametrize(
    "levels",
    [
        [20, 30, 40],
        [59, 61, 62.5],
        [62.5, 50, 30, 20],
    ],
)
def test_should_return_levels_in_sequence(
    levels: list[float],
) -> None:

    # Given
    reader = SimulatedWaterLevelReader(levels)

    # When
    readings = [reader.read_level_cm() for _ in levels]

    # Then
    assert readings == levels


def test_should_raise_when_readings_are_exhausted() -> None:

    # Given
    reader = SimulatedWaterLevelReader([59])

    reader.read_level_cm()

    # When / Then
    with pytest.raises(WaterLevelReadError):
        reader.read_level_cm()
