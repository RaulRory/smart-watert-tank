from src.application.water_level_report import WaterLevelReport
from src.domain.water_level_policy import WaterLevelPolicy
from src.domain.water_tank import WaterTank


class MonitorWaterLevel:
    def __init__(
        self,
        tank: WaterTank,
        policy: WaterLevelPolicy,
    ) -> None:
        self._tank = tank
        self._policy = policy


    def execute(
        self,
        level: float,
        net_flow_lph: float | None = None,
    ) -> WaterLevelReport:
        volume = self._tank.volume_at(level)
        status = self._policy.classify(level)

        filling_time = None
        overflow_time = None

        if net_flow_lph is not None:
            filling_time = self._tank.filling_time_minutes(
                level, net_flow_lph
            )

            overflow_time = self._tank.time_until_overflow_minutes(
                level, net_flow_lph
            )

        return WaterLevelReport(
            level_cm=level,
            volume_l=volume,
            remaining_volume_l=self._tank.remaining_volume(level),
            fill_percentage=self._tank.fill_percentage(level),
            status=status,
            filling_time_minutes=filling_time,
            time_until_overflow_minutes=overflow_time,
        )
