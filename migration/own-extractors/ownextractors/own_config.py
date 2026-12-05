"""Our own settings for the vendored extractors.

Replaces the upstream remote configuration. Values live in ``own_config.json`` next to this file and nothing is fetched.
"""
import json
import os

_PATH = os.path.join(os.path.dirname(__file__), "own_config.json")


def get_config() -> dict:
    try:
        with open(_PATH, encoding="utf-8") as f:
            data = json.load(f)
        return data if isinstance(data, dict) else {}
    except (OSError, ValueError):
        return {}
