from src.domain.water_level_status import WaterLevelStatus
from src.domain.water_tank import WaterTank


class WaterLevelPolicy:
    def __init__(
        self,
        tank: WaterTank,
        low_level: float,
        almost_full_level: float,
        critical_level: float,
    ) -> None:
        if not (
            0
            < low_level
            < almost_full_level
            < tank.operational_height
            < critical_level
            < tank.overflow_height
        ):
            raise ValueError("Invalid water level thresholds")

        self._tank = tank
        self._low_level = low_level
        self._almost_full_level = almost_full_level
        self._critical_level = critical_level

    def classify(self, level: float) -> str:
        self._tank.validate_level(level)

        if level >= self._tank.overflow_height:
            return WaterLevelStatus.OVERFLOW

        if level >= self._critical_level:
            return WaterLevelStatus.CRITICAL

        if level >= self._tank.operational_height:
            return WaterLevelStatus.FULL

        if level >= self._almost_full_level:
            return WaterLevelStatus.ALMOST_FULL

        if level <= self._low_level:
            return WaterLevelStatus.LOW_LEVEL

        return WaterLevelStatus.NORMAL
