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

        self._active_alert: tuple[str, str] | None = None
        self._alert_delivered: bool = False

    def execute(
        self,
        report: WaterLevelReport,
        pump_running: bool | None = None,
    ) -> None:

        status = str(report.status)

        message = self._policy.message_for(
            report.status,
            pump_running,
        )

        alert = (status, message) if message is not None else None

        if alert != self._active_alert:
            self._active_alert = alert
            self._alert_delivered = False

        if message is None or self._alert_delivered:
            return

        icons = {
            "LOW": "🔵",
            "NORMAL": "🟢",
            "ALMOST_FULL": "🟡",
            "FULL": "🟠",
            "CRITICAL": "🔴",
            "OVERFLOW": "🚨",
        }

        icon = icons.get(status, "")

        notification = (
            f"{icon} {status}\n"
            f"{message}\n"
            f"Nível: {report.level_cm:.2f} cm\n"
            f"Volume: {report.volume_l:.2f} L"
        )

        self._notifier.send(notification)

        self._alert_delivered = True
