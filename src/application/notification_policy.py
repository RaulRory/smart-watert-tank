
from src.domain.water_level_status import WaterLevelStatus


class NotificationPolicy:
    def message_for(
        self,
        status: str,
        pump_running: bool | None = None,
    ) -> str | None:
        if status == WaterLevelStatus.OVERFLOW:
            return (
                "EMERGÊNCIA: nível do ladrão atingido! "
                "Interrompa o abastecimento e verifique a caixa."
            )

        if status == WaterLevelStatus.CRITICAL:
            return (
                "URGENTE: nível crítico! "
                "Desligue a bomba imediatamente se estiver ligada."
            )

        if status == WaterLevelStatus.FULL:
            if pump_running is False:
                return None

            return (
                "Caixa cheia. "
                "Desligue a bomba se estiver ligada."
            )

        if status == WaterLevelStatus.ALMOST_FULL:
            if pump_running is False:
                return None

            return (
                "Caixa quase cheia. "
                "Prepare-se para interromper o abastecimento."
            )

        if status == WaterLevelStatus.LOW_LEVEL:
            if pump_running is True:
                return None

            return (
                "Nível baixo. "
                "Verifique a necessidade de ligar a bomba."
            )

        if status == WaterLevelStatus.NORMAL:
            return None

        raise ValueError("Invalid water level status")
