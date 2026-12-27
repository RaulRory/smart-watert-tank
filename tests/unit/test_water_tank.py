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