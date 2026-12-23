import json
import sys
from typing import Any


MAX_HIGHSCORES = 10
MAX_NAME_LENGTH = 10


class HighscoreManager:
    """Load, validate, and save the top 10 Pac-Man highscores."""

    def __init__(self, filename: str) -> None:
        """Initialize the highscore manager.

        Args:
            filename: Path to the highscore JSON file.

        Returns:
            None.
        """
        self.filename = filename

    def is_valid_name(self, name: Any) -> bool:
        """Check if a player name follows the subject rules.

        Args:
            name: Player name to validate.

        Returns:
            True if the name is valid, False otherwise.
        """
        if not isinstance(name, str):
            return False

        if not name.strip() or len(name) > MAX_NAME_LENGTH:
            return False

        for char in name:
            if not (char.isalnum() or char == " "):
                return False

        return True

    def is_valid_score(self, score: Any) -> bool:
        """Check if a score is a non-negative integer.

        Args:
            score: Score value to validate.

        Returns:
            True if the score is a valid non-negative integer, False otherwise.
        """
        if type(score) is not int:
            return False

        return score >= 0

    def sort_and_trim(
        self, scores: list[dict[str, Any]]
    ) -> list[dict[str, Any]]:
        """Sort highscores from highest to lowest and keep the top 10.

        Args:
            scores: List of valid highscore entries.

        Returns:
            A sorted list containing at most MAX_HIGHSCORES entries.
        """
        sorted_scores = list(scores)
        sorted_scores.sort(
            key=lambda entry: int(entry["score"]), reverse=True
        )
        return sorted_scores[:MAX_HIGHSCORES]

    def load_highscores(self) -> list[dict[str, Any]]:
        """Read and validate highscores from the JSON file.

        Returns:
            A sorted list of up to 10 valid highscore dictionaries.
        """
        try:
            with open(self.filename, "r", encoding="utf-8") as file:
                content = file.read()

        except FileNotFoundError:
            return []

        except IsADirectoryError:
            print(
                f"Warning: '{self.filename}' is a directory, not a file.",
                file=sys.stderr,
            )
            return []

        except PermissionError:
            print(
                f"Warning: permission denied reading '{self.filename}'.",
                file=sys.stderr,
            )
            return []

        except UnicodeDecodeError:
            print(
                f"Warning: '{self.filename}' is not valid UTF-8 text.",
                file=sys.stderr,
            )
            return []

        except OSError as error:
            print(
                f"Warning: cannot read '{self.filename}': {error}",
                file=sys.stderr,
            )
            return []

        if not content.strip():
            return []

        try:
            data = json.loads(content)

        except json.JSONDecodeError as error:
            print(
                f"Warning: invalid JSON in '{self.filename}': {error}",
                file=sys.stderr,
            )
            return []

        if not isinstance(data, list):
            print(
                f"Warning: '{self.filename}' must contain a JSON list.",
                file=sys.stderr,
            )
            return []

        valid_scores: list[dict[str, Any]] = []

        for entry in data:
            if not isinstance(entry, dict):
                print(
                    "Warning: skipping invalid highscore entry.",
                    file=sys.stderr,
                )
                continue

            name = entry.get("name")
            score = entry.get("score")

            if not self.is_valid_name(name) or not self.is_valid_score(score):
                print(
                    f"Warning: skipping invalid highscore ({entry!r}).",
                    file=sys.stderr,
                )
                continue

            valid_scores.append({
                "name": name,
                "score": score,
            })

        return self.sort_and_trim(valid_scores)

    def save_highscores(self, scores: list[dict[str, Any]]) -> bool:
        """Save the top 10 highscores to the JSON file.

        Args:
            scores: List of highscore entries to save.

        Returns:
            True if saving succeeded, False otherwise.
        """
        top_scores = self.sort_and_trim(scores)

        try:
            with open(self.filename, "w", encoding="utf-8") as file:
                json.dump(top_scores, file, indent=4)

        except IsADirectoryError:
            print(
                f"Warning: '{self.filename}' is a directory, cannot save.",
                file=sys.stderr,
            )
            return False

        except PermissionError:
            print(
                f"Warning: permission denied saving '{self.filename}'.",
                file=sys.stderr,
            )
            return False

        except OSError as error:
            print(
                f"Warning: cannot save '{self.filename}': {error}",
                file=sys.stderr,
            )
            return False

        return True

    def add_highscore(
        self, name: str, score: int
    ) -> list[dict[str, Any]]:
        """Validate, add, save, and return the updated top 10 highscores.

        Args:
            name: Player name (max 10 alphanumeric/space characters).
            score: Player final score (non-negative integer).

        Returns:
            The updated sorted list of top 10 highscores.
        """
        scores = self.load_highscores()

        if not self.is_valid_name(name):
            print(
                f"Warning: invalid player name {name!r}. Score not saved.",
                file=sys.stderr,
            )
            return scores

        if not self.is_valid_score(score):
            print(
                f"Warning: invalid score {score!r}. Score not saved.",
                file=sys.stderr,
            )
            return scores

        scores.append({
            "name": name,
            "score": score,
        })
        top_scores = self.sort_and_trim(scores)
        self.save_highscores(top_scores)
        return top_scores
