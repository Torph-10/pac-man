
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
