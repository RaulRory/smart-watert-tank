import pytest

from src.application.notification_policy import NotificationPolicy
from src.domain.water_level_status import WaterLevelStatus


def test_should_not_notify_when_water_level_is_normal() -> None:
    # Given
    policy = NotificationPolicy()

    # When
    result = policy.message_for(
        status=WaterLevelStatus.NORMAL,
        pump_running=False,
    )

    # Then
    assert result is None


@pytest.mark.parametrize(
    "status, pump_running, should_notify",
    [
        (WaterLevelStatus.LOW_LEVEL, True, False),
        (WaterLevelStatus.LOW_LEVEL, False, True),
        (WaterLevelStatus.LOW_LEVEL, None, True),

        (WaterLevelStatus.NORMAL, True, False),
        (WaterLevelStatus.NORMAL, False, False),
        (WaterLevelStatus.NORMAL, None, False),

        (WaterLevelStatus.ALMOST_FULL, True, True),
        (WaterLevelStatus.ALMOST_FULL, False, False),
        (WaterLevelStatus.ALMOST_FULL, None, True),

        (WaterLevelStatus.FULL, True, True),
        (WaterLevelStatus.FULL, False, False),
        (WaterLevelStatus.FULL, None, True),

        (WaterLevelStatus.CRITICAL, True, True),
        (WaterLevelStatus.CRITICAL, False, True),
        (WaterLevelStatus.CRITICAL, None, True),

        (WaterLevelStatus.OVERFLOW, True, True),
        (WaterLevelStatus.OVERFLOW, False, True),
        (WaterLevelStatus.OVERFLOW, None, True),
    ],
)
def test_should_evaluate_notification_policy(
    status: str,
    pump_running: bool | None,
    should_notify: bool,
) -> None:
    # Given
    policy = NotificationPolicy()

    # When
    message = policy.message_for(status, pump_running)

    # Then
    assert (message is not None) == should_notify

def test_should_reject_unknown_status() -> None:
    policy = NotificationPolicy()

    with pytest.raises(ValueError):
        policy.message_for("INVALID_STATUS")