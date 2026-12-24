import copy
import json
from pathlib import Path

DEFAULT = {
    "games_played": 0,
    "games_won": 0,
    "games_lost": 0,
    "games_tied": 0,
    "last_game": {
        "timestamp": None,
        "rounds_requested": 0,
        "rounds_won": 0,
        "rounds_lost": 0,
        "rounds_draw": 0,
        "result": None,
    },
}

FILE = "stats.json"
path = Path(FILE)


def load_json(file_path=path):
    with open(file_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    return data


def validate_stats(stats, expected=DEFAULT):
    if not isinstance(stats, dict):
        return False

    if stats.keys() != expected.keys():
        return False

    for key in expected:
        expected_value = expected[key]
        actual_value = stats[key]

        if isinstance(expected_value, dict):
            if not isinstance(actual_value, dict):
                return False

            if not validate_stats(actual_value, expected_value):
                return False

        elif type(expected_value) is int:
            if type(actual_value) is not int:
                return False

        elif expected_value is None:
            if actual_value is not None and not isinstance(actual_value, str):
                return False

        elif type(actual_value) is not type(expected_value):
            return False

    return True


def default_json(file_path=path, default=DEFAULT):
    stats = copy.deepcopy(default)

    with open(file_path, "w", encoding="utf-8") as f:
        json.dump(stats, f, indent=4, ensure_ascii=False)

    return stats


def load_stats(file_path=path, default=DEFAULT):
    if not file_path.exists():
        return default_json(file_path, default)

    try:
        stats = load_json(file_path)
    except (json.JSONDecodeError, UnicodeDecodeError):
        return default_json(file_path, default)

    if validate_stats(stats, default):
        return stats

    return default_json(file_path, default)


def save_stats(stats, file_path=path):
    with open(file_path, "w", encoding="utf-8") as f:
        json.dump(stats, f, indent=4, ensure_ascii=False)


def save_update_stats(match_stats, result, file_path=path):
    stats = load_stats(file_path)

    if not validate_stats(match_stats, DEFAULT["last_game"]):
        raise ValueError("Invalid match_stats structure")

    stats["last_game"] = match_stats
    stats["games_played"] += 1

    match result:
        case "W":
            stats["games_won"] += 1

        case "L":
            stats["games_lost"] += 1

        case "D":
            stats["games_tied"] += 1

    save_stats(stats, file_path)
