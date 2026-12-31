from src.application.ports.water_level_reader_port import (
    WaterLevelReadError,
)


class UltrasonicDistanceReader:
    SPEED_OF_SOUND_CM_PER_US = 0.0343

    def __init__(self, read_pulse_us) -> None:
        self._read_pulse_us = read_pulse_us

    def read_distance_cm(self) -> float:
        pulse_us = self._read_pulse_us()

        if pulse_us <= 0:
            raise WaterLevelReadError("Invalid ultrasonic pulse")

        return pulse_us * self.SPEED_OF_SOUND_CM_PER_US / 2
