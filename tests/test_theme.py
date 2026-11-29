"""The theme format: the model accepts the Family Fraud theme, refuses mistakes, and the schema file matches it."""
import json, os, shutil

import pytest

import familyfraud as G

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FRAUD = os.path.join(ROOT, "themes", "fraud")


def test_the_family_fraud_theme_is_valid():
    theme = G.read_theme(FRAUD)
    assert len(theme["family_names"]) == 8 and theme["questions"]["main"] and theme["questions"]["from_banks"]


def test_the_schema_file_is_derived_from_the_model():
    assert json.load(open(os.path.join(ROOT, "theme.schema.json"))) == G.Theme.model_json_schema(by_alias=True)


def broken(tmp_path, change):
    d = tmp_path / "t"; shutil.copytree(FRAUD, d)
    t = json.load(open(d / "theme.json")); change(t); json.dump(t, open(d / "theme.json", "w"))
    return str(d)


@pytest.mark.parametrize("change, message", [
    (lambda t: t.update(colour="red"), "colour: Extra inputs are not permitted"),
    (lambda t: t["settings"].update(answer_seconds=120), "settings.answer_seconds: Input should be less than or equal to 99"),
    (lambda t: t.update(family_names=t["family_names"][:7]), "family_names: List should have at least 8 items"),
    (lambda t: t.update(screens={"studoi": "screens/studio.png"}), "unknown screen(s): studoi"),
    (lambda t: t.update(tiles={"font": "x.png"}), "unknown tile sheet(s): font"),
    (lambda t: t.update(music={"theme": "C4"}), "keys are numbers"),
    (lambda t: t.update(questions={"main": [{"q": "X", "answers": []}]}), "questions.Questions.main.0.answers: List should have at least 1 item"),
])
def test_a_mistake_is_named_with_its_place(tmp_path, capsys, change, message):
    with pytest.raises(SystemExit) as e:
        G.read_theme(broken(tmp_path, change))
    assert message in str(e.value)


def families(n, size=5):
    """n families of `size` portraits, all the Fraud theme's left picture, in place of its contestants"""
    return lambda t: (t.pop("contestants"), t.get("credits", {}).pop("family-right.png", None),
                      t.update(families=[["family-left.png"] * size] * n))


@pytest.mark.parametrize("n", [1, 4])
def test_one_to_four_families_of_five_portraits_are_accepted(tmp_path, n):
    theme = G.read_theme(broken(tmp_path, families(n)))
    assert len(theme["families"]) == n and all(len(f) == 5 for f in theme["families"])


@pytest.mark.parametrize("change, message", [
    (families(1, size=4), "families.0: List should have at least 5 items"),
    (families(5), "families: List should have at most 4 items"),
    (lambda t: t.update(families=[["family-left.png"] * 5]), "families already draws the contestants; drop contestants"),
    (lambda t: (families(1)(t), t["families"][0].__setitem__(4, "absent.png")), "absent.png: file not found"),
    (lambda t: (families(1)(t), t.update(tiles={"lineup_3": "family-left.png"})), "tiles.lineup_3 is drawn by family 1 of the theme"),
])
def test_a_family_mistake_is_named(tmp_path, change, message):
    with pytest.raises(SystemExit) as e:
        G.read_theme(broken(tmp_path, change))
    assert message in str(e.value)


def test_a_missing_file_is_named(tmp_path):
    with pytest.raises(SystemExit, match="logoo.png: file not found"):
        G.read_theme(broken(tmp_path, lambda t: t.update(logo="logoo.png")))


def test_a_named_json_file_is_loaded_and_checked(tmp_path):
    d = broken(tmp_path, lambda t: t.update(texts="texts.json"))
    json.dump({"0x04c8a": "BONJOUR"}, open(os.path.join(d, "texts.json"), "w"))
    assert G.read_theme(d)["texts"] == {"0x04c8a": "BONJOUR"}
    json.dump({"0x04c8a": 3}, open(os.path.join(d, "texts.json"), "w"))
    with pytest.raises(SystemExit, match="texts.json: 0x04c8a: Input should be a valid string"):
        G.read_theme(d)
