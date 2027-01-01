from src.application.ports.water_level_reader_port import (
    WaterLevelReaderPort,
)
from src.infrastructure.sensors.level_from_distance import (
    level_from_distance,
)
from src.infrastructure.sensors.ultrasonic_distance_reader import (
    UltrasonicDistanceReader,
)


class UltrasonicWaterLevelReader(WaterLevelReaderPort):
    def __init__(
        self,
        distance_reader: UltrasonicDistanceReader,
        sensor_height_cm: float,
        tank_height_cm: float,
    ) -> None:
        self._distance_reader = distance_reader
        self._sensor_height_cm = sensor_height_cm
        self._tank_height_cm = tank_height_cm

    def read_level_cm(self) -> float:
        distance_cm = self._distance_reader.read_distance_cm()

        return level_from_distance(
            sensor_height_cm=self._sensor_height_cm,
            distance_cm=distance_cm,
            tank_height_cm=self._tank_height_cm,
        )
