import sys
import time
import pygame
from typing import Any
from parser import ParseConfig
from maze.maze_loader import MazeLoader
from maze.ghost import Ghost
from maze.player import Player
from highscore import HighscoreManager, MAX_NAME_LENGTH
from maze.game_manager import GameManager

CELL = 40
HUD_HEIGHT = 60
MENU_TOP = 150
MENU_GAP = 50
LIST_TOP = 110
LIST_GAP = 26
LEFT_MARGIN = 20
GHOST_DELAY = 0.4
INSTRUCTION_LINES = [
    "Arrow keys or WASD: move",
    "P: pause the game",
    "C: cheat mode (then keys 1 to 4)",
    "1: invincible   2: skip level",
    "3: freeze ghosts   4: extra life",
    "Eat all small dots to win a level.",
    "Big dots make ghosts edible.",
    "Eat edible ghosts for bonus points.",
    "A ghost touch costs one life.",
    "No lives left: game over.",
    "Finish every level to win.",
    "Each level has a time limit.",
]
CHEAT_COLOR = (255, 0, 0)
RIGHT_MARGIN = 10
PAUSE_OPTIONS = ["Resume", "Return to Main Menu"]
HINT_COLOR = (150, 150, 150)
SELECTED_COLOR = (255, 255, 0)
GAME_OVER_COLOR = (255, 0, 0)
VICTORY_COLOR = (0, 255, 0)
WALL_COLOR = (200, 200, 200)
BLOCK_COLOR = (30, 60, 200)
EDIBLE_COLOR = (0, 0, 255)
DOT_COLOR = (255, 255, 255)
PLAYER_COLOR = (255, 255, 0)
TITLE_COLOR = (255, 255, 0)
TEXT_COLOR = (255, 255, 255)
GHOST_COLORS = [(255, 0, 0), (255, 184, 255), (0, 255, 255), (255, 184, 82)]
MENU_OPTIONS = ["Start Game", "View Highscores", "Instructions", "Exit"]
MOVE_KEYS = {
    pygame.K_UP: 1, pygame.K_w: 1,
    pygame.K_RIGHT: 2, pygame.K_d: 2,
    pygame.K_DOWN: 4, pygame.K_s: 4,
    pygame.K_LEFT: 8, pygame.K_a: 8,
}



def center(x: int, y: int) -> tuple[int, int]:
    """Convert a grid position to the pixel at the middle of the cell."""
    return x * CELL + CELL // 2, y * CELL + CELL // 2


def window_size(maze: list[list[int]]) -> tuple[int, int]:
    """Return the window width and height, in pixels, for this maze."""
    width = len(maze[0]) * CELL
    height = len(maze) * CELL + HUD_HEIGHT
    return width, height


def draw_maze(screen: pygame.Surface, maze: list[list[int]]) -> None:
    """Draw the walls of every cell."""
    for y, row in enumerate(maze):
        for x, cell in enumerate(row):
            left = x * CELL
            top = y * CELL
            right = left + CELL
            bottom = top + CELL

            if cell == 15:
                pygame.draw.rect(screen, BLOCK_COLOR,
                                 (left, top, CELL, CELL))
                continue
            if cell & 1:
                pygame.draw.line(screen, WALL_COLOR,
                                 (left, top), (right, top), 2)
            if cell & 2:
                pygame.draw.line(screen, WALL_COLOR,
                                 (right, top), (right, bottom), 2)
            if cell & 4:
                pygame.draw.line(screen, WALL_COLOR,
                                 (left, bottom), (right, bottom), 2)
            if cell & 8:
                pygame.draw.line(screen, WALL_COLOR,
                                 (left, top), (left, bottom), 2)


def draw_dots(
    screen: pygame.Surface,
    pacgums: list[tuple[int, int]],
    super_pacgums: list[tuple[int, int]]
) -> None:
    """Draw the small dots and the big dots."""
    for x, y in pacgums:
        pygame.draw.circle(screen, DOT_COLOR, center(x, y), 2)
    for x, y in super_pacgums:
        pygame.draw.circle(screen, DOT_COLOR, center(x, y), 6)


def draw_ghosts(
    screen: pygame.Surface,
    ghosts: list[Ghost],
    power_mode: bool
) -> None:
    """Draw the ghosts: normal color, blue if edible, hidden if eaten."""
    for ghost, color in zip(ghosts, GHOST_COLORS):
        if ghost.is_eaten:
            continue
        if power_mode:
            color = EDIBLE_COLOR
        pygame.draw.circle(screen, color,
                           center(ghost.x, ghost.y), CELL // 2 - 4)


def draw_player(screen: pygame.Surface, player: Player) -> None:
    """Draw the player."""
    pygame.draw.circle(screen, PLAYER_COLOR,
                       center(player.x, player.y), CELL // 2 - 4)


def draw_hud(
    screen: pygame.Surface,
    font: pygame.font.Font,
    maze_pixel_height: int,
    score: int,
    lives: int,
    level: int,
    time_left: int
) -> None:
    """Draw score, lives, level and time in the bottom bar."""
    text = (
        f"Score: {score}   Lives: {lives}   "
        f"Level: {level}   Time: {time_left}"
    )
    image = font.render(text, True, TEXT_COLOR)
    screen.blit(image, (10, maze_pixel_height + 10))


def draw_menu(
    screen: pygame.Surface,
    title_font: pygame.font.Font,
    font: pygame.font.Font,
    selected: int
) -> None:
    """Draw the main menu: the title and the four options."""
    title_image = title_font.render("Pac-Man", True, TITLE_COLOR)
    title_x = (screen.get_width() - title_image.get_width()) // 2
    title_y = 40
    screen.blit(title_image, (title_x, title_y))
    for index, option in enumerate(MENU_OPTIONS):
        option_y = MENU_TOP + index * MENU_GAP
        if index == selected:
            color = SELECTED_COLOR
        else:
            color = TEXT_COLOR
        option_image = font.render(option, True, color)
        option_x = (screen.get_width() - option_image.get_width()) // 2
        screen.blit(option_image, (option_x, option_y))


def draw_highscores(
    screen: pygame.Surface,
    title_font: pygame.font.Font,
    font: pygame.font.Font,
    highscores: list[dict[str, Any]]
) -> None:
    """Draw the top 10 highscores."""
    title_image = title_font.render("Highscores", True, TITLE_COLOR)
    title_x = (screen.get_width() - title_image.get_width()) // 2
    title_y = 40
    screen.blit(title_image, (title_x, title_y))

    if not highscores:
        empty_image = font.render("No highscores yet", True, TEXT_COLOR)
        empty_x = (screen.get_width() - empty_image.get_width()) // 2
        screen.blit(empty_image, (empty_x, LIST_TOP))

    for index, entry in enumerate(highscores):
        name = entry["name"]
        points = entry["score"]
        line = f"{index + 1}. {name} - {points} pts"
        line_image = font.render(line, True, TEXT_COLOR)
        line_x = (screen.get_width() - line_image.get_width()) // 2
        line_y = LIST_TOP + index * LIST_GAP
        screen.blit(line_image, (line_x, line_y))

    hint_image = font.render("Press ESC to go back", True, HINT_COLOR)
    hint_x = (screen.get_width() - hint_image.get_width()) // 2
    hint_y = screen.get_height() - 40
    screen.blit(hint_image, (hint_x, hint_y))


def draw_instructions(
    screen: pygame.Surface,
    title_font: pygame.font.Font,
    font: pygame.font.Font
) -> None:
    """Draw the controls and the rules."""
    title_image = title_font.render("Instructions", True, TITLE_COLOR)
    title_x = (screen.get_width() - title_image.get_width()) // 2
    title_y = 40
    screen.blit(title_image, (title_x, title_y))

    for index, text in enumerate(INSTRUCTION_LINES):
        line_image = font.render(text, True, TEXT_COLOR)
        line_y = LIST_TOP + index * LIST_GAP
        screen.blit(line_image, (LEFT_MARGIN, line_y))

    hint_image = font.render("Press ESC to go back", True, HINT_COLOR)
    hint_x = (screen.get_width() - hint_image.get_width()) // 2
    hint_y = screen.get_height() - 40
    screen.blit(hint_image, (hint_x, hint_y))


def draw_pause(
    screen: pygame.Surface,
    title_font: pygame.font.Font,
    font: pygame.font.Font,
    selected: int
) -> None:
    """Draw the pause menu: the title and the two options."""
    title_image = title_font.render("Paused", True, TITLE_COLOR)
    title_x = (screen.get_width() - title_image.get_width()) // 2
    title_y = 40
    screen.blit(title_image, (title_x, title_y))
    for index, option in enumerate(PAUSE_OPTIONS):
        option_y = MENU_TOP + index * MENU_GAP
        if index == selected:
            color = SELECTED_COLOR
        else:
            color = TEXT_COLOR
        option_image = font.render(option, True, color)
        option_x = (screen.get_width() - option_image.get_width()) // 2
        screen.blit(option_image, (option_x, option_y))


def draw_game_over(
    screen: pygame.Surface,
    title_font: pygame.font.Font,
    font: pygame.font.Font,
    final_score: int
) -> None:
    """Draw the game over screen with the final score."""
    title_image = title_font.render("Game Over", True, GAME_OVER_COLOR)
    title_x = (screen.get_width() - title_image.get_width()) // 2
    title_y = 40
    screen.blit(title_image, (title_x, title_y))

    score_text = f"Final score: {final_score}"
    score_image = font.render(score_text, True, TEXT_COLOR)
    score_x = (screen.get_width() - score_image.get_width()) // 2
    screen.blit(score_image, (score_x, MENU_TOP))

    hint_image = font.render(
        "Press ENTER to save your score", True, HINT_COLOR
    )
    hint_x = (screen.get_width() - hint_image.get_width()) // 2
    hint_y = screen.get_height() - 40
    screen.blit(hint_image, (hint_x, hint_y))


def draw_victory(
    screen: pygame.Surface,
    title_font: pygame.font.Font,
    font: pygame.font.Font,
    final_score: int
) -> None:
    """Draw the victory screen with a message and the final score."""
    title_image = title_font.render("Victory!", True, VICTORY_COLOR)
    title_x = (screen.get_width() - title_image.get_width()) // 2
    title_y = 40
    screen.blit(title_image, (title_x, title_y))

    message = "Congratulations, you won!"
    message_image = font.render(message, True, VICTORY_COLOR)
    message_x = (screen.get_width() - message_image.get_width()) // 2
    screen.blit(message_image, (message_x, MENU_TOP))

    score_text = f"Final score: {final_score}"
    score_image = font.render(score_text, True, TEXT_COLOR)
    score_x = (screen.get_width() - score_image.get_width()) // 2
    score_y = MENU_TOP + MENU_GAP
    screen.blit(score_image, (score_x, score_y))

    hint_image = font.render(
        "Press ENTER to save your score", True, HINT_COLOR
    )
    hint_x = (screen.get_width() - hint_image.get_width()) // 2
    hint_y = screen.get_height() - 40
    screen.blit(hint_image, (hint_x, hint_y))


def draw_name_entry(
    screen: pygame.Surface,
    title_font: pygame.font.Font,
    font: pygame.font.Font,
    final_score: int,
    player_name: str
) -> None:
    """Draw the name entry screen."""
    title_image = title_font.render("Enter Name", True, TITLE_COLOR)
    title_x = (screen.get_width() - title_image.get_width()) // 2
    title_y = 40
    screen.blit(title_image, (title_x, title_y))

    score_text = f"Score: {final_score}"
    score_image = font.render(score_text, True, TEXT_COLOR)
    score_x = (screen.get_width() - score_image.get_width()) // 2
    screen.blit(score_image, (score_x, MENU_TOP))

    name_text = f"Name: {player_name}_"
    name_image = font.render(name_text, True, SELECTED_COLOR)
    name_x = (screen.get_width() - name_image.get_width()) // 2
    name_y = MENU_TOP + MENU_GAP
    screen.blit(name_image, (name_x, name_y))

    rule_text = f"Max {MAX_NAME_LENGTH} characters"
    rule_image = font.render(rule_text, True, HINT_COLOR)
    rule_x = (screen.get_width() - rule_image.get_width()) // 2
    rule_y = MENU_TOP + 2 * MENU_GAP
    screen.blit(rule_image, (rule_x, rule_y))

    hint_image = font.render(
        "Type your name and press ENTER", True, HINT_COLOR
    )
    hint_x = (screen.get_width() - hint_image.get_width()) // 2
    hint_y = screen.get_height() - 40
    screen.blit(hint_image, (hint_x, hint_y))


def draw_cheat_label(
    screen: pygame.Surface,
    font: pygame.font.Font,
    maze_pixel_height: int
) -> None:
    """Draw the CHEAT label on the right side of the HUD strip."""
    label_image = font.render("CHEAT", True, CHEAT_COLOR)
    label_x = screen.get_width() - label_image.get_width() - RIGHT_MARGIN
    label_y = maze_pixel_height + 35
    screen.blit(label_image, (label_x, label_y))


def main() -> None:
    """Load the config and the maze, then open a window that fits it."""
    config = ParseConfig.main()
    loader = MazeLoader(config)
    maze = loader.generate_maze(0)
    if maze is None:
        print("Error: cannot generate the maze.", file=sys.stderr)
        sys.exit(1)
    player_start = loader.get_player_start(maze)
    super_pacgums = loader.get_super_pacgum_positions(maze, player_start)
    pacgums = loader.get_pacgum_positions(maze, player_start, super_pacgums)
    ghost_positions = loader.get_ghost_positions(maze)
    ghosts = [Ghost(x, y) for x, y in ghost_positions]
    player = Player(*player_start)
    highscore_manager = HighscoreManager(config["highscore_filename"])
    highscores = highscore_manager.load_highscores()
    maze_height = len(maze)
    maze_pixel_height = maze_height * CELL

    pygame.init()
    screen = pygame.display.set_mode(window_size(maze))
    pygame.display.set_caption("Pac-Man")
    clock = pygame.time.Clock()
    font = pygame.font.Font(None, 28)
    title_font = pygame.font.Font(None, 64)
    start_time = time.monotonic()
    level = 1
    state = "menu"
    selected = 0
    pause_selected = 0
    invincible = False
    freeze_ghosts = False
    pause_start = 0.0
    cheat_mode = False
    power_mode = False
    cheat_requests = {"skip_level": False, "extra_life": False}
    player_name = ""
    game: GameManager | None = None
    last_ghost_move = time.monotonic()
    final_score = 0

    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN and state == "menu":
                if event.key == pygame.K_UP:
                    selected = (selected - 1) % len(MENU_OPTIONS)
                elif event.key == pygame.K_DOWN:
                    selected = (selected + 1) % len(MENU_OPTIONS)
                elif event.key == pygame.K_RETURN:
                    if selected == 0:
                        level = 1
                        game = GameManager(config)
                        last_ghost_move = time.monotonic()
                        state = "playing"
                        start_time = time.monotonic()
                    elif selected == 1:
                        state = "highscores"
                    elif selected == 2:
                        state = "instructions"
                    elif selected == 3:
                        running = False
            elif event.type == pygame.KEYDOWN and state == "highscores":
                if event.key == pygame.K_ESCAPE:
                    state = "menu"
            elif event.type == pygame.KEYDOWN and state == "instructions":
                if event.key == pygame.K_ESCAPE:
                    state = "menu"
            elif event.type == pygame.KEYDOWN and state == "playing":
                if event.key == pygame.K_p:
                    state = "paused"
                    pause_selected = 0
                    pause_start = time.monotonic()
                elif event.key == pygame.K_c:
                    cheat_mode = not cheat_mode
                    invincible = False
                    freeze_ghosts = False
                elif cheat_mode and event.key == pygame.K_1:
                    invincible = not invincible
                elif cheat_mode and event.key == pygame.K_2:
                    cheat_requests["skip_level"] = True
                elif cheat_mode and event.key == pygame.K_3:
                    freeze_ghosts = not freeze_ghosts
                elif cheat_mode and event.key == pygame.K_4:
                    cheat_requests["extra_life"] = True
                elif event.key in MOVE_KEYS and game is not None:
                    game.move_player(MOVE_KEYS[event.key])
            elif event.type == pygame.KEYDOWN and state == "paused":
                if event.key == pygame.K_UP:
                    pause_selected = (pause_selected - 1) % len(PAUSE_OPTIONS)
                elif event.key == pygame.K_DOWN:
                    pause_selected = (pause_selected + 1) % len(PAUSE_OPTIONS)
                elif event.key == pygame.K_RETURN:
                    if pause_selected == 0:
                        start_time += time.monotonic() - pause_start
                        state = "playing"
                    elif pause_selected == 1:
                        state = "menu"
            elif event.type == pygame.KEYDOWN and state == "game_over":
                if event.key == pygame.K_RETURN:
                    state = "name_entry"
                    player_name = ""
            elif event.type == pygame.KEYDOWN and state == "victory":
                if event.key == pygame.K_RETURN:
                    state = "name_entry"
                    player_name = ""
            elif event.type == pygame.KEYDOWN and state == "name_entry":
                if event.key == pygame.K_BACKSPACE:
                    player_name = player_name[:-1]
                elif event.key == pygame.K_RETURN:
                    if player_name.strip():
                        highscores = highscore_manager.add_highscore(
                            player_name, final_score
                        )
                        state = "menu"
                else:
                    typed = event.unicode
                    if len(player_name) < MAX_NAME_LENGTH:
                        if typed.isalnum() or typed == " ":
                            player_name += typed

        elapsed = int(time.monotonic() - start_time)
        time_left = max(0, config["level_max_time"] - elapsed)
        if state == "playing" and game is not None:
            now = time.monotonic()
            if now - last_ghost_move >= GHOST_DELAY:
                last_ghost_move = now
                if not freeze_ghosts:
                    game.update()
            # TEMPORARY: the engine will give the real time later
            if game.is_game_over():
                final_score = game.get_score()
                state = "game_over"
            elif game.is_level_complete() or (
                cheat_requests["skip_level"]
            ):
                cheat_requests["skip_level"] = False
                if level >= len(config["levels"]):
                    final_score = game.get_score()
                    state = "victory"
                else:
                    old_score = game.score
                    old_lives = game.player.lives
                    mn_h += 1
                    game = GameManager(config, level - 1)
                    game.score = old_score
                    game.player.lives = old_lives
                    screen = pygame.display.set_mode(window_size(game.maze))
                    maze_pixel_height = len(game.maze) * CELL
                    start_time = time.monotonic()
                    last_ghost_move = time.monotonic()
            if cheat_mode and cheat_requests["extra_life"]:
                game.player.lives += 1
                cheat_requests["extra_life"] = False
        

        screen.fill((0, 0, 0))
        if state == "menu":
            draw_menu(screen, title_font, font, selected)
        elif state == "highscores":
            draw_highscores(screen, title_font, font, highscores)
        elif state == "instructions":
            draw_instructions(screen, title_font, font)
        elif state == "playing" and game is not None:
            draw_maze(screen, game.maze)
            draw_dots(screen, game.collectibles.regular_pacgums,
                      game.collectibles.super_pacgums)
            draw_ghosts(screen, game.ghosts, game.is_power_mode_active())
            draw_player(screen, game.player)
            draw_hud(screen, font, maze_pixel_height,
                     game.get_score(), game.get_lives(), level, time_left)
            if cheat_mode:
                draw_cheat_label(screen, font, maze_pixel_height)
        elif state == "paused":
            draw_pause(screen, title_font, font, pause_selected)
        elif state == "game_over":
            draw_game_over(screen, title_font, font, final_score)
        elif state == "victory":
            draw_victory(screen, title_font, font, final_score)
        elif state == "name_entry":
            draw_name_entry(screen, title_font, font,
                            final_score, player_name)

        pygame.display.flip()
        clock.tick(60)

    pygame.quit()


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        pygame.quit()
        print("\nGame closed by the user.", file=sys.stderr)
        sys.exit(0)
    except Exception as error:
        pygame.quit()
        print(f"Error: {error}", file=sys.stderr)
        sys.exit(1)
