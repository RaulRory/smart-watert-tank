import pytest

from src.application.ports.water_level_reader_port import WaterLevelReadError
from src.infrastructure.sensors.level_from_distance import level_from_distance


@pytest.mark.parametrize(
    ("sensor_height_cm", "distance_cm", "tank_height_cm", "expected_level"),
    [
        (90, 90, 67, 0),
        (90, 70, 67, 20),
        (90, 35, 67, 55),
        (90, 31, 67, 59),
        (90, 29, 67, 61),
        (90, 27.5, 67, 62.5),
        (90, 23, 67, 67),
        (97, 57, 67, 40),
    ],
)
def test_should_convert_distance_to_level(
    sensor_height_cm: float,
    distance_cm: float,
    tank_height_cm: float,
    expected_level: float,
) -> None:
    # Given a reference installation and measured distance

    # When
    level = level_from_distance(
        sensor_height_cm=sensor_height_cm,
        distance_cm=distance_cm,
        tank_height_cm=tank_height_cm,
    )

    # Then
    assert level == pytest.approx(expected_level)


@pytest.mark.parametrize(
    ("sensor_height_cm", "tank_height_cm"),
    [
        (0, 67),
        (-1, 67),
        (66, 67),
        (float("nan"), 67),
        (float("inf"), 67),
        (90, 0),
        (90, -1),
        (90, float("nan")),
        (90, float("inf")),
    ],
)
def test_should_reject_invalid_mounting_configuration(
    sensor_height_cm: float,
    tank_height_cm: float,
) -> None:
    # When / Then
    with pytest.raises(ValueError):
        level_from_distance(
            sensor_height_cm=sensor_height_cm,
            distance_cm=60,
            tank_height_cm=tank_height_cm,
        )


@pytest.mark.parametrize(
    "distance_cm",
    [
        -1,
        0,
        float("nan"),
        float("inf"),
        float("-inf"),
        91,  # Below the bottom
        22,  # Above the physical rim
    ],
)
def test_should_reject_invalid_distance(distance_cm: float) -> None:
    # When / Then
    with pytest.raises(WaterLevelReadError):
        level_from_distance(
            sensor_height_cm=90,
            distance_cm=distance_cm,
            tank_height_cm=67,
        )
