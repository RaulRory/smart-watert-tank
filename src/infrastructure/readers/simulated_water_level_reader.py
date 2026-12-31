from collections.abc import Iterable

from src.application.ports.water_level_reader_port import (
    WaterLevelReaderPort,
    WaterLevelReadError,
)


class SimulatedWaterLevelReader(WaterLevelReaderPort):
    def __init__(self, levels: Iterable[float]) -> None:
        self._levels = iter(levels)

    def read_level_cm(self) -> float:

        try:
            return next(self._levels)

        except StopIteration:
            raise WaterLevelReadError("No simulated readings remaining") from None
