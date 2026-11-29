"""Editing an ares save state to jump to a moment of play: scores, answer time, the family that has control."""
import pytest

import ffstate as T


def blank():
    return bytes(T.WRAM + 0x20000)


def ram(st, a, n=1):
    return st[T.WRAM + a:T.WRAM + a + n]


def test_scores_are_written_as_the_game_keeps_them():
    st = T.edit(blank(), score1=310, score2=43)
    assert ram(st, 0xAA4, 2) == bytes([0x10, 0x03]) and ram(st, 0xAA6, 2) == bytes([0x43, 0x00])
    assert T.read(st)["score1"] == 310 and T.read(st)["score2"] == 43


def test_answer_time_and_the_family_with_control():
    st = T.edit(blank(), time=99, control=2)
    assert ram(st, 0x43F) == bytes([0x99]) and ram(st, 0x8DF) == bytes([2])
    assert T.read(T.edit(st, control=1))["control"] == 1


def test_values_the_game_cannot_hold_are_refused():
    with pytest.raises(AssertionError, match="0 to 9999"):
        T.edit(blank(), score1=10000)
    with pytest.raises(AssertionError, match="1 to 99"):
        T.edit(blank(), time=120)
    with pytest.raises(AssertionError, match="1 or 2"):
        T.edit(blank(), control=3)


def test_a_file_is_edited_in_place_or_copied(tmp_path):
    src = tmp_path / "a.bs1"; src.write_bytes(blank())
    T.edit_file(str(src), str(tmp_path / "a.bs2"), score1=999)
    assert T.read((tmp_path / "a.bs2").read_bytes())["score1"] == 999 and T.read(src.read_bytes())["score1"] == 0
