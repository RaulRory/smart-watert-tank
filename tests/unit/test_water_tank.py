import pytest
from src.domain.water_tank import WaterTank

@pytest.fixture
def tank() -> WaterTank:
    # Given
    return WaterTank(
        length=125,
        width=116,
        height=67,
        overflow_height=62.5,
        operational_height=59,
    )

def test_should_calculate_liters_per_centimeter(tank: WaterTank) -> None:
    # When
    result = tank.liters_per_centimeter()

    # Then
    assert result == 14.5


def test_should_calculate_liters_per_centimeter_for_another_tank() -> None:
    # Given
    tank = WaterTank(
        length=100, width=100, height=100, overflow_height=90, operational_height=80
    )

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
    with pytest.raises(
        ValueError, match="Dimensions must be finite and greater than zero"
    ):
        WaterTank(
            length=length,
            width=width,
            height=height,
            overflow_height=62.5,
            operational_height=59,
        )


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
    tank = WaterTank(
        length, width, height, overflow_height=height / 2, operational_height=height / 4
    )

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
def test_should_calculate_volume_at_level(
    tank: WaterTank, level: float, expected: float
) -> None:
    # When
    result = tank.volume_at(level)

    # Then
    assert result == pytest.approx(expected)

@pytest.mark.parametrize("level", [-1, 68])
def test_should_reject_invalid_water_level(tank: WaterTank, level: float) -> None:
    # When / Then
    with pytest.raises(ValueError):
        tank.volume_at(level)

def test_should_calculate_overflow_capacity(tank: WaterTank) -> None:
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
    with pytest.raises(ValueError, match="Invalid overflow height"):
        WaterTank(
            length=length,
            width=width,
            height=height,
            overflow_height=overflow_height,
            operational_height=59,
        )
        
@pytest.mark.parametrize(
    "length, width, height, overflow_height, operational_height, expected",
    [
        (125, 116, 67, 62.5, 59, 855.5),
        (100, 100, 100, 90, 80, 800.0),
        (50, 50, 50, 45, 40, 100.0),
        (80, 60, 40, 35, 30, 144.0),
        (125, 116, 67, 62.5, 62.4, 904.8),
    ],
)
def test_should_calculate_operational_capacity(
    length: float,
    width: float,
    height: float,
    overflow_height: float,
    operational_height: float,
    expected: float,
) -> None:
    # Given
    tank = WaterTank(
        length=length,
        width=width,
        height=height,
        overflow_height=overflow_height,
        operational_height=operational_height,
    )

    # When
    result = tank.operational_capacity()

    # Then
    assert result == pytest.approx(expected)
    
@pytest.mark.parametrize(
    "level",
    [59, 61, 62.5, 67],
)
def test_should_return_zero_when_operational_limit_is_reached(
    tank: WaterTank, level: float
) -> None:
    # When
    result = tank.remaining_volume(level)

    # Then
    assert result == 0.0
    
@pytest.mark.parametrize("level", [-1, 68])
def test_should_reject_invalid_level_when_calculating_remaining_volume(
    tank: WaterTank, level: float
) -> None:
    # When / Then
    with pytest.raises(ValueError):
        tank.remaining_volume(level)

@pytest.mark.parametrize(
    "level, expected",
    [
        (0, 855.5),
        (26, 478.5),
        (47, 174.0),
        (55, 58.0),
        (58, 14.5),
        (59, 0.0),
        (61, 0.0),
        (62.5, 0.0),
        (67, 0.0),
    ],
)
def test_should_calculate_remaining_volume(
    tank: WaterTank,
    level: float,
    expected: float,
) -> None:
    # When
    result = tank.remaining_volume(level)

    # Then
    assert result == pytest.approx(expected)



@pytest.mark.parametrize(
    "level, expected",
    [
        (0, 0.0),
        (14.75, 25.0),
        (29.5, 50.0),
        (44.25, 75.0),
        (59, 100.0),
        (61, 103.38983050847457),
        (67, 113.55932203389831),
    ],
)
def test_should_calculate_fill_percentage(
    tank: WaterTank,
    level: float,
    expected: float,
) -> None:
    # When
    result = tank.fill_percentage(level)

    # Then
    assert result == pytest.approx(expected)

@pytest.mark.parametrize("level", [-1, 68])
def test_should_reject_invalid_level_when_calculating_percentage(
    tank: WaterTank,
    level: float,
) -> None:
    # When / Then
    with pytest.raises(ValueError):
        tank.fill_percentage(level)

@pytest.mark.parametrize(
    "flow_rate",
    [0, -100, -460],
)
def test_should_return_none_when_filling_is_not_possible(
    tank: WaterTank,
    flow_rate: float,
) -> None:
    # When
    result = tank.filling_time_minutes(26, flow_rate)

    # Then
    assert result is None
    
@pytest.mark.parametrize(
    "level, flow_rate",
    [
        (59, 460),
        (59, 0),
        (59, -100),
        (61, 460),
        (61, 0),
        (67, 0),
    ],
)
def test_should_return_zero_when_target_is_reached(
    tank: WaterTank,
    level: float,
    flow_rate: float,
) -> None:
    # When
    result = tank.filling_time_minutes(level, flow_rate)

    # Then
    assert result == 0.0

@pytest.mark.parametrize(
    "level, flow_rate, expected",
    [
        (26, 478.5, 60.0),
        (26, 957, 30.0),
        (26, 239.25, 120.0),
        (47, 174, 60.0),
        (55, 58, 60.0),
        (59, 460, 0.0),
    ],
)
def test_should_calculate_filling_time(
    tank: WaterTank,
    level: float,
    flow_rate: float,
    expected: float,
) -> None:
    # When
    result = tank.filling_time_minutes(level, flow_rate)

    # Then
    assert result == pytest.approx(expected)

@pytest.mark.parametrize(
    "level, flow_rate",
    [
        (-1, 460),
        (68, 460),
        (-1, 0),
        (68, 0),
    ],
)
def test_should_reject_invalid_level_when_estimating_time(
    tank: WaterTank, level: float, flow_rate: float
) -> None:
    # When / Then
    with pytest.raises(ValueError):
        tank.filling_time_minutes(level, flow_rate)
        
@pytest.mark.parametrize(
    "level, net_flow_lph, expected",
    [
        (59, 50.75, 60.0),
        (59, 101.5, 30.0),
        (59, 25.375, 120.0),
        (61, 21.75, 60.0),
        (62, 7.25, 60.0),
        (62.5, 460, 0.0),
        (67, 460, 0.0),
    ],
)
def test_should_calculate_time_until_overflow(level: float, net_flow_lph: float, expected: float) -> None:
    # Given
    tank = WaterTank(125, 116, 67, 62.5, 59)

    # When
    result = tank.time_until_overflow_minutes(
        level,
        net_flow_lph,
    )

    # Then
    assert result == pytest.approx(expected)


@pytest.mark.parametrize("net_flow_lph", [0, -100, -460])
def test_should_return_none_when_overflow_is_not_predicted(
    net_flow_lph: float,
) -> None:
    # Given
    tank = WaterTank(125, 116, 67, 62.5, 59)

    # When
    result = tank.time_until_overflow_minutes(
        59,
        net_flow_lph,
    )

    # Then
    assert result is None
    
@pytest.mark.parametrize(
    "level, net_flow_lph",
    [
        (62.5, 460),
        (62.5, 0),
        (62.5, -100),
        (67, 0),
    ],
)
def test_should_return_zero_when_overflow_level_is_reached(level: float, net_flow_lph: float) -> None:
    # Given
    tank = WaterTank(125, 116, 67, 62.5, 59)

    # When
    result = tank.time_until_overflow_minutes(
        level,
        net_flow_lph,
    )

    # Then
    assert result == 0.0

@pytest.mark.parametrize(
    "level, net_flow_lph",
    [
        (-1, 460),
        (68, 460),
        (-1, 0),
        (68, 0),
    ],
)
def test_should_reject_invalid_level_when_estimating_overflow(level: float, net_flow_lph: float) -> None:
    tank = WaterTank(125, 116, 67, 62.5, 59)

    with pytest.raises(ValueError):
        tank.time_until_overflow_minutes(
            level,
            net_flow_lph,
        )

@pytest.mark.parametrize(
    "invalid_value",
    [
        float("nan"),
        float("inf"),
        float("-inf"),
    ],
)
@pytest.mark.parametrize(
    "dimension",
    ["length", "width", "height"],
)
def test_should_reject_non_finite_dimensions(invalid_value: float, dimension: str) -> None:
    # Given
    dimensions = {
        "length": 125.0,
        "width": 116.0,
        "height": 67.0,
    }

    dimensions[dimension] = invalid_value

    # When / Then
    with pytest.raises(ValueError):
        WaterTank(
            **dimensions,
            overflow_height=62.5,
            operational_height=59,
        )


@pytest.mark.parametrize("net_flow_lph", [float("nan"), float("inf"), float("-inf")])
@pytest.mark.parametrize("level", [26, 59])
def test_should_reject_non_finite_flow_when_estimating_filling_time(
    tank: WaterTank, level: float, net_flow_lph: float
) -> None:
    with pytest.raises(ValueError, match="Net flow rate must be finite"):
        tank.filling_time_minutes(level, net_flow_lph)


@pytest.mark.parametrize("net_flow_lph", [float("nan"), float("inf"), float("-inf")])
@pytest.mark.parametrize("level", [26, 62.5])
def test_should_reject_non_finite_flow_when_estimating_overflow(
    tank: WaterTank, level: float, net_flow_lph: float
) -> None:
    with pytest.raises(ValueError, match="Net flow rate must be finite"):
        tank.time_until_overflow_minutes(level, net_flow_lph)
