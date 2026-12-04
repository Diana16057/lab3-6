import json

SAVE_FILE = "mansion_save.json"
REQUIRED_KEYS = ("current_room", "collected_clues", "inventory", "visited_rooms")


def save_state(state, filepath=SAVE_FILE):
    """Сохраняет состояние в JSON-файл."""
    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(state, f, ensure_ascii=False, indent=2)
    return filepath


def load_state(filepath=SAVE_FILE):
    """Загружает состояние из JSON-файла. Бросает ValueError при ошибке.

    JSONDecodeError — наследник ValueError, поэтому и битый JSON,
    и отсутствующий файл, и нехватка ключей дают одну ошибку ValueError.
    """
    try:
        with open(filepath, encoding="utf-8") as f:
            data = json.load(f)
    except (FileNotFoundError, json.JSONDecodeError, OSError):
        raise ValueError(f"Некорректный файл сохранения: «{filepath}»")
    if not isinstance(data, dict) or any(k not in data for k in REQUIRED_KEYS):
        raise ValueError("В файле сохранения не хватает данных.")
    return data