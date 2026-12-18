
import pytest

from mansion import (
    Mansion, Room, LockedRoom, Player, Clue,
    KEY_NAME, EXIT_NAME, ALL_CLUES,
)


def test_add_clues():
    p = Player()
    assert p.add_clue(Clue("след", "описание")) is True
    assert p.add_clue(Clue("книга", "описание")) is True
    assert [c.name for c in p.clues] == ["след", "книга"]


def test_no_duplicate():
    p = Player()
    assert p.add_clue(Clue("след", "описание")) is True
    assert p.add_clue(Clue("след", "другое описание")) is False
    assert len(p.clues) == 1


def test_enter_polymorphism():
    assert Room("холл", "Текст.", []).enter(None) == "Текст."
    locked = LockedRoom("выход", "Текст.", [])
    assert "заперта" in locked.enter(None)


def test_key_only_in_study_and_victory():
    m = Mansion()
    m.move("кабинет")
    assert m.take() == f"Взято: {KEY_NAME}"
    m.move("холл")
    m.move(EXIT_NAME)          # подойти к двери можно без ключа
    assert m.finish() == m.get_ending()   # ключ применён автоматически
    assert m.won


def test_victory_needs_key():
    m = Mansion()
    m.move(EXIT_NAME)          # стоять у двери можно
    assert not m.won
    assert "заперта" in m.finish()   # но уйти без ключа нельзя


@pytest.mark.parametrize("taken", [
    [],
    ["след"],
    ["след", "книга", "сигарета", "царапины", "пыль", "тень", "воск"],
])
def test_generators(taken):
    m = Mansion()
    assert m.collected_clues(taken) == [c for c in ALL_CLUES if c in taken]
    assert m.not_found_clues(taken) == [c for c in ALL_CLUES if c not in taken]
    assert len(m.collected_clues(taken)) + len(m.not_found_clues(taken)) == len(ALL_CLUES)


def test_random_clue():
    m = Mansion()
    assert m.random_clue() in ALL_CLUES



