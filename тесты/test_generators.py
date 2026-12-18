import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pytest

from mansion import Mansion, ALL_CLUES


@pytest.mark.parametrize("collected,expected", [
    ([], []),
    (["след"], ["след"]),
    (["след", "книга", "воск"], ["след", "книга", "воск"]),
])
def test_collected_clues(collected, expected):
    m = Mansion()
    assert m.collected_clues(collected) == expected


@pytest.mark.parametrize("collected,expected", [
    ([], ALL_CLUES),
    (["след"], [c for c in ALL_CLUES if c != "след"]),
    (["след", "книга", "сигарета", "царапины", "пыль", "тень"], ["воск"]),
])
def test_not_found_clues(collected, expected):
    m = Mansion()
    assert m.not_found_clues(collected) == expected


@pytest.mark.parametrize("collected,expected", [
    ([], 7),
    (["след", "книга", "сигарета", "царапины", "пыль", "тень"], 1),
])
def test_suspicious_rooms(collected, expected):
    m = Mansion()
    rooms = m.suspicious_rooms(collected, set())
    assert len(rooms) == expected
    assert all(r.endswith("(ещё не осмотрена)") for r in rooms)


def test_suspicious_rooms_marks_unvisited():
    m = Mansion()
    rooms = m.suspicious_rooms([], {"холл"})
    assert "холл" in rooms          # посещён — без пометки
    assert "библиотека (ещё не осмотрена)" in rooms


@pytest.mark.parametrize("collected", [
    [],
    ["след"],
    ["след", "книга"],
])
def test_clue_descriptions(collected):
    m = Mansion()
    desc = m.clue_descriptions(collected)
    assert len(desc) == len(ALL_CLUES)          # отчёт всегда по всем уликам
    for line in desc:
        if "ещё не найдена" in line:
            name = line.split("«")[1].split("»")[0]
            assert name not in collected        # ненайденная не помечена как найденная
        else:
            name = line.replace("Улика: ", "")  # найденная — короткой строкой
            assert line == f"Улика: {name}"
            assert name in collected
    assert ("Улика: след" in desc) == ("след" in collected)





