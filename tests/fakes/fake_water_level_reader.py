from src.application.ports.water_level_reader_port import (
    WaterLevelReaderPort,
)


class FakeWaterLevelReader(WaterLevelReaderPort):
    def __init__(self, level_cm: float) -> None:
        self._level_cm = level_cm

    def read_level_cm(self) -> float:
        return self._level_cm

    def set_level_cm(self, level_cm: float) -> None:
        self._level_cm = level_cm
