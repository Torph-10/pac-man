
import sys
import json
from typing import Any


DEFAULT_LEVELS = [
    {"width": 14, "height": 14},
    {"width": 15, "height": 11},
    {"width": 17, "height": 17},
    {"width": 19, "height": 19},
    {"width": 21, "height": 19},
    {"width": 21, "height": 21},
    {"width": 23, "height": 21},
    {"width": 25, "height": 21},
    {"width": 27, "height": 23},
    {"width": 29, "height": 23},
]

DEFAULT_VALUES = {
    "highscore_filename": "highscores.json",
    "lives": 3,
    "pacgum": 42,
    "points_per_pacgum": 10,
    "points_per_super_pacgum": 50,
    "points_per_ghost": 200,
    "seed": 42,
    "level_max_time": 90,
    "power_mode_duration": 7,
}

KNOWN_CONFIG_KEYS = set(DEFAULT_VALUES) | {"levels"}

VALUE_RANGES = {
    "lives": (1, 4),
    "points_per_pacgum": (0, 100),
    "points_per_super_pacgum": (0, 500),
    "points_per_ghost": (0, 2000),
    "seed": (0, None),
    "level_max_time": (30, 300),
    "power_mode_duration": (1, 30),
}

MIN_MAZE_DIMENSION = 6
MAX_MAZE_DIMENSION = 50
MIN_LEVELS = 10


class ConfigValidator:
    """Validate configuration settings."""

    @staticmethod
    def get_default_levels() -> list[dict[str, int]]:
        return [level.copy() for level in DEFAULT_LEVELS]

    @staticmethod
    def get_default_level(index: int) -> dict[str, int]:
        if index < len(DEFAULT_LEVELS):
            return DEFAULT_LEVELS[index].copy()

        return DEFAULT_LEVELS[-1].copy()

    @staticmethod
    def validate_level(
        level: Any, index: int
    ) -> dict[str, int]:
        """Validate one level and replace invalid values with defaults."""

        default_level = ConfigValidator.get_default_level(index)

        if not isinstance(level, dict):
            print(
                f"Warning: level {index + 1} is invalid ({level!r}). "
                "Using default level.",
                file=sys.stderr
            )
            return default_level

        if "width" not in level or "height" not in level:
            print(
                f"Warning: level {index + 1} is missing width or height. "
                "Using default level.",
                file=sys.stderr
            )
            return default_level

        width = level["width"]
        height = level["height"]

        if type(width) is not int or type(height) is not int:
            print(
                f"Warning: level {index + 1} width and height "
                "must be integers. Using default level.",
                file=sys.stderr
            )
            return default_level

        if (
            width < MIN_MAZE_DIMENSION
            or height < MIN_MAZE_DIMENSION
        ):
            print(
                f"Warning: level {index + 1} dimensions are too small. "
                "Using default level.",
                file=sys.stderr
            )
            return default_level

        if (
            width > MAX_MAZE_DIMENSION
            or height > MAX_MAZE_DIMENSION
        ):
            print(
                f"Warning: level {index + 1} dimensions are too big. "
                "Using default level.",
                file=sys.stderr
            )
            return default_level

        return {"width": width, "height": height}

    @staticmethod
    def fill_missing_levels(
        levels: list[dict[str, int]]
    ) -> list[dict[str, int]]:
        """Add default levels until the minimum level count is reached."""

        if len(levels) < MIN_LEVELS:
            missing = MIN_LEVELS - len(levels)

            print(
                f"Warning: only {len(levels)} valid levels available. "
                f"Adding {missing} default levels.",
                file=sys.stderr
            )

        while len(levels) < MIN_LEVELS:
            levels.append(
                ConfigValidator.get_default_level(len(levels))
            )

        return levels

    @staticmethod
    def validate_levels(
        config: dict[str, Any]
    ) -> list[dict[str, int]]:
        """Validate the levels configuration."""

        if "levels" not in config:
            print(
                "Warning: levels is missing. Using default levels.",
                file=sys.stderr
            )
            return ConfigValidator.get_default_levels()

        levels = config["levels"]

        if not isinstance(levels, list):
            print(
                "Warning: levels must be a list. Using default levels.",
                file=sys.stderr
            )
            return ConfigValidator.get_default_levels()

        validated_levels: list[dict[str, int]] = []

        for index, level in enumerate(levels):
            validated_level = ConfigValidator.validate_level(
                level, index
            )
            validated_levels.append(validated_level)

        return ConfigValidator.fill_missing_levels(validated_levels)

    @staticmethod
    def validate_filename(value: Any, default: str) -> str:
        """Validate the highscore filename."""

        if not isinstance(value, str) or not value.strip():
            print(
                f"Warning: highscore_filename = {value!r} is invalid. "
                f"Using {default!r}.",
                file=sys.stderr
            )
            return default

        return value

    @staticmethod
    def clamp_value(key: str, value: int, default: int) -> int:
        """Replace an out-of-range value with the default value."""

        if key not in VALUE_RANGES:
            return value

        minimum, maximum = VALUE_RANGES[key]

        if value < minimum:
            print(
                f"Warning: {key} = {value} is too low. "
                f"Using {default}.",
                file=sys.stderr
            )
            value = default

        elif maximum is not None and value > maximum:
            print(
                f"Warning: {key} = {value} is too high. "
                f"Using {default}.",
                file=sys.stderr
            )
            value = default

        return value

    @staticmethod
    def validate_integer_setting(
        key: str, value: Any, default: int
    ) -> int:
        """Validate an integer setting and apply its allowed range."""

        if type(value) is not int:
            print(
                f"Warning: {key} = {value!r} has wrong type. "
                f"Using {default!r}.",
                file=sys.stderr
            )
            return default

        return ConfigValidator.clamp_value(key, value, default)

    @staticmethod
    def validate_setting(
        key: str,
        config: dict[str, Any],
        default: Any
    ) -> Any:
        """Validate one simple configuration setting."""

        if key not in config:
            print(
                f"Warning: {key} is missing. "
                f"Using default {default!r}.",
                file=sys.stderr
            )
            return default

        value = config[key]

        if key == "highscore_filename":
            return ConfigValidator.validate_filename(value, default)

        return ConfigValidator.validate_integer_setting(
            key, value, default
        )

    @staticmethod
    def validate_simple_settings(
        config: dict[str, Any]
    ) -> dict[str, Any]:
        """Validate simple settings and replace invalid values."""

        validated_config: dict[str, Any] = {}

        for key, default in DEFAULT_VALUES.items():
            validated_config[key] = ConfigValidator.validate_setting(
                key, config, default
            )

        validated_config["levels"] = ConfigValidator.validate_levels(
            config
        )

        return validated_config


class ParseConfig:
    """Read and parse the Pac-Man configuration file."""

    def __init__(self, config_path: str) -> None:
        """Initialize the configuration parser."""

        self.config_path = config_path

    def read_file(self) -> str:
        """Read the configuration file."""

        try:
            with open(self.config_path, "r", encoding="utf-8") as f:
                config_data = f.read()

        except FileNotFoundError:
            print(
                f"Error: config file '{self.config_path}' does not exist.",
                file=sys.stderr
            )
            sys.exit(1)

        except IsADirectoryError:
            print(
                f"Error: '{self.config_path}' is a directory, not a file.",
                file=sys.stderr
            )
            sys.exit(1)

        except PermissionError:
            print(
                f"Error: permission denied, cannot read '{self.config_path}'.",
                file=sys.stderr
            )
            sys.exit(1)

        except UnicodeDecodeError:
            print(
                "Error: config file "
                f"'{self.config_path}' isn't valid UTF-8 text.",
                file=sys.stderr
            )
            sys.exit(1)

        except OSError as e:
            print(
                f"Error: cannot read config file '{self.config_path}': {e}",
                file=sys.stderr
            )
            sys.exit(1)

        return config_data

    @staticmethod
    def remove_comments(config_data: str) -> str:
        """Remove empty lines and full-line comments from JSON text."""

        clean_lines: list[str] = []

        for line in config_data.splitlines():
            if not line.strip() or line.strip().startswith("#"):
                continue

            clean_lines.append(line)

        return "\n".join(clean_lines)

    def parse_config_file(self) -> dict[str, Any]:
        """Read, parse, filter, and validate the configuration file."""

        config_data = self.read_file()
        json_text = self.remove_comments(config_data)

        try:
            data = json.loads(json_text)

        except json.JSONDecodeError as e:
            print(
                f"Error: invalid JSON in '{self.config_path}': {e}",
                file=sys.stderr
            )
            sys.exit(1)

        if not isinstance(data, dict):
            print(
                "Error: config must be a JSON object.",
                file=sys.stderr
            )
            sys.exit(1)

        filtered_data: dict[str, Any] = {
            key: value
            for key, value in data.items()
            if key in KNOWN_CONFIG_KEYS
        }

        return ConfigValidator.validate_simple_settings(filtered_data)

    @classmethod
    def main(cls) -> dict[str, Any]:
        """Run the configuration parser."""

        if len(sys.argv) != 2:
            print(
                "Error: usage: python3 pac-man.py config.json",
                file=sys.stderr
            )
            sys.exit(1)

        try:
            parser = cls(sys.argv[1])
            config = parser.parse_config_file()
            return config
        except KeyboardInterrupt:
            print(
                "\nError: operation cancelled by user.",
                file=sys.stderr
            )
            sys.exit(1)

        except Exception as error:
            print(
                f"Error: unexpected error: {error}",
                file=sys.stderr
            )
            sys.exit(1)


if __name__ == "__main__":
    ParseConfig.main()
