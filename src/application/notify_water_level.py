
from src.application.notification_policy import NotificationPolicy
from src.application.ports.notification_port import NotificationPort
from src.application.water_level_report import WaterLevelReport


class NotifyWaterLevel:
    def __init__(
        self,
        policy: NotificationPolicy,
        notifier: NotificationPort,
    ) -> None:
        self._policy = policy
        self._notifier = notifier

    def execute(
        self,
        report: WaterLevelReport,
        pump_running: bool | None = None,
    ) -> None:
        message = self._policy.message_for(
            status=report.status,
            pump_running=pump_running,
        )

        if message is None:
            return

        notification = (
            f"{report.status}\n"
            f"{message}\n"
            f"Nível: {report.level_cm:.2f} cm\n"
            f"Volume: {report.volume_l:.2f} L"
        )

        self._notifier.send(notification)
