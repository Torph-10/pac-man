
from maze.maze_loader import MazeLoader
from maze.player import Player
from maze.ghost import Ghost
from maze.score import Score
from maze.collectibles import CollectibleManager
from maze.power_mode import PowerMode


class GameManager:
    """Manage the maze, player, ghosts, score and collectibles."""

    def __init__(self, config: dict) -> None:
        self.maze_loader = MazeLoader(config)
        self.maze = self.maze_loader.generate_maze()

        if self.maze is None:
            raise ValueError("Could not generate the maze.")

        player_start = self.maze_loader.get_player_start(
            self.maze
        )
        player_x, player_y = player_start
        self.player = Player(player_x, player_y)

        ghost_positions = self.maze_loader.get_ghost_positions(
            self.maze
        )
        self.ghosts = [
            Ghost(x, y) for x, y in ghost_positions
        ]

        super_pacgums = (
            self.maze_loader.get_super_pacgum_positions(
                self.maze, player_start
            )
        )

        regular_pacgums = (
            self.maze_loader.get_pacgum_positions(
                self.maze,
                player_start,
                super_pacgums
            )
        )

        self.collectibles = CollectibleManager(
            regular_pacgums,
            super_pacgums
        )

        self.score = Score()
        self.power_mode = PowerMode()

    def move_player(self, direction: int) -> bool:
        if self.player.is_game_over():
            return False

        moved = self.player.move(self.maze, direction)

        if not moved:
            return False

        x, y = self.player.get_position()
        collected = self.collectibles.collect_at(x, y)

        if collected == "regular":
            self.score.add_points(10)

        elif collected == "super":
            self.score.add_points(50)
            self.power_mode.activate()

        self.check_collisions()

        return True

    def update_ghosts(self) -> None:
        player_x, player_y = self.player.get_position()

        for ghost in self.ghosts:
            ghost.update_respawn()

            if ghost.is_eaten:
                continue

            if self.power_mode.is_active():
                ghost.move_away_from_player(
                    self.maze,
                    player_x,
                    player_y
                )
            else:
                ghost.move_towards_player(
                    self.maze,
                    player_x,
                    player_y
                )

    def check_collisions(self) -> None:
        player_position = self.player.get_position()

        for ghost in self.ghosts:
            if player_position != ghost.get_position():
                continue

            if ghost.is_eaten:
                continue

            if self.power_mode.is_active():
                self.score.add_points(200)
                ghost.eat()

            else:
                self.player.lose_life()
                self.player.reset_position()
                break

    def update(self) -> None:
        if self.player.is_game_over():
            return

        self.update_ghosts()
        self.check_collisions()

    def is_level_complete(self) -> bool:
        return self.collectibles.all_collected()

    def is_game_over(self) -> bool:
        return self.player.is_game_over()

    def get_score(self) -> int:
        return self.score.get_score()

    def get_lives(self) -> int:
        return self.player.lives

    def get_player_position(self) -> tuple[int, int]:
        return self.player.get_position()

    def get_ghost_positions(self) -> list[tuple[int, int]]:
        return [
            ghost.get_position() for ghost in self.ghosts
        ]

    def get_remaining_pacgums(self) -> int:
        return self.collectibles.get_remaining_count()

    def is_power_mode_active(self) -> bool:
        return self.power_mode.is_active()
