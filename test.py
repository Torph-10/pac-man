from maze.ghost import Ghost
from maze_generator import MazeGenerator
from maze.maze_loader import MazeLoader
from maze.player import Player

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


config = {
    "seed": 42,
    "levels": [
        {"width": 14, "height": 14}
    ]
}

loader = MazeLoader(config)
maze = loader.generate_maze(0)

if maze is not None:
    x, y = loader.get_player_start(maze)
    player = Player(x, y)

player.lose_life()
print("Lives after losing one:", player.lives)

player.x = 2
player.y = 3
player.reset_position()
print("Position after reset:", player.get_position())

player.lose_life()
player.lose_life()
print("Lives remaining:", player.lives)
print("Game over:", player.is_game_over())

print("\n--- GHOST COLLISION TEST ---")

player = Player(6, 7)
ghost = Ghost(6, 7)
ghost.is_eaten = True

if (
    player.get_position() == ghost.get_position()
    and not ghost.is_eaten
):
    player.lose_life()
    player.reset_position()

print("Lives after collision:", player.lives)
print("Player position:", player.get_position())
