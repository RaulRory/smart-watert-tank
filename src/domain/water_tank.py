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

    def liters_per_centimeter(self) -> float:
        return self._length * self._width / self.CUBIC_CENTIMETERS_PER_LITER

    def physical_capacity(self) -> float:
        return self.liters_per_centimeter() * self._height

    def current_volume(self, level: float) -> float:
        if not 0 <= level <= self._height:
            raise ValueError(
                "Water level must be between zero and tank height"
            )

        return self.liters_per_centimeter() * level

    def overflow_capacity(self) -> float:
        return self.current_volume(self._overflow_height)

    def operational_capacity(self) -> float:
        return self.current_volume(self._operational_height)