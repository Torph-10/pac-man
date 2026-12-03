
from maze_generator import MazeGenerator


class MazeLoader:
    def __init__(self, config: dict):
        self.config = config

    def generate_maze(self, level_index: int = 0):
        try:
            levels = self.config["levels"]

            if not 0 <= level_index < len(levels):
                raise ValueError("Invalid level index")

            level = levels[level_index]

            generator = MazeGenerator(
                size=(level["width"], level["height"]),
                perfect=False,
                seed=self.config["seed"]
            )

            maze = generator.maze

            if not maze or len(maze) != level["height"]:
                raise ValueError("Generated maze has an invalid height")

            if any(len(row) != level["width"] for row in maze):
                raise ValueError("Generated maze has an invalid width")

            return maze

        except (KeyError, TypeError, ValueError) as error:
            print(f"Error generating maze: {error}")
            return None
        except Exception as error:
            print(f"Unexpected maze generation error: {error}")
            return None

    def get_player_start(self, maze: list[list[int]]) -> tuple[int, int]:

        """Find a walkable starting position near the maze center."""

        y = len(maze) // 2
        x = len(maze[y]) // 2

        if maze[y][x] != 15:
            return x, y

        # Search for a nearby walkable cell.
        for row in range(len(maze)):
            for col in range(len(maze[row])):
                if maze[row][col] != 15:
                    return col, row

        raise ValueError("No walkable position found")


def has_wall(cell: int, direction: int) -> bool:
    return bool(cell & direction)


def can_move(maze: list[list[int]], x: int, y: int, direction: int) -> bool:
    """Check whether movement to a neighboring cell is allowed."""

    if not (0 <= y < len(maze) and 0 <= x < len(maze[y])):
        return False
    if has_wall(maze[y][x], direction):
        return False

    if direction == 1:       # North
        y -= 1
    elif direction == 2:     # East
        x += 1
    elif direction == 4:     # South
        y += 1
    elif direction == 8:     # West
        x -= 1
    else:
        return False

    if not (0 <= y < len(maze) and 0 <= x < len(maze[y])):
        return False

    if maze[y][x] == 15:
        return False

    return True