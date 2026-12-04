# -*- coding: utf-8 -*-
# test_storage.py — тесты сохранения/загрузки JSON: tmp_path, параметризация, pytest.raises.
import pytest

import mansion
import storage


def test_save_load_roundtrip(tmp_path):
    # Сохранили — загрузили — получили то же самое.
    state = {
        "current_room": "study",
        "collected_clues": ["след", "пыль"],
        "inventory": ["ключ"],
        "visited_rooms": ["hall", "study"],
    }
    path = tmp_path / "save.json"

    storage.save_state(state, str(path))

    assert storage.load_state(str(path)) == state


# Для одного параметра — обычные списки значений, без кортежей.
@pytest.mark.parametrize("collected", [
    [],
    ["след"],
    list(mansion.ALL_CLUES),
])
def test_save_load_different_clue_sets(tmp_path, collected):
    # Собираем состояние с заданным набором улик.
    state = {
        "current_room": "hall",
        "collected_clues": collected,
        "inventory": [],
        "visited_rooms": ["hall"],
    }
    path = tmp_path / "save.json"

    storage.save_state(state, str(path))

    assert storage.load_state(str(path))["collected_clues"] == collected


def test_load_missing_file(tmp_path):
    # Несуществующий файл должен дать ValueError, а не упасть молча.
    with pytest.raises(ValueError):
        storage.load_state(str(tmp_path / "nope.json"))


@pytest.mark.parametrize("bad_content", [
    "это вообще не json",
    "[1, 2, 3]",
    '{"current_room": "hall"}',
])
def test_load_corrupted_file(tmp_path, bad_content):
    # Пишем битое содержимое во временный файл.
    path = tmp_path / "broken.json"
    path.write_text(bad_content, encoding="utf-8")

    with pytest.raises(ValueError):
        storage.load_state(str(path))

