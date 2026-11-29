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
