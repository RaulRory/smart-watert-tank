class WaterTank:
    
    CUBIC_CENTIMETERS_PER_LITER = 1000
    
    def __init__(self, length: float, width: float, height: float) -> None:
        self.__length = length
        self.__width = width
        self.__heigth = height

    def liters_per_centimeter(self) -> float:
        return self.__length * self.__width / self.CUBIC_CENTIMETERS_PER_LITER
