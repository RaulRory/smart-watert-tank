import pytest
from src.domain.water_tank import WaterTank


def test_should_calculate_liters_per_centimeter() -> None:
    # Given
    tank = WaterTank(length=125, width=116, height=67)

    # When
    result = tank.liters_per_centimeter()

    # Then
    assert result == 14.5


def test_should_calculate_liters_per_centimeter_for_another_tank() -> None:
    # Given
    tank = WaterTank(length=100, width=100, height=100)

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
        WaterTank(length=length, width=width, height=height)
 