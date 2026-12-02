"""Question banks: the bank format, the theme's language, and how a theme picks and merges banks."""
import glob, json, os

import pytest

import familyfraud as G
import ffcodec as F

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SIX = [["RAT", 30], ["CHAT", 25], ["CHIEN", 15], ["RENARD", 10], ["SOURIS", 10], ["CORBEAU", 10]]


def bank(**over):
    b = {"language": "fr", "title": "Essai", "authors": ["Tristan"], "source": "inventé",
         "main": [{"q": "CITEZ UN FRUIT", "answers": [["BANANE/BANANES", 40], ["POMME", 30]]}],
         "fast_money": [{"q": "CITEZ UN ANIMAL", "answers": SIX}]}
    b.update(over)
    return b


def write(tmp_path, name, data):
    path = tmp_path / name; path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False)); return str(path)


def refused(tmp_path, data, message):
    with pytest.raises(SystemExit) as e:
        G.read_bank(write(tmp_path, "b.json", data))
    assert message in str(e.value) and "b.json" in str(e.value)


# ---------------------------------------------------------------- the bank format
def test_a_complete_bank_is_accepted(tmp_path):
    b = G.read_bank(write(tmp_path, "b.json", bank()))
    assert b["title"] == "Essai" and len(b["main"]) == 1 and len(b["fast_money"]) == 1


@pytest.mark.parametrize("data, message", [
    (bank(theme="x"), "theme : clé inconnue"),
    (bank(main=[{"q": "CITEZ", "answers": [["A", 1]], "keep_case": True}]), "main.0.keep_case : clé inconnue"),
    (bank(main=None, fast_money=None), "de main, de fast_money, ou des deux"),
    (bank(authors=[]), "authors : au moins 1 élément(s)"),
    (bank(source="sondé"), "source : doit être 'sondage' ou 'inventé'"),
    (bank(language="de"), "language : doit être 'fr' ou 'en'"),
])
def test_a_bank_with_a_wrong_key_or_value_is_refused(tmp_path, data, message):
    refused(tmp_path, data, message)


def test_fast_money_needs_six_answers(tmp_path):
    refused(tmp_path, bank(fast_money=[{"q": "CITEZ UN ANIMAL", "answers": SIX[:5]}]),
            "fast_money 1 « CITEZ UN ANIMAL » : 5 réponses, 6 au moins")


@pytest.mark.parametrize("q, answer, message", [
    ("CITEZ UN PLAT ESPAGNOL Ñ", "PAELLA", "main 1 « CITEZ UN PLAT ESPAGNOL Ñ » : le jeu ne sait pas afficher Ñ"),
    ("CITEZ UN FRUIT (EXOTIQUE)", "MANGUE", "le jeu ne sait pas afficher ("),
    ("CITEZ UN FRUIT", "L'ANANAS", "réponse « L'ANANAS » : seuls les lettres, les chiffres, les espaces et / se tapent"),
])
def test_characters_the_game_cannot_show_or_type_are_refused(tmp_path, q, answer, message):
    refused(tmp_path, bank(main=[{"q": q, "answers": [[answer, 10]]}], fast_money=None), message)


def test_an_english_bank_has_no_accents_but_may_use_punctuation(tmp_path):
    ok = bank(language="en", main=[{"q": "NAME A FRUIT (ANY)", "answers": [["BANANA", 40]]}], fast_money=None)
    assert G.read_bank(write(tmp_path, "b.json", ok))["language"] == "en"
    refused(tmp_path, bank(language="en", main=[{"q": "NAME A CAFÉ DRINK", "answers": [["LATTE", 40]]}], fast_money=None),
            "le jeu ne sait pas afficher É")


def test_lower_case_and_accents_in_answers_are_written_as_capitals():
    q = {"q": "CITEZ UN FRUIT", "answers": [["Banane/bananes", 40], ["Fraisé", 10]]}
    assert G.question_text(q) == "CITEZ UN FRUIT%40@BANANE\\BANANES%10@FRAISE"


# ---------------------------------------------------------------- the theme's language
def theme_dir(tmp_path, **theme):
    d = tmp_path / "theme"; d.mkdir(exist_ok=True)
    (d / "theme.json").write_text(json.dumps(theme, ensure_ascii=False)); return str(d)


def test_a_theme_without_language_is_french(tmp_path):
    assert G.read_theme(theme_dir(tmp_path, name="x"))["language"] == "fr"


def test_an_unknown_language_is_refused(tmp_path):
    with pytest.raises(SystemExit, match="language : doit être 'fr' ou 'en'"):
        G.read_theme(theme_dir(tmp_path, language="de"))


def test_an_english_question_keeps_its_punctuation_and_draws_no_accent():
    q = {"q": "NAME A FRUIT (ANY)", "answers": [["BANANA", 40]]}
    assert G.question_text(q, "en") == "NAME A FRUIT (ANY)%40@BANANA"
    with pytest.raises(AssertionError, match="pas de lettre accentuée en anglais"):
        G.question_text({"q": "NAME A CAFÉ", "answers": [["X", 1]]}, "en")


def test_a_bank_in_another_language_than_the_theme_is_refused(tmp_path):
    b = write(tmp_path, "banks/en/x.json", bank(language="en", main=[{"q": "NAME A FRUIT", "answers": [["APPLE", 1]]}], fast_money=None))
    with pytest.raises(SystemExit, match="la banque est en en, le thème en fr"):
        G.read_theme(theme_dir(tmp_path, questions={"banks": [b]}))


# ---------------------------------------------------------------- picking and merging banks
def main(*qs):
    return [{"q": q, "answers": [["A", 1]]} for q in qs]


def test_banks_are_merged_in_order_without_repeats(tmp_path):
    a = write(tmp_path, "a.json", bank(main=main("UN", "DEUX", "TROIS"), fast_money=None))
    b = write(tmp_path, "b.json", bank(main=main("deux", "QUATRE"), fast_money=[{"q": "CINQ", "answers": SIX}]))
    q = G.read_theme(theme_dir(tmp_path, questions={"banks": [a, b]}))["questions"]
    assert [x["q"] for x in q["main"]] == ["UN", "DEUX", "TROIS", "QUATRE"]
    assert [x["q"] for x in q["fast_money"]] == ["CINQ"]
    assert q["from_banks"] == ["a.json: 3 + 0", "b.json: 1 + 1"] and q["repeats"] == 1   # questions kept, after repeats


def test_merged_series_are_cut_to_the_game_slots(tmp_path):
    many = write(tmp_path, "m.json", bank(main=main(*("Q%d" % i for i in range(F.N_A + 10))),
                                          fast_money=[{"q": "F%d" % i, "answers": SIX} for i in range(F.N_B + 3)]))
    q = G.read_theme(theme_dir(tmp_path, questions={"banks": [many]}))["questions"]
    assert len(q["main"]) == F.N_A and len(q["fast_money"]) == F.N_B


def test_without_fast_money_the_main_series_is_reused(tmp_path):
    a = write(tmp_path, "a.json", bank(fast_money=None))
    q = G.read_theme(theme_dir(tmp_path, questions={"banks": [a]}))["questions"]
    assert "fast_money" not in q


def test_a_missing_bank_is_named(tmp_path):
    with pytest.raises(SystemExit, match="banks/fr/absente.json : banque introuvable"):
        G.read_theme(theme_dir(tmp_path, questions={"banks": ["banks/fr/absente.json"]}))


def test_a_bank_path_is_found_beside_the_theme_then_in_the_repository(tmp_path):
    d = theme_dir(tmp_path, questions={"banks": ["local.json", "banks/fr/family-fraud.json"]})
    write(tmp_path, "theme/local.json", bank(main=main("ICI"), fast_money=None))
    q = G.read_theme(d)["questions"]
    assert q["main"][0]["q"] == "ICI" and len(q["main"]) > 1


def test_a_faulty_bank_named_by_a_theme_is_reported_with_its_file(tmp_path):
    b = write(tmp_path, "bad.json", bank(fast_money=[{"q": "X", "answers": SIX[:2]}]))
    with pytest.raises(SystemExit, match="bad.json : fast_money 1 « X » : 2 réponses, 6 au moins"):
        G.read_theme(theme_dir(tmp_path, questions={"banks": [b]}))


# ---------------------------------------------------------------- checking without the ROM
def test_check_takes_a_bank_or_a_theme(tmp_path, capsys):
    G.check(write(tmp_path, "b.json", bank()))
    G.check(theme_dir(tmp_path, name="x"))
    out = capsys.readouterr().out
    assert "b.json : banque correcte" in out and "theme : thème correct" in out


@pytest.mark.parametrize("path", sorted(glob.glob(os.path.join(ROOT, "banks", "**", "*.json"), recursive=True)))
def test_every_bank_in_the_repository_is_valid(path):
    b = G.read_bank(path)
    assert os.path.basename(os.path.dirname(path)) == b["language"], "a bank lives in banks/<its language>/"


def test_the_bank_schema_is_derived_from_the_model():
    assert json.load(open(os.path.join(ROOT, "bank.schema.json"))) == G.Bank.model_json_schema(by_alias=True)
