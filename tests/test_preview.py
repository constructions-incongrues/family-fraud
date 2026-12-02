"""The theme preview: what the game will do to a theme's pictures, without the ROM and with it."""
import json, os, subprocess

import pytest

import familyfraud as G
from test_generator import fake_game


def picture(path, w, h, colour=(200, 40, 40, 255)):
    G.write_png(str(path), w, h, [colour if (x + y) % 3 else (20, 20, 200, 255) for y in range(h) for x in range(w)])
    return str(path)


def theme(tmp_path, **keys):
    d = tmp_path / "t"; d.mkdir(exist_ok=True)
    (d / "theme.json").write_text(json.dumps(dict(name="t", **keys)))
    return str(d)


def test_a_contestant_is_shown_as_the_build_will_draw_it(tmp_path):
    (tmp_path / "t").mkdir()
    picture(tmp_path / "t" / "left.png", 64, 128)
    d = theme(tmp_path, contestants=["left.png"])
    G.preview(d, str(tmp_path / "out"))
    w, h, px = G.read_png(str(tmp_path / "out" / "contestant-1.png"))
    assert (w, h) == (32 * G.PREVIEW_SCALE, 64 * G.PREVIEW_SCALE)
    pal, idx = G.quantize(G.picture_rgb(os.path.join(d, "left.png"), 32, 64))
    up = lambda v: v << 3 | v >> 2
    for y in range(64):
        for x in range(32):
            got = px[(y * G.PREVIEW_SCALE) * w + x * G.PREVIEW_SCALE]
            want = (0, 0, 0, 0) if not idx[y][x] else tuple(up(v) for v in pal[idx[y][x] - 1]) + (255,)
            assert got == want


def test_a_family_is_shown_as_the_build_will_draw_it(tmp_path):
    (tmp_path / "t").mkdir()
    names = [picture(tmp_path / "t" / ("p%d.png" % i), 40, 80, colour=(40 * i, 200, 40, 255)) for i in range(5)]
    d = theme(tmp_path, families=[[os.path.basename(n) for n in names]] * 2)
    G.preview(d, str(tmp_path / "out"))
    assert sorted(os.listdir(tmp_path / "out")) == ["family-1-face-off.png", "family-1-line-up.png",
                                                    "family-2-face-off.png", "family-2-line-up.png"]
    pal, pix = G.family_pictures(names)
    up = lambda v: v << 3 | v >> 2
    for name, rows in (("family-2-face-off.png", [4] * 5), ("family-2-line-up.png", [min(h, 3) for h in G.LINEUP_HEIGHTS[1]])):
        w, h, px = G.read_png(str(tmp_path / "out" / name))
        assert (w, h) == (5 * 32 * G.PREVIEW_SCALE, 64 * G.PREVIEW_SCALE)
        for p in range(5):
            for y in range(64):
                for x in range(32):
                    got = px[(y * G.PREVIEW_SCALE) * w + (p * 32 + x) * G.PREVIEW_SCALE]
                    v = pix[p][y][x] if y < 16 * rows[p] else 0
                    assert got == ((0, 0, 0, 0) if not v else tuple(up(c) for c in pal[v - 1]) + (255,))


def test_logo_and_sign_from_pictures_and_from_character_grids(tmp_path):
    (tmp_path / "t").mkdir()
    picture(tmp_path / "t" / "logo.png", 200, 100)
    (tmp_path / "t" / "sign.txt").write_text("\n".join(["#" * 32] * 4 + ["." * 32] * 4))
    d = theme(tmp_path, logo="logo.png", sign="sign.txt")
    G.preview(d, str(tmp_path / "out"))
    assert G.read_png(str(tmp_path / "out" / "logo.png"))[:2] == (119 * G.PREVIEW_SCALE, 66 * G.PREVIEW_SCALE)
    w, h, px = G.read_png(str(tmp_path / "out" / "sign.png"))
    assert (w, h) == (32 * G.PREVIEW_SCALE, 8 * G.PREVIEW_SCALE)
    assert px[0][:3] == G.PREVIEW_INKS["#"] and px[-1][3] == 0
    w, h, px = G.read_png(str(tmp_path / "out" / "logo.png"))
    assert G.LOGO_INKS["#"] in {p[:3] for p in px}       # dark pixels drawn as the coin face


def test_a_theme_without_pictures_previews_nothing(tmp_path, capsys):
    d = theme(tmp_path)
    G.preview(d, str(tmp_path / "out"))
    assert "rien à prévisualiser" in capsys.readouterr().out
    assert not os.path.exists(tmp_path / "out") or not os.listdir(tmp_path / "out")


def test_with_the_rom_screens_and_the_family_look_are_added(tmp_path):
    game = fake_game(str(tmp_path / "game.sfc"))
    (tmp_path / "t" / "screens").mkdir(parents=True)
    G.extract_screen(open(game, "rb").read(), "studio", str(tmp_path / "t" / "screens" / "studio.png"))
    d = theme(tmp_path, screens={"studio": "screens/studio.png"}, settings={"family_colours": "name"},
              family_names=["DUPONT", "MARTIN", "LEROY", "MOREAU", "PETIT", "ROUX", "FAURE", "GIRARD"])
    G.preview(d, str(tmp_path / "out"), game)
    assert sorted(os.listdir(tmp_path / "out")) == ["family-DUPONT.png", "screen-studio.png"]


def test_with_the_rom_a_folder_tracked_by_git_is_refused(tmp_path):
    game = fake_game(str(tmp_path / "game.sfc"))
    repo = tmp_path / "repo"; repo.mkdir()
    subprocess.run(["git", "init", "-q", str(repo)], check=True)
    d = theme(tmp_path, settings={"family_colours": "name"})
    with pytest.raises(SystemExit, match="suivi par git"):
        G.preview(d, str(repo / "out"), game)
    (repo / ".gitignore").write_text("out/\n")
    G.preview(d, str(repo / "out"), game)
    assert os.listdir(repo / "out") == ["family-FAMILLE.png"]
