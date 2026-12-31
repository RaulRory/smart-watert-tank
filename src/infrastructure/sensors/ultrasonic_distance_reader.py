from src.application.ports.water_level_reader_port import (
    WaterLevelReadError,
)


class UltrasonicDistanceReader:
    SPEED_OF_SOUND_CM_PER_US = 0.0343

    MIN_DISTANCE_CM = 20
    MAX_DISTANCE_CM = 800

    def __init__(self, read_pulse_us) -> None:
        self._read_pulse_us = read_pulse_us

    def read_distance_cm(self) -> float:
        pulse_us = self._read_pulse_us()

        if pulse_us == -2:
            raise WaterLevelReadError("Timeout waiting for ECHO to start")

        if pulse_us == -1:
            raise WaterLevelReadError("Timeout waiting for ECHO to end")

        if pulse_us <= 0:
            raise WaterLevelReadError("Invalid ultrasonic pulse")

        distance_cm = pulse_us * self.SPEED_OF_SOUND_CM_PER_US / 2

        if not (self.MIN_DISTANCE_CM <= distance_cm <= self.MAX_DISTANCE_CM):
            raise WaterLevelReadError("Distance outside sensor range")

        return distance_cm
