class WaterLevelReport:
    def __init__(
        self,
        level_cm: float,
        volume_l: float,
        remaining_volume_l: float,
        fill_percentage: float,
        status: str,
        filling_time_minutes: float | None,
        time_until_overflow_minutes: float | None,
    ) -> None:
        self.level_cm = level_cm
        self.volume_l = volume_l
        self.remaining_volume_l = remaining_volume_l
        self.fill_percentage = fill_percentage
        self.status = status
        self.filling_time_minutes = filling_time_minutes
        self.time_until_overflow_minutes = time_until_overflow_minutes

