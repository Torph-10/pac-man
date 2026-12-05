from maze_generator import MazeGenerator


class MazeLoader:
    def __init__(self, config: dict):
        """Initialize the maze loader with game configuration."""
        self.config = config

    def generate_maze(self, level_index: int = 0):
        """Generate a maze for the requested level."""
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

    def get_corner_position(
        self,
        maze: list[list[int]],
        corner: str
    ) -> tuple[int, int]:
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

    def get_super_pacgum_positions(
        self,
        maze: list[list[int]],
        player_start: tuple[int, int]
    ) -> list[tuple[int, int]]:
        """Find positions for the four super-pacgums."""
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

    def get_pacgum_positions(
        self,
        maze: list[list[int]],
        player_start: tuple[int, int],
        super_pacgums: list[tuple[int, int]]
    ) -> list[tuple[int, int]]:
        """Find positions for regular pacgums."""
        positions = []

        for y in range(len(maze)):
            for x in range(len(maze[y])):
                position = (x, y)

                # Skip isolated cells
                if maze[y][x] == 15:
                    continue

                # Skip the player's starting position
                if position == player_start:
                    continue

                # Skip super-pacgum positions
                if position in super_pacgums:
                    continue

                positions.append(position)

        return positions

    def get_ghost_positions(self, maze:
                            list[list[int]]) -> list[tuple[int, int]]:
        """Get the starting positions of the four ghosts."""
        corners = [
            "top_left",
            "top_right",
            "bottom_left",
            "bottom_right"
        ]

        return [
            self.get_corner_position(maze, corner)
            for corner in corners
        ]


def has_wall(cell: int, direction: int) -> bool:
    """Check whether a cell has a wall in the given direction."""
    return bool(cell & direction)


def can_move(
    maze: list[list[int]],
    x: int,
    y: int,
    direction: int
) -> bool:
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
    from collections import deque

    config = {
        "seed": 42,
        "levels": [
            {"width": 14, "height": 14}
        ]
    }

    loader = MazeLoader(config)
    maze = loader.generate_maze()

    if maze is not None:
        # Test player starting position
        player_start = loader.get_player_start(maze)
        print("Player start:", player_start)

        # Test super-pacgum positions
        super_pacgums = loader.get_super_pacgum_positions(
            maze, player_start
        )
        print("Super-pacgum positions:", super_pacgums)

        # Test regular pacgum positions
        pacgums = loader.get_pacgum_positions(
            maze, player_start, super_pacgums
        )
        print("Regular pacgum count:", len(pacgums))
        print("Regular pacgum positions:", pacgums)

        # Test pacgum exclusions
        print(
            "Player start excluded:",
            player_start not in pacgums
        )
        print(
            "Super-pacgums excluded:",
            all(pos not in pacgums for pos in super_pacgums)
        )
        print(
            "Isolated cells excluded:",
            all(maze[y][x] != 15 for x, y in pacgums)
        )

        # Test that super-pacgums are inside the maze
        for x, y in super_pacgums:
            print(
                f"Position ({x}, {y}) is inside the maze:",
                0 <= x < len(maze[0]) and 0 <= y < len(maze)
            )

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

                if not (
                    0 <= nx < len(maze[0])
                    and 0 <= ny < len(maze)
                ):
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
    ghost_positions = loader.get_ghost_positions(maze)
    print("Ghost positions:", ghost_positions)

    assert len(ghost_positions) == 4
    assert len(set(ghost_positions)) == 4
    assert all(
        maze[y][x] != 15
        for x, y in ghost_positions
    )

    print("Ghost position tests passed!")
