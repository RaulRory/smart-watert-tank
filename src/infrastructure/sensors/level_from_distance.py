import math

from src.application.ports.water_level_reader_port import WaterLevelReadError


def level_from_distance(
    sensor_height_cm: float,
    distance_cm: float,
    tank_height_cm: float,
) -> float:
    if not (
        math.isfinite(sensor_height_cm)
        and math.isfinite(tank_height_cm)
        and 0 < tank_height_cm <= sensor_height_cm
    ):
        raise ValueError("Invalid sensor mounting configuration")

    if not math.isfinite(distance_cm) or distance_cm <= 0:
        raise WaterLevelReadError("Invalid measured distance")

    level_cm = sensor_height_cm - distance_cm

    if not 0 <= level_cm <= tank_height_cm:
        raise WaterLevelReadError("Water level outside tank dimensions")

    return level_cm
