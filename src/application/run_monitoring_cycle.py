from src.application.monitor_water_level import MonitorWaterLevel
from src.application.notify_water_level import NotifyWaterLevel
from src.application.ports.water_level_reader_port import (
    WaterLevelReaderPort,
)
from src.application.water_level_report import WaterLevelReport


class RunMonitoringCycle:
    def __init__(
        self,
        reader: WaterLevelReaderPort,
        monitor: MonitorWaterLevel,
        notification: NotifyWaterLevel,
    ) -> None:
        self._reader = reader
        self._monitor = monitor
        self._notification = notification

    def execute(
        self,
        net_flow_lph: float | None = None,
        pump_running: bool | None = None,
    ) -> WaterLevelReport:

        level = self._reader.read_level_cm()

        report = self._monitor.execute(
            level=level,
            net_flow_lph=net_flow_lph,
        )

        self._notification.execute(
            report=report,
            pump_running=pump_running,
        )

        return report
