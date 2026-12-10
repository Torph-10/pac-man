
import time


class PowerMode:
    """Manage the temporary power mode."""

    def __init__(self, duration: float = 10.0) -> None:
        """Initialize the power mode timer."""
        self.duration = duration
        self.end_time: float | None = None

    def activate(self) -> None:
        """Activate or refresh the power mode."""
        self.end_time = time.monotonic() + self.duration

    def is_active(self) -> bool:
        """Check whether power mode is currently active."""
        if self.end_time is None:
            return False

        if time.monotonic() >= self.end_time:
            self.end_time = None
            return False

        return True

    def remaining_time(self) -> float:
        """Return the remaining power mode time."""
        if not self.is_active():
            return 0.0

        return max(0.0, self.end_time - time.monotonic())
