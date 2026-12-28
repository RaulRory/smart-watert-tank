class WaterTank:
    CUBIC_CENTIMETERS_PER_LITER = 1000

    def __init__(self, 
                 length: float, 
                 width: float, 
                 height: float, 
                 overflow_height: float, 
                 operational_height: float,
                 ) -> None:
        
        if length <= 0 or width <= 0 or height <= 0:
            raise ValueError("Dimensions must be greater than zero")

        if not 0 < overflow_height < height:
            raise ValueError(
                "Overflow height must be between zero and tank height"
            )

        if not 0 < operational_height < overflow_height:
            raise ValueError(
                "Operational height must be between zero and overflow height"
            )
    
        self._length = length
        self._width = width
        self._height = height
        self._overflow_height = overflow_height
        self._operational_height = operational_height

    @property
    def operational_height(self) -> float:
        return self._operational_height

    @property
    def overflow_height(self) -> float:
        return self._overflow_height

    def liters_per_centimeter(self) -> float:
        return self._length * self._width / self.CUBIC_CENTIMETERS_PER_LITER

    def volume_at(self, level: float) -> float:
        self.validate_level(level)

        return self.liters_per_centimeter() * level

    def physical_capacity(self) -> float:
        return self.volume_at(self._height)

    def overflow_capacity(self) -> float:
        return self.volume_at(self._overflow_height)

    def operational_capacity(self) -> float:
        return self.volume_at(self._operational_height)

    def remaining_volume(self, level: float) -> float:
        return self._remaining_volume_until(
            level,
            self.operational_capacity(),
        )

    def fill_percentage(self, level: float) -> float:
        return (
            self.volume_at(level)
            / self.operational_capacity()
        ) * 100

    def validate_level(self, level: float) -> None:
        if not 0 <= level <= self._height:
            raise ValueError("Invalid water level")


    def filling_time_minutes(
        self,
        level: float,
        net_flow_lph: float,
    ) -> float | None:
        remaining = self.remaining_volume(level)

        return self._estimate_time_minutes(
            remaining,
            net_flow_lph,
        )

    def time_until_overflow_minutes(
        self,
        level: float,
        net_flow_lph: float,
    ) -> float | None:
        remaining = self._remaining_volume_until(
            level,
            self.overflow_capacity(),
        )

        return self._estimate_time_minutes(
            remaining,
            net_flow_lph,
        )

    def _remaining_volume_until(
        self,
        level: float,
        target_volume: float,
    ) -> float:
        return max(
            0.0,
            target_volume - self.volume_at(level),
        )

    @staticmethod
    def _estimate_time_minutes(
        remaining_volume: float,
        net_flow_lph: float,
    ) -> float | None:
        if remaining_volume == 0:
            return 0.0

        if net_flow_lph <= 0:
            return None

        return (remaining_volume / net_flow_lph) * 60
