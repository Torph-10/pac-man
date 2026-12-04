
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

        # Test reachability from player
        directions = [
            (0, -1, 1, 4),   # North
            (1, 0, 2, 8),    # East
            (0, 1, 4, 1),    # South
            (-1, 0, 8, 2)    # West
        ]

        queue = deque([player_start])
        visited = {player_start}

        while queue:
            x, y = queue.popleft()

            for dx, dy, wall, opposite_wall in directions:
                nx = x + dx
                ny = y + dy

                if not (0 <= nx < len(maze[0])
                        and 0 <= ny < len(maze)):
                    continue

                if maze[y][x] & wall:
                    continue

                if maze[ny][nx] & opposite_wall:
                    continue

                if maze[ny][nx] == 15:
                    continue

                if (nx, ny) not in visited:
                    visited.add((nx, ny))
                    queue.append((nx, ny))

        print("\nCorner reachability:")

        for corner in super_pacgums:
            result = (
                "reachable" if corner in visited
                else "NOT reachable"
            )
            print(f"{corner}: {result}")