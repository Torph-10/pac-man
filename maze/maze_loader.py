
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
                seed=self.config["seed"] if level_index == 0 else 0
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

        for distance in range(1, max(len(maze), len(maze[0]))):
            for row in range(len(maze)):
                for col in range(len(maze[row])):
                    if abs(col - x) + abs(row - y) == distance:
                        if maze[row][col] != 15:
                            return col, row

        raise ValueError("No walkable position found")

    def get_corner_position(self, maze: list[list[int]],
                            corner: str) -> tuple[int, int]:
        """Find a walkable position near the requested corner."""

        height = len(maze)
        width = len(maze[0])

        corners = {
            "top_left": (0, 0),
            "top_right": (width - 1, 0),
            "bottom_left": (0, height - 1),
            "bottom_right": (width - 1, height - 1)
        }

        if corner not in corners:
            raise ValueError("Invalid corner name")

        x, y = corners[corner]

        if maze[y][x] != 15:
            return x, y

        for distance in range(1, max(width, height)):
            for row in range(height):
                for col in range(width):
                    if abs(col - x) + abs(row - y) == distance:
                        if maze[row][col] != 15:
                            return col, row

        raise ValueError("No walkable position found")

    def place_pacgums(self, maze: list[list[int]], player_start:
                      tuple[int, int]) -> list[tuple[int, int]]:
        height = len(maze)
        width = len(maze[0])

        corners = [
            (0, 0),
            (width - 1, 0),
            (0, height - 1),
            (width - 1, height - 1)
            ]

        positions = []

        for x, y in corners:
            if not (0 <= x < width and 0 <= y < height):
                continue

            if (x, y) == player_start:
                continue

            positions.append((x, y))

        return positions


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


if __name__ == "__main__":
    config = {
        "seed": 42,
        "levels": [
            {"width": 14, "height": 14}
        ]
    }

    loader = MazeLoader(config)
    maze = loader.generate_maze()

    if maze is not None:
        player_start = loader.get_player_start(maze)

        super_pacgums = loader.place_pacgums(
            maze, player_start
        )

        print("Player start:", player_start)
        print("Super-pacgum positions:", super_pacgums)

        for x, y in super_pacgums:
            print(
                f"Position ({x}, {y}) is inside the maze:",
                0 <= x < len(maze[0]) and 0 <= y < len(maze)
            )
