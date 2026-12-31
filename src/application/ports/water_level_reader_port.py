class WaterLevelReadError(RuntimeError):
    pass


class WaterLevelReaderPort:
    def read_level_cm(self) -> float:
        raise NotImplementedError
