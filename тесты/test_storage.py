import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pytest

import storage
from mansion import Mansion, KEY_NAME


def test_save_load(monkeypatch, tmp_path):
    monkeypatch.chdir(tmp_path)
    m = Mansion()
    m.move("кабинет")
    m.take()
    storage.save(m)
    m2 = storage.load()
    assert m2.current.name == "кабинет"
    assert KEY_NAME in m2.player.inventory
    assert KEY_NAME not in m2.rooms["кабинет"].items


def test_load_bad(monkeypatch, tmp_path):
    monkeypatch.chdir(tmp_path)
    with pytest.raises(ValueError):
        storage.load()

