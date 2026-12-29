import pytest

from src.application.monitor_water_level import MonitorWaterLevel
from src.domain.water_level_policy import WaterLevelPolicy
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


@pytest.fixture
def monitor(tank: WaterTank) -> MonitorWaterLevel:
    policy = WaterLevelPolicy(
        tank=tank,
        low_level=20,
        almost_full_level=55,
        critical_level=61,
    )

    return MonitorWaterLevel(tank, policy)
