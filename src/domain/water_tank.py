class WaterTank:
    CUBIC_CENTIMETERS_PER_LITER = 1000

    def __init__(self, length: float, width: float, height: float) -> None:
        if length <= 0:
            raise ValueError("Length must be greater than zero")
        if width <= 0:
            raise ValueError("Width must be greater than zero")
        if height <= 0:
            raise ValueError("Height must be greater than zero")

        self._length = length
        self._width = width
        self._height = height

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