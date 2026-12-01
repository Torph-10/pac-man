import sys
import json
from typing import Any


class ParseConfig:
    def __init__(self, config_path: str) -> None:
        self.config_path = config_path

    def parse_config_file(self) -> dict[str, Any]:

        try:
            with open(self.config_path, "r") as f:
                config_data = f.read()
        except Exception as e:
            print("Error:", e)
            sys.exit(1)

        clean_lines: list[str] = []
        for line in config_data.splitlines():
            if not line.strip() or line.strip().startswith("#"):
                continue

            clean_lines.append(line)

        json_text = "\n".join(clean_lines)
        try:
            data = json.loads(json_text)
        except Exception as e:
            print("Error: invalid JSON:", e)
            sys.exit(1)
        if not isinstance(data, dict):
            print("Error: config must be a JSON object")
            sys.exit(1)

        return data



if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Error: usage: python3 pac-man.py config.json")
        sys.exit(1)
    parser = ParseConfig(sys.argv[1])
    config = parser.parse_config_file()
