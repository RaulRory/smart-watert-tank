from collections.abc import Iterable
from time import sleep

from src.application.run_monitoring_cycle import RunMonitoringCycle

from src.application.ports.water_level_reader_port import (
    WaterLevelReadError,
)

from src.application.ports.notification_port import (
    NotificationDeliveryError,
)


def run_monitoring(
    cycle: RunMonitoringCycle,
    conditions: Iterable[tuple[bool | None, float | None]],
    interval_seconds: float = 1.2,
) -> None:

    for index, (pump_running, net_flow_lph) in enumerate(conditions):

        if index > 0:
            sleep(interval_seconds)

        try:
            report = cycle.execute(
                pump_running=pump_running,
                net_flow_lph=net_flow_lph,
            )

            print(
                f"Nível: {report.level_cm:.2f} cm | "
                f"Volume: {report.volume_l:.2f} L | "
                f"Status: {report.status}"
            )

        except WaterLevelReadError:
            print("Falha na leitura do nível.")

        except NotificationDeliveryError:
            print("Falha na entrega da notificação.")