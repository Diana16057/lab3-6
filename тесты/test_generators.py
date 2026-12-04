# -*- coding: utf-8 -*-
# test_generators.py — тесты генераторов списков (лаб. 5).
import pytest

from mansion import ALL_CLUES, collected_clues, not_found_clues, suspicious_rooms, clue_descriptions

ALL_ROOMS = {"hall", "library", "study", "bedroom", "basement", "attic", "exit"}


# Для ОДНОГО параметра значения передаются как есть — обычные списки, без кортежей.
@pytest.mark.parametrize("collected", [
    [],
    ["след"],
    list(ALL_CLUES),
])
def test_collected_clues(collected):
    # Собранные улики — это подмножество all_clues в порядке эталона.
    assert collected_clues(collected) == [c for c in ALL_CLUES if c in collected]


@pytest.mark.parametrize("collected", [
    [],
    ["след"],
    list(ALL_CLUES),
])
def test_not_found_clues(collected):
    # Требование варианта: в ненайденных нет уже собранных улик.
    missing = not_found_clues(collected)

    assert not (set(missing) & set(collected))
    assert len(missing) == len(ALL_CLUES) - len(collected)


# Здесь два параметра — здесь кортежи как раз уместны.
@pytest.mark.parametrize("collected,expected", [
    ([], {"холл", "подвал", "чердак", "библиотека", "кабинет", "спальня", "входная дверь"}),
    (["след"], {"подвал", "чердак", "библиотека", "кабинет", "спальня", "входная дверь"}),
    (list(ALL_CLUES), set()),
])
def test_suspicious_rooms(collected, expected):
    # Комнаты с неподобранными уликами; все комнаты считаем посещёнными.
    assert set(suspicious_rooms(collected, ALL_ROOMS)) == expected


def test_suspicious_rooms_marks_unvisited():
    # Непосещённая комната получает пометку, посещённая — нет.
    result = suspicious_rooms(["след"], {"hall"})

    assert all("(ещё не осмотрена)" in r for r in result)
    assert "холл" not in result  # его улика собрана и он посещён


@pytest.mark.parametrize("collected", [
    [],
    ["след"],
    list(ALL_CLUES),
])
def test_clue_descriptions(collected):
    # Каждая улика упомянута ровно один раз; найденные — короткой строкой.
    lines = clue_descriptions(collected)

    assert len(lines) == len(ALL_CLUES)
    for c, line in zip(ALL_CLUES, lines):
        assert c in line
        if c in collected:
            assert line.startswith("Улика: ")
        else:
            assert line.startswith("Улика «")
