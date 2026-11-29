"""Family colours drawn from the family name: the Python twin, and the code added to the game."""
import pytest

import familyfraud as G


def test_the_same_name_gives_the_same_colours():
    assert G.family_colours("DUPONT") == G.family_colours("DUPONT")


def test_different_names_give_different_colours():
    names = ["DUPONT", "MARTIN", "LEROY", "MOREAU", "PETIT", "ROUX", "FAURE", "GIRARD", "QXZJ", "ROMEO", "A", "Y"]
    assert len({tuple(sorted(G.family_colours(n).items())) for n in names}) == len(names)


def test_only_the_skin_and_hair_slots_change():
    assert sorted(G.family_colours("DUPONT")) == list(G.SKIN) + list(G.HAIR)


def channels(c):
    return c & 31, c >> 5 & 31, c >> 10 & 31


@pytest.mark.parametrize("name", ["DUPONT", "QXZJ", "ROMEO", "A", "ZZZZZZZZZZZZ"])
def test_each_ramp_goes_from_dark_to_light_and_the_lightest_is_not_dark(name):
    colours = G.family_colours(name)
    for part in (G.SKIN, G.HAIR):
        ramp = [channels(colours[i]) for i in part]
        assert all(all(a <= b for a, b in zip(lo, hi)) for lo, hi in zip(ramp, ramp[1:]))
        assert min(ramp[-1]) >= 8


def test_the_name_stops_at_the_end_marker_and_at_twelve_letters():
    assert G.family_colours("AB") == G.family_colours("AB\0CD")
    assert G.family_colours("ABCDEFGHIJKL") == G.family_colours("ABCDEFGHIJKLMN")


def test_the_game_code_is_its_twin_in_size_and_place():
    code = G.family_colour_code()
    assert G.FAMILY_CODE + len(code) <= 0x10000 and G.FAMILY_CODE >= G.PATCH_AREA + 0x40
    assert bytes([0x28, 0xA9, 0x00, 0x8F, 0x00, 0x43, 0x00, 0x6B]) in code        # plp, the replaced instruction, rtl


def test_with_two_players_row_4_takes_family_2_unless_the_theme_draws_contestants():
    family_2_into_row_4 = bytes([0xA2, 0x0D, 0x00, 0xA9, 0x80, 0x00])     # ldx #13 ; lda #$80
    assert family_2_into_row_4 in G.family_colour_code() and family_2_into_row_4 not in G.family_colour_code(row4=False)
    assert G.FAMILY_CODE + len(G.family_colour_code()) <= 0x10000


def hook_rom():
    rom = bytearray(0x80000)
    rom[G.COLOUR_HOOK:G.COLOUR_HOOK + 5] = bytes.fromhex("a9008d0043")
    rom[G.PATCH_AREA:0x10000] = b"\xff" * (0x10000 - G.PATCH_AREA)
    return rom


def test_patch_family_colours_hooks_the_colour_transfer():
    orig = bytes(hook_rom()); rom = bytearray(orig)
    G.patch_family_colours(rom, orig)
    assert rom[G.COLOUR_HOOK:G.COLOUR_HOOK + 5] == bytes([0x22, G.FAMILY_CODE & 0xFF, G.FAMILY_CODE >> 8, 0x01, 0xEA])
    code = G.family_colour_code()
    assert rom[G.FAMILY_CODE:G.FAMILY_CODE + len(code)] == code
    rom = bytearray(orig); G.patch_family_colours(rom, orig, row4=False)
    assert rom[G.FAMILY_CODE:G.FAMILY_CODE + len(code) - 1] != code[:-1]


def test_patch_family_colours_refuses_an_unexpected_game():
    orig = bytes(0x80000)
    with pytest.raises(AssertionError, match="colour transfer not where expected"):
        G.patch_family_colours(bytearray(orig), orig)


def test_the_setting_is_off_by_default_and_checked(tmp_path):
    from test_generator import fake_game
    import json
    game = fake_game(str(tmp_path / "game.sfc"))
    d = tmp_path / "t"; d.mkdir()
    (d / "theme.json").write_text(json.dumps({"name": "x"}))
    G.build(str(d), game, str(tmp_path / "plain.sfc"))
    assert open(tmp_path / "plain.sfc", "rb").read()[G.COLOUR_HOOK:G.COLOUR_HOOK + 5] != bytes([0x22, 0x40, 0xEE, 0x01, 0xEA])
    (d / "theme.json").write_text(json.dumps({"name": "x", "settings": {"family_colours": "random"}}))
    with pytest.raises(SystemExit, match="family_colours: Input should be 'name'"):
        G.read_theme(str(d))


@pytest.mark.parametrize("n, row4", [(1, True), (2, False)])
def test_a_theme_family_at_select_position_1_keeps_its_row_4_out_of_the_name_colours(tmp_path, monkeypatch, n, row4):
    from test_generator import fake_game
    import json
    game = fake_game(str(tmp_path / "game.sfc")); calls = {}
    monkeypatch.setattr(G, "patch_families", lambda rom, orig, families: calls.update(families=families))
    monkeypatch.setattr(G, "patch_family_colours", lambda rom, orig, row4=True: calls.update(row4=row4))
    d = tmp_path / "t"; d.mkdir(); G.write_png(str(d / "p.png"), 1, 1, [(255, 0, 0, 255)])
    (d / "theme.json").write_text(json.dumps({"name": "x", "settings": {"family_colours": "name"}, "families": [["p.png"] * 5] * n}))
    G.build(str(d), game, str(tmp_path / "out.sfc"))
    assert calls["row4"] is row4 and len(calls["families"]) == n and calls["families"][0][0] == str(d / "p.png")


def test_portraits_that_do_not_fit_stop_the_build_on_one_line(tmp_path, monkeypatch):
    from test_generator import fake_game
    import json
    game = fake_game(str(tmp_path / "game.sfc"))
    def too_big(rom, orig, families): raise AssertionError("family 2: portraits too detailed (9 bytes, room for 8); simplify them")
    monkeypatch.setattr(G, "patch_families", too_big)
    d = tmp_path / "t"; d.mkdir(); G.write_png(str(d / "p.png"), 1, 1, [(255, 0, 0, 255)])
    (d / "theme.json").write_text(json.dumps({"name": "x", "families": [["p.png"] * 5] * 2}))
    with pytest.raises(SystemExit, match="families: family 2: portraits too detailed"):
        G.build(str(d), game, str(tmp_path / "out.sfc"))
    assert not (tmp_path / "out.sfc").exists()


def test_look_draws_the_line_up_in_the_name_colours(tmp_path, capsys):
    from test_generator import fake_game
    game = fake_game(str(tmp_path / "game.sfc"))
    G.look("dupont", game, str(tmp_path / "look.png"))
    w, h, px = G.read_png(str(tmp_path / "look.png"))
    assert w == 128 and "the DUPONT family" in capsys.readouterr().out
