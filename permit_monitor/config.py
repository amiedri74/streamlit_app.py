from __future__ import annotations

import json
from pathlib import Path
from typing import Any


def load_config(path: str | Path = "config.yaml") -> dict[str, Any]:
    config_path = Path(path)
    if not config_path.exists():
        raise FileNotFoundError(f"Missing configuration file: {config_path}")
    with config_path.open("r", encoding="utf-8") as file_obj:
        return json.load(file_obj)
