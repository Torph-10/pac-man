from maze.maze_loader import can_move
import random
import time


class Ghost:
    """Represent a ghost in the maze."""

    def __init__(self, x: int, y: int) -> None:
        """Initialize the ghost position and remember its starting point."""
        self.x = x
        self.y = y
        self.start_x = x
        self.start_y = y
        self.is_eaten = False
        self.respawn_time: float | None = None

    def get_position(self) -> tuple[int, int]:
        """Return the current ghost position."""
        return self.x, self.y

    def reset_position(self) -> None:
        """Return the ghost to its original starting position."""
        self.x = self.start_x
        self.y = self.start_y

    def eat(self, respawn_delay: float = 5.0) -> None:
        """Mark the ghost as eaten and set its respawn time."""
        self.is_eaten = True
        self.respawn_time = time.monotonic() + respawn_delay

    def move(self, maze: list[list[int]], direction: int) -> bool:
        """Move the ghost if the requested direction is available."""
        if self.is_eaten:
            return False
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

        return True

    def move_random(self, maze: list[list[int]]) -> bool:
        """Move the ghost in a randomly chosen available direction."""
        directions = [1, 2, 4, 8]
        if self.is_eaten:
            return False

        available = [
           direction for direction in directions
           if can_move(maze, self.x, self.y, direction)
        ]

        if not available:
            return False
        direction = random.choice(available)
        return self.move(maze, direction)

    def distance_to_player(self, player_x: int, player_y: int) -> int:
        """Calculate the distance between the ghost and the player."""
        return (
            abs(self.x - player_x)
            + abs(self.y - player_y)
            )

    def move_towards_player(self, maze: list[list[int]],
                            player_x: int, player_y: int) -> bool:
        """Move one step closer to the player when possible."""
        directions = [1, 2, 4, 8]
        best_direction = None
        shortest_distance = self.distance_to_player(
            player_x, player_y
        )

        for direction in directions:
            if not can_move(maze, self.x, self.y, direction):
                continue

            old_x, old_y = self.x, self.y

            if direction == 1:
                self.y -= 1
            elif direction == 2:
                self.x += 1
            elif direction == 4:
                self.y += 1
            elif direction == 8:
                self.x -= 1

            distance = self.distance_to_player(player_x, player_y)
            self.x, self.y = old_x, old_y

            if distance < shortest_distance:
                shortest_distance = distance
                best_direction = direction

        if best_direction is None:
            return False

        return self.move(maze, best_direction)

    def move_away_from_player(self, maze: list[list[int]],
                              player_x: int, player_y: int) -> bool:
        """Move away from the player when the ghost is edible."""
        directions = [1, 2, 4, 8]
        best_direction = None
        greatest_distance = -1

        for direction in directions:
            if not can_move(maze, self.x, self.y, direction):
                continue

            old_x, old_y = self.x, self.y

            if direction == 1:
                self.y -= 1
            elif direction == 2:
                self.x += 1
            elif direction == 4:
                self.y += 1
            elif direction == 8:
                self.x -= 1

            distance = self.distance_to_player(player_x, player_y)

            self.x, self.y = old_x, old_y

            if distance > greatest_distance:
                greatest_distance = distance
                best_direction = direction

        if best_direction is None:
            return False

        return self.move(maze, best_direction)

    def update_respawn(self) -> bool:
        """Respawn the ghost when its waiting time has passed."""
        if not self.is_eaten or self.respawn_time is None:
            return False

        if time.monotonic() >= self.respawn_time:
            self.reset_position()
            self.is_eaten = False
            self.respawn_time = None
            return True
        return False
