import json

from mansion import Mansion

SAVE_FILE = "save.json"


def save(mansion, path=SAVE_FILE):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(mansion.to_dict(), f, ensure_ascii=False, indent=2)


def load(path=SAVE_FILE):
    try:
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
    except FileNotFoundError:
        raise ValueError("Файл сохранения не найден")
    except json.JSONDecodeError:
        raise ValueError("Файл сохранения повреждён")
    return Mansion.from_dict(data)
