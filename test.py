from maze.ghost import Ghost
from maze_generator import MazeGenerator
import time

generator = MazeGenerator(size=(14, 14), perfect=False, seed=42)
maze = generator.maze

ghosts = [
    Ghost(0, 0),
    Ghost(13, 0),
    Ghost(0, 13),
    Ghost(13, 13)
]

for index, ghost in enumerate(ghosts, start=1):
    print(f"Ghost {index}: {ghost.get_position()}")
