"""Commands the curation skills call instead of improvising: similar (C5) and keys (typing on the grid)."""
import json

import pytest

import familyfraud as G
import ffstate as T


def original(tmp_path):
    path = tmp_path / "questions.json"
    path.write_text(json.dumps({"main": [{"q": "NAME A HOT DRINK", "answers": []}, {"q": "NAME SOMETHING YOU DRINK COLD", "answers": []}],
                                "fast_money": [{"q": "NAME A DAY OF THE WEEK", "answers": []}]}))
    return str(path)


def test_similar_counts_questions_sharing_two_words_and_never_prints_them(tmp_path, capsys):
    assert G.similar(["DRINK", "HOT"], original(tmp_path)) == (1, 2)
    out = capsys.readouterr().out
    assert "1 question(s)" in out and "HOT DRINK" not in out and "NAME A" not in out


def test_similar_ignores_common_english_words(tmp_path):
    assert G.similar(["NAME", "SOMETHING", "DRINK"], original(tmp_path)) == (0, 1)


def test_similar_needs_the_extracted_game(tmp_path):
    with pytest.raises(SystemExit, match="extrayez d'abord le jeu"):
        G.similar(["DRINK", "HOT"], str(tmp_path / "missing.json"))


def test_keys_type_a_word_with_the_second_pad():
    assert T.keys("BAG", 2) == ["c", "s", "b", "s"] + ["c"] * 6 + ["s", "space"]


def test_keys_go_down_for_the_second_row_and_digits():
    assert T.keys("N1") == ["k", "z", "k", "l", "z", "Return"]


def test_keys_type_a_space_as_the_underscore():
    assert T.keys("A B")[:2] == ["z", "k"] and T.keys("A B")[-1] == "Return"


def test_keys_refuse_what_the_grid_cannot_type():
    with pytest.raises(AssertionError, match="cannot be typed"):
        T.keys("L'ANANAS")
