"""A theme's optional credits, and the budgets check measures without the ROM."""
import json, struct

import pytest

import familyfraud as G
import ffsound as S

NAMES = ["DUPONT", "MARTIN", "LEROY", "MOREAU", "PETIT", "ROUX", "FAURE", "GIRARD"]


def theme(tmp_path, files=(), **keys):
    d = tmp_path / "t"; d.mkdir(exist_ok=True)
    for f in files:
        (d / f).parent.mkdir(parents=True, exist_ok=True)
        G.write_png(str(d / f), 4, 4, [(255, 0, 0, 255)] * 16)
    (d / "theme.json").write_text(json.dumps(dict(name="t", **keys), ensure_ascii=False))
    return str(d)


CREDIT = {"author": "Tristan", "licence": "CC-BY-SA-4.0", "source": "dessiné pour Family Fraud", "made": "personne"}


def test_a_file_without_a_credit_is_accepted(tmp_path):
    G.read_theme(theme(tmp_path, ["logo.png"], logo="logo.png"))


def test_a_credited_file_is_accepted(tmp_path):
    t = G.read_theme(theme(tmp_path, ["logo.png"], logo="logo.png", credits={"logo.png": CREDIT}))
    assert t["credits"]["logo.png"]["made"] == "personne"


def test_a_credit_for_no_file_is_refused(tmp_path):
    with pytest.raises(SystemExit, match="credits : ancien.png : aucun fichier du thème ne porte ce nom"):
        G.read_theme(theme(tmp_path, ["logo.png"], logo="logo.png", credits={"ancien.png": CREDIT}))


def test_a_model_made_file_names_its_model(tmp_path):
    bad = dict(CREDIT, made="modèle", source="")
    with pytest.raises(SystemExit, match="credits.logo.png : .*nommez le modèle dans source"):
        G.read_theme(theme(tmp_path, ["logo.png"], logo="logo.png", credits={"logo.png": bad}))


def test_an_unknown_way_of_making_is_refused(tmp_path):
    with pytest.raises(SystemExit, match="credits.logo.png.made"):
        G.read_theme(theme(tmp_path, ["logo.png"], logo="logo.png", credits={"logo.png": dict(CREDIT, made="volé")}))


def test_family_names_over_49_letters_are_refused(tmp_path):
    long = ["DUPONTELLE", "MARTINEZ", "LEROYALE", "MOREAU", "PETIT", "ROUX", "FAURE", "GIRARD"]   # 52 letters
    with pytest.raises(SystemExit, match="family_names : 52 lettres en tout, 3 de plus que les 49 que le jeu peut tenir"):
        G.read_theme(theme(tmp_path, family_names=long))
    G.read_theme(theme(tmp_path, family_names=NAMES))


def test_an_unreadable_midi_is_refused(tmp_path):
    d = theme(tmp_path, music={"13": "tune.mid"})
    (tmp_path / "t" / "tune.mid").write_bytes(b"not a midi file")
    with pytest.raises(SystemExit, match="tune.mid : pas un fichier MIDI que le générateur sait lire"):
        G.read_theme(d)


def wav(path, n):
    data = struct.pack("<%dh" % n, *([0] * n))
    path.write_bytes(b"RIFF" + struct.pack("<I", 36 + len(data)) + b"WAVEfmt " + struct.pack("<IHHIIHH", 16, 1, 1, 32000, 64000, 2, 16)
                     + b"data" + struct.pack("<I", len(data)) + data)


def test_sounds_longer_than_the_whole_sample_area_are_refused(tmp_path):
    d = theme(tmp_path, sounds={"3": "big.wav"})
    room = S.AREA_END - S.BASE
    wav(tmp_path / "t" / "big.wav", (room // 9 + 1) * 16)
    with pytest.raises(SystemExit, match="sounds : .* octets une fois encodés, plus que les %d que le jeu réserve" % room):
        G.read_theme(d)
    wav(tmp_path / "t" / "big.wav", 1600)
    G.read_theme(d)
