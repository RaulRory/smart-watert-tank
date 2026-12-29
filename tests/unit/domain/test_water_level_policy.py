import pytest

from src.domain.water_level_policy import WaterLevelPolicy
from src.domain.water_level_status import WaterLevelStatus
from src.domain.water_tank import WaterTank


@pytest.fixture
def policy(tank: WaterTank) -> WaterLevelPolicy:
    # Given
    return WaterLevelPolicy(
        tank=tank,
        low_level=20,
        almost_full_level=55,
        critical_level=61,
    )


@pytest.mark.parametrize(
    "level, expected",
    [
        (0, WaterLevelStatus.LOW_LEVEL),
        (19.9, WaterLevelStatus.LOW_LEVEL),
        (20, WaterLevelStatus.LOW_LEVEL),
        (20.1, WaterLevelStatus.NORMAL),
        (26, WaterLevelStatus.NORMAL),
        (54.9, WaterLevelStatus.NORMAL),
        (55, WaterLevelStatus.ALMOST_FULL),
        (58.9, WaterLevelStatus.ALMOST_FULL),
        (59, WaterLevelStatus.FULL),
        (60.9, WaterLevelStatus.FULL),
        (61, WaterLevelStatus.CRITICAL),
        (62.4, WaterLevelStatus.CRITICAL),
        (62.5, WaterLevelStatus.OVERFLOW),
        (67, WaterLevelStatus.OVERFLOW),
    ],
)
def test_should_classify_water_level(
    policy: WaterLevelPolicy, level: float, expected: str
) -> None:
    # When
    result = policy.classify(level)

    # Then
    assert result == expected


@pytest.mark.parametrize(
    "low, almost_full, critical",
    [
        (-1, 55, 61),
        (0, 55, 61),
        (55, 55, 61),
        (56, 55, 61),
        (20, 59, 61),
        (20, 60, 61),
        (20, 55, 59),
        (20, 55, 58),
        (20, 55, 62.5),
        (20, 55, 63),
    ],
)
def test_should_reject_invalid_policy_configuration(
    tank: WaterTank, low: float, almost_full: float, critical: float
) -> None:
    # When / Then
    with pytest.raises(ValueError):
        WaterLevelPolicy(
            tank=tank,
            low_level=low,
            almost_full_level=almost_full,
            critical_level=critical,
        )


@pytest.mark.parametrize("level", [-1, 68])
def test_should_reject_invalid_water_level(
    policy: WaterLevelPolicy,
    level: float,
) -> None:
    with pytest.raises(ValueError):
        policy.classify(level)
