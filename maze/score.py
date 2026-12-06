class Score:
    """Manage the player's score."""

    def __init__(self) -> None:
        """Initialize the score."""
        self.score = 0

    def add_points(self, points: int) -> None:
        """Add points to the score."""
        if not isinstance(points, int) or isinstance(points, bool):
            raise TypeError("Points must be an integer.")

        if points < 0:
            raise ValueError("Points cannot be negative.")

        self.score += points

    def get_score(self) -> int:
        """Return the current score."""
        return self.score