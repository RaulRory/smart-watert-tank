import pytest
from src.domain.water_tank import WaterTank


def test_should_calculate_liters_per_centimeter() -> None:
    # Given
    tank = WaterTank(length=125, width=116, height=67, overflow_height=62.5)

    # When
    result = tank.liters_per_centimeter()

    # Then
    assert result == 14.5


def test_should_calculate_liters_per_centimeter_for_another_tank() -> None:
    # Given
    tank = WaterTank(length=100, width=100, height=100, overflow_height=90)

    # When
    result = tank.liters_per_centimeter()

    # Then
    assert result == 10
    

@pytest.mark.parametrize(
    "length, width, height",
    [
        (-125, 116, 67),
        (0, 116, 67),
        (125, -116, 67),
        (125, 0, 67),
        (125, 116, -67),
        (125, 116, 0),
    ],
)

def test_should_reject_invalid_dimensions(length: float, width: float, height: float) -> None:
    with pytest.raises(ValueError):
        WaterTank(length=length, width=width, height=height, overflow_height=0)


@pytest.mark.parametrize(
    "length, width, height, expected",
    [
        (125, 116, 67, 971.5),
        (100, 100, 100, 1000.0),
        (50, 50, 50, 125.0),
        (80, 60, 40, 192.0),
        (10, 10, 10, 1.0),
    ],
)
def test_should_calculate_physical_capacity(length: float, width: float, height: float, expected: float) -> None:
    # Given
    tank = WaterTank(length, width, height, overflow_height=height / 2)

    # When
    result = tank.physical_capacity()

    # Then
    assert result == pytest.approx(expected)

@pytest.mark.parametrize(
    "level, expected",
    [
        (0, 0.0),
        (1, 14.5),
        (20, 290.0),
        (26, 377.0),
        (47, 681.5),
        (59, 855.5),
        (61, 884.5),
        (62.5, 906.25),
        (67, 971.5),
    ],
)
def test_should_calculate_current_volume(level: float, expected: float) -> None:
    # Given
    tank = WaterTank(125, 116, 67, overflow_height=62.5)

    # When
    result = tank.current_volume(level)

    # Then
    assert result == pytest.approx(expected)

@pytest.mark.parametrize("level", [-1, 68])
def test_should_reject_invalid_water_level(level: float) -> None:
    # Given
    tank = WaterTank(125, 116, 67, overflow_height=62.5)

    # When / Then
    with pytest.raises(ValueError):
        tank.current_volume(level)

def test_should_calculate_overflow_capacity() -> None:
    # Given
    tank = WaterTank(length=125, width=116, height=67, overflow_height=62.5)

    # When
    result = tank.overflow_capacity()

    # Then
    assert result == 906.25

@pytest.mark.parametrize(
    "overflow_height",
    [
        -1,
        0,
        67,
        68,
    ],
)
def test_should_reject_invalid_overflow_height(overflow_height: float) -> None:
    # Given
    length = 125
    width = 116
    height = 67

    # When / Then
    with pytest.raises(ValueError):
        WaterTank(length=length, width=width, height=height, overflow_height=overflow_height)