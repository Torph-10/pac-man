
from .maze_loader import can_move


class Player:
    """Represent the Pac-Man player."""

    def __init__(self, x: int, y: int) -> None:
        """Initialize the player's position and lives."""
        self.x = x
        self.y = y
        self.start_x = x
        self.start_y = y
        self.lives = 3

    def get_position(self) -> tuple[int, int]:
        """Return the player's current position."""
        return self.x, self.y

    def move(self, maze: list[list[int]], direction: int) -> bool:
        """Move the player if the requested direction is available."""
        if not can_move(maze, self.x, self.y, direction):
            return False

        if direction == 1:       # North
            self.y -= 1
        elif direction == 2:     # East
            self.x += 1
        elif direction == 4:     # South
            self.y += 1
        elif direction == 8:     # West
            self.x -= 1
        else:
            return False

        return True

    def lose_life(self) -> None:
        """Remove one life if the player has lives remaining."""
        if self.lives > 0:
            self.lives -= 1

    def reset_position(self) -> None:
        """Return the player to their starting position."""
        self.x = self.start_x
        self.y = self.start_y

    def is_game_over(self) -> bool:
        """Check whether the player has lost all lives."""
        return self.lives <= 0
