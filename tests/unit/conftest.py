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
