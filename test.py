from maze.ghost import Ghost
from maze.maze_loader import MazeLoader


config = {
    "seed": 42,
    "levels": [
        {
            "width": 14,
            "height": 14
        }
    ]
}

loader = MazeLoader(config)
maze = loader.generate_maze()

if maze is not None:
    ghost = Ghost(0, 0)

    player_x, player_y = 6, 7



    # Check BFS distance before chasing
    distances = ghost._get_bfs_distances(
        maze, player_x, player_y
    )
    print("Initial BFS distance:", distances.get(ghost.get_position()))

    # Chase
    ghost.move_towards_player(maze, player_x, player_y)
    print("After chasing:", distances.get(ghost.get_position()))

    # Recalculate distances before fleeing
    distances = ghost._get_bfs_distances(
        maze, player_x, player_y
    )

    # Flee
    ghost.move_away_from_player(maze, player_x, player_y)
    print("After fleeing:", distances.get(ghost.get_position()))