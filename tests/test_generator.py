"""The generator's patchers, each on a ROM-sized buffer that holds only what that patcher reads."""
import os, struct, zlib

import pytest

import familyfraud as G
import ffcodec as F
import ffmusic as M
import ffpack as K
import ffsound as S
from test_ffcodec import fake_rom
from test_ffpack import TILES, header
from test_ffsound import tone, two_samples

QUESTIONS = [{"q": "CITEZ UN ANIMAL QUI FOUILLE", "answers": [["RAT", 40], ["CHAT/MATOU", 30]]},
             {"q": "CITEZ UN FROMAGE QUI SENT", "answers": [["MUNSTER", 45], ["BRIE", 25]]},
             {"q": "CITEZ UNE EXCUSE À L'ÉCOLE", "answers": [["TRAIN", 50], ["RÉVEIL", 30]]}]


# ---------------------------------------------------------------- questions
def test_question_text_maps_accents_and_question_dict_reads_it_back():
    text = G.question_text(QUESTIONS[2])
    assert text == "CITEZ UNE EXCUSE + L'#COLE%50@TRAIN%30@REVEIL"
    assert G.question_dict(text) == {"q": "CITEZ UNE EXCUSE À L'ÉCOLE", "answers": [["TRAIN", 50], ["REVEIL", 30]]}


def test_keep_case_keeps_lower_case_letters():
    q = {"q": "CITEZ", "answers": [["sWIMMING POOL", 5]], "keep_case": True}
    assert G.question_text(q) == "CITEZ%5@sWIMMING POOL"
    assert G.question_text(dict(q, keep_case=False)) == "CITEZ%5@SWIMMING POOL"
    assert G.question_dict(G.question_text(q))["keep_case"]


def question_rom():
    """an original whose every slot points at one entry, with the last slot of each series far down its area,
    so a rebuilt series has room"""
    texts = [G.question_text(q) for q in QUESTIONS]
    rom = fake_rom(texts); filler = F.encode(rom, texts[0])
    for at in (0x40000, 0x4F000, 0x28000, 0x30000, 0x37000):
        rom[at:at + len(filler)] = filler
    for i in range(F.N_A): struct.pack_into("<H", rom, F.TAB_A + 2 * i, 0x8000)
    struct.pack_into("<H", rom, F.TAB_A + 2 * (F.N_A - 1), 0xF000)
    struct.pack_into("<3H", rom, F.BANK_THR, F.N_A - 1, 0xFFFF, 0xFFFF)    # the last slot sits in bank 9
    rom[G.B_THR - 1:G.B_THR + 2] = b"\xc9\xe6\x01"
    for i in range(F.N_B): struct.pack_into("<H", rom, F.TAB_B + 2 * i, 0x8000)
    struct.pack_into("<H", rom, F.TAB_B + 2 * (F.N_B - 1), 0xF000)
    return bytes(rom)


@pytest.mark.parametrize("series", ["A", "B"])
def test_patch_questions_lays_out_and_repeats_the_questions(series):
    orig = question_rom(); rom = bytearray(orig)
    G.patch_questions(rom, orig, QUESTIONS, series)
    n = G.SERIES[series][1]
    got = [F.decode(rom, F.entry_offset(rom, series, i))[0] for i in range(n)]
    assert got[:3] == [G.question_text(q) for q in QUESTIONS]
    assert set(got) == set(got[:3])


def test_extract_questions_reads_both_series():
    orig = question_rom(); rom = bytearray(orig)
    G.patch_questions(rom, orig, QUESTIONS, "A"); G.patch_questions(rom, orig, QUESTIONS[:1], "B")
    out = G.extract_questions(bytes(rom))
    assert out["main"][1] == QUESTIONS[1] and out["fast_money"][0] == QUESTIONS[0]


def test_patch_questions_refuses_too_many():
    orig = question_rom()
    with pytest.raises(AssertionError, match="trop de questions"):
        G.patch_questions(bytearray(orig), orig, [{"q": "CITEZ UN ANIMAL QUI FOUILLE " * 4, "answers": [["RAT", 40]] * 8}] * F.N_A, "A")


def test_fit_token_table_keeps_the_games_table_when_it_can():
    orig = question_rom(); rom = bytearray(orig)
    assert G.fit_token_table(rom, orig, [G.question_text(QUESTIONS[0])]) is False and rom == bytearray(orig)
    assert G.fit_token_table(rom, orig, ["KAYAK%1@KAYAK"]) is True and rom != bytearray(orig)


def test_accented_capitals_are_drawn_from_their_plain_letter():
    rom = bytearray(0x80000)
    for ch in "EACIOU":                                    # a solid 2bpp glyph, ink 3
        at = G.FONT_GAME + (ord(ch) - 0x20) * 16; rom[at:at + 16] = b"\xff" * 16
    G.patch_accent_glyphs(rom)
    e_acute = rom[G.FONT_GAME + (ord("#") - 0x20) * 16:][:16]
    assert e_acute[0] == 0x80 >> 5 and e_acute[2] == 0x80 >> 4 and e_acute[4:] == b"\xff" * 12
    c_cedilla = rom[G.FONT_GAME + (ord("/") - 0x20) * 16:][:16]
    assert c_cedilla[:12] == b"\xff" * 12 and c_cedilla[12] == 0x80 >> 4


# ---------------------------------------------------------------- names, texts, sign
NAMES = ["DUPONT", "MARTIN", "LEROY", "MOREAU", "PETIT", "ROUX", "FAURE", "GIRARD"]


def test_patch_names_then_extract_names():
    rom = bytearray(0x80000)
    G.patch_names(rom, [n.capitalize() for n in NAMES[:-1]] + ["Gérard"])
    assert G.extract_names(rom) == NAMES[:-1] + ["GERARD"]


@pytest.mark.parametrize("names, message", [(NAMES[:7], "huit noms"), (["ABCDEFGHIJ"] * 8, "trop longs ensemble"),
                                            (NAMES[:7] + ["O'HARA"], "lettres seulement")])
def test_patch_names_refuses(names, message):
    with pytest.raises(AssertionError, match=message):
        G.patch_names(bytearray(0x80000), names)


def text_rom():
    rom = bytearray(0x80000); rom[0x1000:0x1012] = b"PRESS START BUTTON"
    rom[G.NAMES:G.NAMES + 7] = b"CURRANS"                 # inside the names: not an interface text
    return bytes(rom)


def test_find_texts_and_patch_texts():
    orig = text_rom()
    assert G.find_texts(orig) == {0x1000: "PRESS START BUTTON"}
    rom = bytearray(orig); G.patch_texts(rom, orig, {"0x01000": "appuyez"})
    assert rom[0x1000:0x1012] == b"APPUYEZ" + b" " * 11


@pytest.mark.parametrize("texts, message", [({"0x01000": "X" * 19}, "trop long"), ({"0x02000": "AB"}, "pas de texte"),
                                            ({"0x01000": "ÉCOLE"}, "caractères que le jeu ne connaît pas")])
def test_patch_texts_refuses(texts, message):
    with pytest.raises(AssertionError, match=message):
        G.patch_texts(bytearray(text_rom()), text_rom(), texts)


def test_patch_sign_writes_four_tiles():
    rom = bytearray(0x80000)
    G.patch_sign(rom, ["#" * 8 + "." * 16 + "+" * 8] * 8)
    first, last = G.tile4(rom, G.SIGN), G.tile4(rom, G.SIGN + 96)
    assert first[0][0] == G.SIGN_COLOURS["#"] and last[7][7] == G.SIGN_COLOURS["+"]
    with pytest.raises(AssertionError, match="32x8"):
        G.patch_sign(rom, ["#" * 31] * 8)


# ---------------------------------------------------------------- settings, instruments, colours
def settings_rom():
    rom = bytearray(0x80000)
    for at in G.TIMER_SITES: rom[at - 1:at + 1] = b"\xa9\x2e"
    rom[G.BOOT_CALL:G.BOOT_CALL + 4] = b"\x22\x49\x81\x00"; rom[G.PATCH_AREA:G.PATCH_AREA + 64] = b"\xff" * 64
    return bytes(rom)


def test_patch_settings_sets_the_clock_and_the_starting_options():
    orig = settings_rom(); rom = bytearray(orig)
    G.patch_settings(rom, orig, {"answer_seconds": 20, "timer": False, "main_theme": True})
    assert all(rom[at] == 21 for at in G.TIMER_SITES)
    assert rom[G.BOOT_CALL:G.BOOT_CALL + 4] == bytes([0x22, 0x00, 0xEE, 0x01])
    code = rom[G.PATCH_AREA:G.PATCH_AREA + 29]
    assert code[:4] == b"\x22\x49\x81\x00" and code[7 + 5 * 2:7 + 5 * 2 + 2] == b"\xa9\x01" and code[-2:] == b"\x28\x6b"


def test_patch_settings_with_every_option_on_adds_no_code():
    orig = settings_rom(); rom = bytearray(orig)
    G.patch_settings(rom, orig, {"timer": True})
    assert rom == bytearray(orig)


@pytest.mark.parametrize("settings, orig, message", [
    ({"colour": 1}, settings_rom(), "réglages inconnus"),
    ({"answer_seconds": 0}, settings_rom(), "de 1 à 99"),
    ({"answer_seconds": 20}, bytes(0x80000), "timer code"),
    ({"timer": False}, bytes(0x80000), "start-up code"),
])
def test_patch_settings_refuses(settings, orig, message):
    with pytest.raises(AssertionError, match=message):
        G.patch_settings(bytearray(orig), orig, settings)


def test_patch_instruments_writes_58_records():
    rom = bytearray(0x80000); records = [[i] + [0] * 7 for i in range(S.N_INSTRUMENTS)]
    G.patch_instruments(rom, records)
    assert rom[S.INSTRUMENTS + 8 * 57] == 57


def test_palettes_round_trip():
    orig = bytearray(0x80000)
    for rows in G.PALETTES.values():
        for k, off in enumerate(rows):
            if off: struct.pack_into("<16H", orig, off, *[(off + k + i) & 0x7FFF for i in range(16)])
    pal = G.extract_palettes(orig)
    assert pal["question_bg"][0] is None and pal["title_bg"][0][0].startswith("#")
    rom = bytearray(0x80000); G.patch_palettes(rom, pal)
    assert all(rom[off:off + 32] == orig[off:off + 32] for rows in G.PALETTES.values() for off in rows if off)
    with pytest.raises(AssertionError, match="16 couleurs"):
        G.patch_palettes(rom, {"title_bg": [["#000000"] * 15]})


# ---------------------------------------------------------------- music
def three_pitch_song(repeats=8):
    """one track playing C D E again and again: room for a replacement, and pitched enough to take a melody"""
    head = struct.pack("<HBBBBB", 14, 1, 1, 0x80, 60, 0) + bytes([100, 64, 3, 0, 0, 0, 0])
    notes = [(i * 120, 96, 48 + 2 * (i % 3)) for i in range(3 * repeats)]
    song = G.build_song(head, 1, [notes], 3 * repeats * 120)
    rom = bytearray(0x80000); rom[M.TABLE:M.TABLE + 6] = struct.pack("<HHH", 4 + len(song), 1, 4)
    rom[M.TABLE + 6:M.TABLE + 6 + len(song)] = song
    return bytes(rom), notes


def test_vlq_and_melody_voices():
    assert G.vlq(127) == b"\x7f" and G.vlq(200) == b"\x81\x48"
    voices, total, bpm = G.melody_voices("C4 D4:2 R G4:.5")
    assert voices == {None: [[(0, 96, 48), (120, 192, 50), (480, 48, 55)]]} and total == 540 and bpm is None


def test_build_song_then_song_timeline_gives_the_notes_back():
    orig, notes = three_pitch_song()
    [(s, _)] = M.songs(orig)
    tracks, total = G.song_timeline(M.parse_song(orig, s))
    assert tracks == [notes] and total == len(notes) * 120


def test_track_patterns_split_rests_at_bar_lines():
    pats = G.track_patterns([(0, 60, 48), (1000, 60, 50)], 1920)
    events = [M.parse_pattern(p, 0)[1] for p in pats]
    assert sum(ev[-1] for e in events for ev in e) == 1920
    assert all(ev[1] <= G.BAR for e in events for ev in e if ev[0] == "rest")


def test_extract_midi_then_midi_voices(tmp_path):
    orig, notes = three_pitch_song(2)
    G.extract_midi(orig, 0, str(tmp_path / "s.mid"))
    voices, end, bpm = G.midi_voices(str(tmp_path / "s.mid"))
    assert voices == {"track 0": [notes]} and end == len(notes) * 120 and round(bpm) == 120


def test_patch_music_puts_a_melody_on_the_pitched_track():
    orig, _ = three_pitch_song(); rom = bytearray(orig)
    report = G.patch_music(rom, orig, {"0": "C4 E4 G4"})
    [(s, _)] = M.songs(rom)
    assert G.song_timeline(M.parse_song(rom, s))[0] == [[(0, 96, 48), (120, 96, 52), (240, 96, 55)]]
    assert report[0].startswith("morceau 0 : 1 piste(s)")


def midi_file(path, tracks, div=96, tempo=500000):
    """tracks: [(channel, [(tick, note, length)])] -> a type-1 MIDI file with no track names"""
    def vl(v):
        out = [v & 0x7F]; v >>= 7
        while v: out.insert(0, v & 0x7F | 0x80); v >>= 7
        return bytes(out)
    chunks = [b"\x00\xff\x51\x03" + tempo.to_bytes(3, "big") + b"\x00\xff\x2f\x00"]
    for ch, notes in tracks:
        ev = sorted([(t, bytes([0x90 | ch, n, 90])) for t, n, ln in notes] + [(t + ln, bytes([0x80 | ch, n, 0])) for t, n, ln in notes])
        body, last = bytes([0x00, 0xC0 | ch, 5]), 0
        for t, data in ev: body += vl(t - last) + data; last = t
        chunks.append(body + b"\x00\xff\x2f\x00")
    open(path, "wb").write(b"MThd" + struct.pack(">IHHH", 6, 1, len(chunks), div)
                           + b"".join(b"MTrk" + struct.pack(">I", len(c)) + c for c in chunks))


def test_midi_voices_drops_drums_and_reads_tempo(tmp_path):
    midi_file(str(tmp_path / "m.mid"), [(0, [(0, 72, 48), (96, 74, 48)]), (9, [(0, 36, 10)])])
    voices, end, bpm = G.midi_voices(str(tmp_path / "m.mid"))
    assert voices == {None: [[(0, 60, 60), (120, 60, 62)]]} and bpm == 120 and end == 180


def test_patch_music_from_a_midi_file(tmp_path):
    midi_file(str(tmp_path / "m.mid"), [(0, [(0, 72, 48), (96, 76, 48), (192, 79, 48)])])
    orig, _ = three_pitch_song(); rom = bytearray(orig)
    G.patch_music(rom, orig, {"0": "m.mid"}, str(tmp_path))
    [(s, _)] = M.songs(rom); sg = M.parse_song(rom, s)
    assert [n for _, _, n in G.song_timeline(sg)[0][0]] == [60, 64, 67] and sg["tempo"] == 60


def test_patch_music_refuses_a_song_too_long():
    orig, _ = three_pitch_song(1)
    with pytest.raises(AssertionError, match="musique trop longue"):
        G.patch_music(bytearray(orig), orig, {"0": " ".join(["C4", "D4", "E4", "F4"] * 20)})


def test_midi_voices_refuses_other_files(tmp_path):
    (tmp_path / "x.mid").write_bytes(b"RIFF")
    with pytest.raises(AssertionError, match="pas un fichier MIDI"):
        G.midi_voices(str(tmp_path / "x.mid"))


# ---------------------------------------------------------------- pictures
def png(path, w, h, ctype, rows, palette=None, trns=None, depth=8):
    """rows of raw pixel bytes; row y uses filter y % 5, so every filter the reader knows is exercised"""
    n = {0: 1, 2: 3, 3: 1, 4: 2, 6: 4}[ctype]; prev = bytes(w * n); raw = b""
    for y, row in enumerate(rows):
        f = y % 5; out = bytearray()
        for i, v in enumerate(row):
            a = row[i - n] if i >= n else 0; b = prev[i]; c = prev[i - n] if i >= n else 0
            p = [0, a, b, (a + b) // 2, a if abs(b - c) <= abs(a - c) and abs(b - c) <= abs(a + b - 2 * c) else b if abs(a - c) <= abs(a + b - 2 * c) else c][f]
            out.append((v - p) & 255)
        raw += bytes([f]) + out; prev = row
    chunk = lambda k, b: struct.pack(">I", len(b)) + k + b + struct.pack(">I", zlib.crc32(k + b))
    data = chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, depth, ctype, 0, 0, 0))
    if palette: data += chunk(b"PLTE", palette)
    if trns: data += chunk(b"tRNS", trns)
    open(path, "wb").write(b"\x89PNG\r\n\x1a\n" + data + chunk(b"IDAT", zlib.compress(raw)) + chunk(b"IEND", b""))


def test_write_png_then_read_png(tmp_path):
    px = [(x * 40, y * 60, 7, 255 if x else 0) for y in range(3) for x in range(5)]
    G.write_png(str(tmp_path / "a.png"), 5, 3, px)
    assert G.read_png(str(tmp_path / "a.png")) == (5, 3, px)


@pytest.mark.parametrize("ctype, row, palette, trns, want", [
    (0, bytes([10, 200]), None, None, [(10, 10, 10, 255), (200, 200, 200, 255)]),
    (2, bytes([1, 2, 3, 250, 251, 252]), None, None, [(1, 2, 3, 255), (250, 251, 252, 255)]),
    (3, bytes([0, 1]), bytes([9, 9, 9, 200, 100, 0]), bytes([0]), [(9, 9, 9, 0), (200, 100, 0, 255)]),
    (4, bytes([50, 255, 60, 0]), None, None, [(50, 50, 50, 255), (60, 60, 60, 0)]),
])
def test_read_png_reads_every_colour_type_and_filter(tmp_path, ctype, row, palette, trns, want):
    png(str(tmp_path / "p.png"), 2, 5, ctype, [row] * 5, palette, trns)
    w, h, px = G.read_png(str(tmp_path / "p.png"))
    assert (w, h) == (2, 5) and px == want * 5


def test_read_png_refuses_what_it_cannot_read(tmp_path):
    (tmp_path / "x.png").write_bytes(b"GIF89a")
    with pytest.raises(AssertionError, match="pas un PNG"):
        G.read_png(str(tmp_path / "x.png"))
    png(str(tmp_path / "y.png"), 1, 1, 0, [b"\x00"], depth=16)
    with pytest.raises(AssertionError, match="8 bits"):
        G.read_png(str(tmp_path / "y.png"))


def test_picture_grid_uses_transparency_then_the_corner_colour(tmp_path):
    clear, black, white = (0, 0, 0, 0), (0, 0, 0, 255), (255, 255, 255, 255)
    G.write_png(str(tmp_path / "t.png"), 4, 1, [clear, black, white, clear])
    assert G.picture_grid(str(tmp_path / "t.png"), 4, 1, "#o") == [".#o."]
    red = (200, 0, 0, 255)
    G.write_png(str(tmp_path / "c.png"), 4, 1, [red, black, white, red])
    assert G.picture_grid(str(tmp_path / "c.png"), 4, 1, "#o") == [".#o."]


def test_load_grid_reads_text_and_pictures(tmp_path):
    (tmp_path / "s.txt").write_text("#.\n.#\n")
    assert G.load_grid(str(tmp_path / "s.txt"), "sign") == ["#.", ".#"]
    G.write_png(str(tmp_path / "s.png"), 32, 8, [(0, 0, 0, 255) if x == 3 else (0, 0, 0, 0) for y in range(8) for x in range(32)])
    sign = G.load_grid(str(tmp_path / "s.png"), "sign")
    assert all(r[3:5] == "#+" for r in sign)                        # ink and its drop shadow
    assert len(G.load_grid(str(tmp_path / "s.png"), "logo")) == 66


def test_picture_rgb_and_quantize(tmp_path):
    G.write_png(str(tmp_path / "q.png"), 2, 2, [(255, 0, 0, 255), (0, 0, 0, 0), (0, 0, 255, 255), (255, 0, 0, 255)])
    rows = G.picture_rgb(str(tmp_path / "q.png"), 2, 2)
    assert rows == [[(255, 0, 0), None], [(0, 0, 255), (255, 0, 0)]]
    pal, idx = G.quantize(rows, 2)
    assert idx[0][1] == 0 and idx[0][0] == idx[1][1] != idx[1][0]
    assert sorted(pal) == [(0, 0, 31), (31, 0, 0)]


# ---------------------------------------------------------------- tile sheets and screens
def test_tile_sheet_round_trip_and_one_changed_tile(tmp_path):
    colours = [(0, 0, 0), (31, 0, 0), (0, 31, 0), (0, 0, 31)]
    data = bytes(range(48))                                       # three 2bpp tiles
    G.sheet_png(str(tmp_path / "s.png"), data, 3, 2, colours)
    assert G.sheet_apply(data, str(tmp_path / "s.png"), 3, 2, colours) == (data, 0)
    w, h, px = G.read_png(str(tmp_path / "s.png")); px[8] = (0, 255, 0, 255)   # tile 1, top-left pixel
    G.write_png(str(tmp_path / "s.png"), w, h, px)
    new, changed = G.sheet_apply(data, str(tmp_path / "s.png"), 3, 2, colours)
    assert changed == 1 and new[:16] == data[:16] and new[32:] == data[32:] and G.tile_px(new, 1, 2)[0][0] == 2


def test_sheet_apply_refuses_a_sheet_of_the_wrong_size(tmp_path):
    G.write_png(str(tmp_path / "s.png"), 8, 8, [(0, 0, 0, 0)] * 64)
    with pytest.raises(AssertionError, match="128x8 attendu"):
        G.sheet_apply(bytes(48), str(tmp_path / "s.png"), 3, 2, [(0, 0, 0)] * 4)


def test_patch_tileset_rewrites_only_the_changed_tile(tmp_path):
    off, n, bpp, (row, first) = G.TILESETS["font_title"]
    orig = bytearray(0x80000); struct.pack_into("<4H", orig, row, 0, 31, 31 << 5, 31 << 10)
    G.sheet_png(str(tmp_path / "f.png"), orig[off:off + n * 16], n, bpp, G.colours_at(orig, row, 4))
    w, h, px = G.read_png(str(tmp_path / "f.png")); px[0] = (255, 0, 0, 255)
    G.write_png(str(tmp_path / "f.png"), w, h, px)
    rom = bytearray(orig)
    assert G.patch_tileset(rom, bytes(orig), "font_title", str(tmp_path / "f.png")) == 1
    assert rom[off] == 0x80 and rom[off + 16:off + n * 16] == orig[off + 16:off + n * 16]


def test_patch_packed_repacks_the_block_in_place(tmp_path):
    blocks, _, row = G.PACKED["lineup_1"]
    tiles = b"\x80" + bytes(64 * 32 - 1); block = K.pack(tiles, header(2, TILES, [0]))   # one pixel of colour 1
    orig = bytearray(0x80000); orig[blocks[0]:blocks[0] + len(block)] = block
    struct.pack_into("<16H", orig, row, *range(0, 32 * 16, 32))
    G.sheet_png(str(tmp_path / "l.png"), tiles, 64, 4, G.colours_at(orig, row))
    assert G.patch_packed(bytearray(orig), bytes(orig), "lineup_1", str(tmp_path / "l.png")) == 0
    w, h, px = G.read_png(str(tmp_path / "l.png")); px[0] = (0, 0, 0, 0)          # erased: packs smaller
    G.write_png(str(tmp_path / "l.png"), w, h, px)
    rom = bytearray(orig)
    assert G.patch_packed(rom, bytes(orig), "lineup_1", str(tmp_path / "l.png")) == 1
    assert K.unpack(rom, blocks[0])[0] == bytes(64 * 32)


def screen_rom():
    """the question screen: every cell its own tile, palette 3 set to a grey ramp"""
    m, tiles, where = G.SCREENS["question"]
    rom = bytearray(0x80000)
    struct.pack_into("<1024H", rom, m, *[k | 3 << 10 for k in range(1024)])
    struct.pack_into("<16H", rom, where[3], *[v | v << 5 | v << 10 for v in range(0, 32, 2)])
    return bytes(rom)


def test_extract_screen_then_patch_screen(tmp_path):
    orig = screen_rom(); path = str(tmp_path / "q.png")
    G.extract_screen(orig, "question", path)
    assert G.patch_screen(bytearray(orig), orig, "question", path) == 0
    w, h, px = G.read_png(path)
    for y in range(8):
        for x in range(8): px[y * 256 + x] = (255, 255, 255, 255)
    G.write_png(path, w, h, px)
    rom = bytearray(orig)
    assert G.patch_screen(rom, orig, "question", path) == 1
    _, _, cells = G.screen_cells(rom, "question")
    assert cells[0][0][0] == (30, 30, 30) and cells[1] == G.screen_cells(orig, "question")[2][1]


def test_patch_screen_refuses_new_shapes_without_free_tiles(tmp_path):
    m, tiles, _ = G.SCREENS["question"]
    orig = bytearray(screen_rom()); struct.pack_into("<1024H", orig, m, *[3 << 10] * 1024)   # one tile everywhere
    orig = bytes(orig); path = str(tmp_path / "q.png")
    G.extract_screen(orig, "question", path)
    w, h, px = G.read_png(path); px[0] = (255, 255, 255, 255); G.write_png(path, w, h, px)
    with pytest.raises(AssertionError, match="nouveaux motifs de tuile"):
        G.patch_screen(bytearray(orig), orig, "question", path)


# ---------------------------------------------------------------- sounds
def test_patch_sounds_re_encodes_only_what_changed(tmp_path):
    orig, _, _ = two_samples()
    S.write_wav(str(tmp_path / "same.wav"), S.decode(S.sample_bytes(orig, 0)[0]))
    S.write_wav(str(tmp_path / "new.wav"), tone(64, 30))
    rom = bytearray(orig)
    assert G.patch_sounds(rom, bytes(orig), {"0": "same.wav"}, str(tmp_path)) == 0 and rom == orig
    assert G.patch_sounds(rom, bytes(orig), {"1": "new.wav"}, str(tmp_path)) == 1 and rom != orig


# ---------------------------------------------------------------- a whole synthetic game
def fake_game(path):
    """a 512 KB file with just enough of every structure for extract, build and selftest to run end to end"""
    rom = bytearray(question_rom())
    rom[0x7FC0:0x7FCB] = b"FAMILY FEUD"
    rom[0x1000:0x1012] = b"PRESS START BUTTON"
    for ch in "EACIOU":                                   # letters the accented capitals are drawn from
        at = G.FONT_GAME + (ord(ch) - 0x20) * 16; rom[at:at + 16] = b"\xff" * 16
    G.patch_names(rom, NAMES)
    settings = settings_rom()
    for at in G.TIMER_SITES: rom[at - 1:at + 1] = settings[at - 1:at + 1]
    rom[G.BOOT_CALL:G.BOOT_CALL + 4] = settings[G.BOOT_CALL:G.BOOT_CALL + 4]
    rom[G.PATCH_AREA:G.PATCH_AREA + 64] = b"\xff" * 64
    struct.pack_into("<HH", rom, G.L_START, 0, 8 * 1024)              # an empty title lettering
    sounds, _, _ = two_samples()
    rom[S.INSTRUMENTS:S.AREA_END] = sounds[S.INSTRUMENTS:S.AREA_END]
    music, _ = three_pitch_song()
    rom[M.TABLE:] = music[M.TABLE:]
    block = K.pack(b"\x80" + bytes(64 * 32 - 1), header(2, TILES, [0]))
    for at in [b for b, _ in G.SCENES] + [blocks[0] for name, (blocks, _, _) in G.PACKED.items() if name != "host"]:
        rom[at:at + len(block)] = block
    open(path, "wb").write(bytes(rom))
    return path


def test_load_refuses_another_file(tmp_path):
    (tmp_path / "x.sfc").write_bytes(bytes(0x80000))
    with pytest.raises(AssertionError, match="pas la ROM attendue"):
        G.load(str(tmp_path / "x.sfc"))


def test_selftest_on_a_synthetic_game(tmp_path, capsys):
    G.selftest(fake_game(str(tmp_path / "game.sfc")))
    assert "selftest correct" in capsys.readouterr().out


def test_an_extracted_theme_is_valid(tmp_path):
    G.extract(fake_game(str(tmp_path / "game.sfc")), str(tmp_path / "t"))
    theme = G.read_theme(str(tmp_path / "t"))
    assert len(theme["questions"]["main"]) == F.N_A and theme["family_names"] == NAMES


def test_build_applies_a_small_theme(tmp_path):
    game = fake_game(str(tmp_path / "game.sfc"))
    d = tmp_path / "t"; d.mkdir()
    (d / "theme.json").write_text(__import__("json").dumps({
        "name": "essai", "questions": {"main": QUESTIONS}, "family_names": NAMES[::-1],
        "texts": {"0x01000": "APPUYEZ"}, "settings": {"answer_seconds": 30, "bullseye_round": False},
        "music": {"0": "C4 E4 G4"}, "instruments": [[1] + [0] * 7] * S.N_INSTRUMENTS}))
    G.build(str(d), game, str(tmp_path / "build" / "out.sfc"))                  # build/ is made if missing
    out = G.load(str(tmp_path / "build" / "out.sfc"))
    assert G.extract_names(out) == NAMES[::-1] and out[0x1000:0x1007] == b"APPUYEZ" and out[G.TIMER_SITES[0]] == 31
    assert F.decode(out, F.entry_offset(out, "B", 0))[0] == G.question_text(QUESTIONS[0])   # no Fast Money: main reused
    assert F.fix_checksum(out) == out


# ---------------------------------------------------------------- title logo
def logo_rom(frames=2):
    """a lettering stream whose face-on frame covers the logo area and whose other frames are narrower;
    every cell its own solid tile, so there are slots to spare"""
    rom = bytearray(0x80000); rom[G.L_END:G.L_FREE_END] = b"\xff" * (G.L_FREE_END - G.L_END)
    words, tile = [], 1
    for f in range(8):
        frame = [0] * 1024
        for r in range(9, 18):
            for c in (range(8, 24) if f == 0 else range(10, 22) if f < frames else ()):
                frame[r * 32 + c] = tile | 0x2000; tile += 1
        words += frame
    for t in range(1, tile): rom[G.L_TILES + t * 16:G.L_TILES + t * 16 + 16] = b"\xff" * 16
    out, i = [], 0
    while i < len(words):
        if words[i] == 0:
            j = i
            while j < len(words) and words[j] == 0: j += 1
            out += [0, j - i]; i = j
        else: out.append(words[i]); i += 1
    struct.pack_into("<%dH" % len(out), rom, G.L_START, *out)
    return rom


def test_logo_frame_and_bbox_read_the_lettering():
    rom = logo_rom(); s = G.logo_stream(rom)
    assert G.bbox(G.logo_frame(rom, s[:1024])) == (64, 72, 191, 143)
    assert G.bbox(G.logo_frame(rom, s[2048:3072])) is None


def test_patch_logo_draws_the_grid_into_every_frame():
    rom = logo_rom()
    grid = ["." * 10 + "#" * 99 + "." * 10] * 10 + ["." * 10 + "o" * 99 + "." * 10] * 56
    tol, used, slots = G.patch_logo(rom, grid)
    assert used <= slots and tol == 0
    s = G.logo_stream(rom)
    face = G.logo_frame(rom, s[:1024])
    assert face[G.L_ORIGIN[1]][G.L_ORIGIN[0] + 10] == G.SHADOW and face[G.L_ORIGIN[1] + 20][G.L_ORIGIN[0] + 10] == G.INK   # '#' dark, 'o' light
    assert G.bbox(G.logo_frame(rom, s[1024:2048]))[2] < 191                     # the side view is narrower


def test_patch_logo_refuses_a_lettering_that_does_not_fit():
    rom = logo_rom(8); i, n = G.L_START, 0                       # eight frames, and no free room after the stream
    while n < 8 * 1024:
        w = struct.unpack_from("<H", rom, i)[0]
        n += struct.unpack_from("<H", rom, i + 2)[0] if w == 0 else 1; i += 4 if w == 0 else 2
    rom[i:G.L_FREE_END] = bytes(max(0, G.L_FREE_END - i))
    noisy = ["".join(".#o+"[(x * 7 + y * 13) % 4] for x in range(119)) for y in range(66)]
    with pytest.raises(AssertionError, match="logo trop complexe"):
        G.patch_logo(rom, noisy)


# ---------------------------------------------------------------- contestants
def scene_rom():
    """every scene: a roomy packed block, and a pose table of 20 frames: the people 2x4 sprites, the rest 1x1"""
    rom = bytearray(0x80000); data = bytes((i * 131 + i // 7) & 255 for i in range(64 * 32))
    for block, table in G.SCENES:
        packed = K.pack(data, header(2, TILES, [0])); rom[block:block + len(packed)] = packed
        people = [k for pose in G.PERSON_POSES for k in pose]
        at = table + 80; char = 1
        for k in range(20):
            w, h = (2, 4) if k in people else (1, 1)
            struct.pack_into("<HH", rom, table + 4 * k, at - 0x60000, 0xD000 | (w - 1) | (h - 1) << 5)
            words = list(range(char, char + w * h)) if k in people else [40]
            struct.pack_into("<%dH" % len(words), rom, at, *words); at += 2 * len(words); char += len(words) if k in people else 0
    return rom


def test_scene_frames_reads_the_pose_table():
    frames = G.scene_frames(scene_rom(), G.SCENES[0][1])
    assert len(frames) == 20 and frames[4][1:] == (2, 4) and frames[0][1:] == (1, 1)


def test_patch_contestants_gives_each_side_its_picture(tmp_path):
    red, blue = (255, 0, 0, 255), (0, 0, 255, 255)
    G.write_png(str(tmp_path / "l.png"), 2, 4, [red] * 8); G.write_png(str(tmp_path / "r.png"), 2, 4, [blue] * 8)
    rom = scene_rom()
    G.patch_contestants(rom, [str(tmp_path / "l.png"), str(tmp_path / "r.png")])
    assert struct.unpack_from("<H", rom, 0xEA82)[0] == 31 and struct.unpack_from("<H", rom, 0xEAA2)[0] == 31 << 10
    for block, table in G.SCENES:
        frames = G.scene_frames(rom, table)
        left, right = [struct.unpack_from("<8H", rom, frames[k][0]) for k in (4, 6)]
        assert {w >> 9 for w in left} == {4} and {w >> 9 for w in right} == {5}
        assert struct.unpack_from("<H", rom, frames[8][0])[0] == 0                # overlays switched off
        K.unpack(rom, block)


def test_patch_contestants_refuses_a_scene_without_enough_sprites(tmp_path):
    G.write_png(str(tmp_path / "l.png"), 1, 1, [(255, 0, 0, 255)])
    rom = scene_rom(); off = G.scene_frames(rom, G.SCENES[0][1])[4][0]
    for k in (4, 5, 6, 7, 16, 17, 18, 19):                                          # every person uses one sprite
        struct.pack_into("<8H", rom, G.scene_frames(rom, G.SCENES[0][1])[k][0], *[1] * 8)
    with pytest.raises(AssertionError, match="not enough sprites"):
        G.patch_contestants(rom, [str(tmp_path / "l.png")])


# ---------------------------------------------------------------- theme families
SPRITES = [(i % 8) * 2 + (i // 8 % 8) * 32 + (i // 64) * 0x100 for i in range(1, 128)]   # 16x16 sprites that never overlap; 0 = none


def pose_table(rom, table, frames):
    """write a pose table: (pointer, flags) pairs, then each frame's words"""
    at = table + 4 * len(frames)
    for k, (w, h, words) in enumerate(frames):
        struct.pack_into("<HH", rom, table + 4 * k, at - 0x60000, 0xD000 | (w - 1) | (h - 1) << 5)
        struct.pack_into("<%dH" % len(words), rom, at, *words); at += 2 * len(words)


def families_rom(noise=True):
    """the scenes of scene_rom, and four line-ups: five people at rest (2x3 sprites) and four gestures each,
    the gestures keeping the head and drawing the body elsewhere"""
    rom = scene_rom(); sprites = iter(SPRITES)
    data = (bytes((i * 131 + i // 7) & 255 for i in range(128 * 32)) if noise else bytes(128 * 32)) + bytes(384 * 32)
    for block, table, _, _ in G.FAMILIES:
        sprites = iter(SPRITES)
        packed = K.pack(data, header(2, TILES, [0])); rom[block:block + len(packed)] = packed
        rest = [[next(sprites) for _ in range(8 if p == 1 else 6)] for p in range(5)]          # person 2 is taller
        gestures = [[r[:2] + [next(sprites) for _ in range(4)] for r in rest] for _ in range(4)]
        pose_table(rom, table, [(1, 1, [SPRITES[-1]])] * 4 + [(2, len(r) // 2, r) for r in rest] + [(2, 3, g) for gs in gestures for g in gs])
    return rom


def portraits(tmp_path, colours):
    paths = []
    for i, c in enumerate(colours):
        paths.append(str(tmp_path / ("p%d.png" % i))); G.write_png(paths[-1], 2, 4, [c] * 8)
    return paths


def frame_words(rom, frame):
    off, w, h = frame
    return list(struct.unpack_from("<%dH" % (w * h), rom, off))


def tile(data, c, tx=0, ty=0):
    a = G.tile_at(c, tx, ty); return data[a:a + 32]


FIVE = [(255, 0, 0, 255), (0, 255, 0, 255), (0, 0, 255, 255), (255, 255, 0, 255), (0, 255, 255, 255)]


def test_each_select_position_names_its_own_line_up_sheet():
    assert [G.PACKED[name][0][0] for name in G.LINEUP_SHEETS] == [block for block, _, _, _ in G.FAMILIES]


def test_a_family_takes_its_own_colour_row(tmp_path):
    rom = families_rom(); orig = bytes(rom)
    G.patch_families(rom, orig, [portraits(tmp_path, FIVE)] * 2)
    first = struct.unpack_from("<16H", rom, 0xEA00 + 32 * 2); second = struct.unpack_from("<16H", rom, 0xEA00 + 32 * 4)
    assert {31, 31 << 5, 31 << 10} <= set(first) and first == second               # positions 0 and 1: rows 2 and 4
    assert rom[0xEA00 + 32 * 6:0xEA00 + 32 * 8] == orig[0xEA00 + 32 * 6:0xEA00 + 32 * 8]   # untouched without families 3 and 4


def test_every_gesture_of_a_line_up_person_shows_the_person_at_rest(tmp_path):
    rom = families_rom(); orig = bytes(rom)
    G.patch_families(rom, orig, [portraits(tmp_path, FIVE)])
    block, table, _, row = G.FAMILIES[0]
    frames = G.scene_frames(rom, table); data = K.unpack(rom, block)[0]
    for p in range(5):
        rest = frame_words(rom, frames[G.LINEUP_REST + p])
        assert {w >> 9 & 7 for w in rest if w} == {row}
        assert all(frame_words(rom, frames[g + p]) == rest[:6] for g in G.LINEUP_GESTURES)
        assert any(tile(data, rest[0] & 0x1FF)) and tile(data, rest[0] & 0x1FF) != tile(data, frame_words(rom, frames[G.LINEUP_REST + (p + 1) % 5])[0] & 0x1FF)
    body = frame_words(orig, G.scene_frames(orig, table)[G.LINEUP_GESTURES[0]])[2]
    assert not any(tile(data, body)) and frame_words(rom, frames[0]) == frame_words(orig, frames[0])   # gestures blanked, rest kept
    other = G.FAMILIES[1][0]
    assert K.unpack(rom, other)[0] == K.unpack(orig, other)[0]                                         # family 2 untouched


def test_a_tall_line_up_person_stops_above_the_desk(tmp_path):
    rom = families_rom(); orig = bytes(rom)
    G.patch_families(rom, orig, [portraits(tmp_path, FIVE)])
    frames = G.scene_frames(rom, G.FAMILIES[0][1])
    words = frame_words(rom, frames[G.LINEUP_REST + 1])
    assert len(words) == 8 and all(words[:6]) and words[6:] == [0, 0]
    hidden = frame_words(orig, G.scene_frames(orig, G.FAMILIES[0][1])[G.LINEUP_REST + 1])[6:]
    data = K.unpack(rom, G.FAMILIES[0][0])[0]
    assert all(not any(tile(data, c)) for c in hidden)                                   # its hidden tiles freed


def test_a_line_up_person_of_another_width_is_refused(tmp_path):
    rom = families_rom(); orig = bytes(rom)
    table = G.FAMILIES[0][1]; off = G.scene_frames(rom, table)[G.LINEUP_REST][0]
    at = table + 4 * G.LINEUP_REST; ptr, flags = struct.unpack_from("<HH", rom, at)
    struct.pack_into("<HH", rom, at, ptr, flags & ~0x1F | 2)                             # three sprites wide
    with pytest.raises(AssertionError, match="family 1: unexpected line-up width"):
        G.patch_families(rom, orig, [portraits(tmp_path, FIVE)])


def test_a_portrait_used_twice_counts_twice_in_the_heaviest(tmp_path, monkeypatch):
    rom = families_rom(); orig = bytes(rom); seen = {}
    real = G.repack
    def spy(rom, orig, block, data, what, drawn):
        if "face-à-face" not in what: seen.update(drawn)
        real(rom, orig, block, data, what, drawn)
    monkeypatch.setattr(G, "repack", spy)
    paths = portraits(tmp_path, FIVE); paths[1] = paths[0]
    G.patch_families(rom, orig, [paths])
    assert len(seen[paths[0]]) == 12 and len(set(seen[paths[0]])) == 12


def test_the_bodies_drawn_in_the_background_behind_a_theme_family_are_cleared(tmp_path):
    rom = families_rom()
    for base, count in G.FAMILY_BACKS: rom[base:base + count * 32] = b"\x5a" * (count * 32)
    orig = bytes(rom)
    G.patch_families(rom, orig, [portraits(tmp_path, FIVE)])
    base, count = G.FAMILY_BACKS[0]; people = base + G.BACK_PEOPLE * 32
    assert rom[base:people] == orig[base:people]                              # frames and the letter grid kept
    assert rom[people:base + count * 32] == bytes(base + count * 32 - people) # arms and jackets cleared
    other, n = G.FAMILY_BACKS[1]
    assert rom[other:other + n * 32] == orig[other:other + n * 32]


def test_each_scene_shows_one_member_of_each_theme_family(tmp_path):
    rom = families_rom(); orig = bytes(rom)
    G.patch_families(rom, orig, [portraits(tmp_path, FIVE)])
    _, _, k, row = G.FAMILIES[0]
    pal = struct.unpack_from("<16H", rom, 0xEA00 + 32 * row)
    for n, (block, table) in enumerate(G.SCENES):
        frames = G.scene_frames(rom, table); data = K.unpack(rom, block)[0]
        words = frame_words(rom, frames[G.PERSON_POSES[k][0]])
        assert {w >> 9 for w in words} == {row}
        assert all(not any(frame_words(rom, frames[o])) for o in G.OVERLAYS_OF[k])            # overlays off
        assert frame_words(rom, frames[G.PERSON_POSES[1][0]]) == frame_words(orig, frames[G.PERSON_POSES[1][0]])
        px = G.tile_px(tile(data, words[0] & 0x1FF), 0, 4)[0][0]
        r, g, b, _ = FIVE[4 - n]
        assert pal[px] == (b >> 3) << 10 | (g >> 3) << 5 | r >> 3                                      # member 4 - n


def test_portraits_too_detailed_for_the_space_are_refused_naming_the_heaviest(tmp_path):
    rom = families_rom(noise=False); orig = bytes(rom)
    noisy = portraits(tmp_path, FIVE)
    noisy[3] = str(tmp_path / "busy.png")
    G.write_png(noisy[3], 32, 64, [((x * 37) % 256, (x * 91) % 256, (x * 13) % 256, 255) for x in range(32 * 64)])
    with pytest.raises(AssertionError, match="famille 1 : portraits trop détaillés .*le plus lourd est busy.png"):
        G.patch_families(rom, orig, [noisy])


def test_a_face_off_scene_that_overflows_names_its_portrait(tmp_path, monkeypatch):
    rom = families_rom(); orig = bytes(rom)
    real = G.repack
    def tight(rom, orig, block, data, what, drawn):
        if "face-à-face" in what: raise AssertionError(what + ": " + ",".join(os.path.basename(f) for f in drawn))
        real(rom, orig, block, data, what, drawn)
    monkeypatch.setattr(G, "repack", tight)
    with pytest.raises(AssertionError, match=r"famille 1, scène de face-à-face .*: p4.png$"):
        G.patch_families(rom, orig, [portraits(tmp_path, FIVE)])


def test_a_face_off_pose_of_another_width_is_refused(tmp_path):
    rom = families_rom(); orig = bytes(rom)
    table = G.SCENES[0][1]; pose = G.PERSON_POSES[G.FAMILIES[0][2]][0]
    flags = struct.unpack_from("<H", rom, table + 4 * pose + 2)[0]
    struct.pack_into("<H", rom, table + 4 * pose + 2, flags & ~0x1F)                # width 1
    with pytest.raises(AssertionError, match="family 1: unexpected pose width in scene 20000"):
        G.patch_families(rom, orig, [portraits(tmp_path, FIVE)])


# ---------------------------------------------------------------- the emulator-state reader
def test_ffstate_reads_sprites_layers_and_colours(capsys):
    import ffstate as T
    st = bytearray(T.VRAM + 0x10080 + 1280 + 0x33 + 512)
    oam = T.find_oam(st); st[oam:oam + 10] = bytes([200, 0, 80, 0x2C, 1, 0, 1, 0, 4, 1])
    blk = T.VRAM + 0x10000; st[blk + 0x44] = 0x20; st[blk + 0x46] = 0x30
    struct.pack_into("<H", st, oam + 1280 + 0x33 + 2, 0x7FFF)
    rom = __import__("random").Random(1).randbytes(0x80000)
    st[T.VRAM + 0x100:T.VRAM + 0x200] = rom[0x5000:0x5100]
    assert T.sprites(st)[0] == dict(i=0, x=200, y=80, char=0x12C, vflip=0, hflip=1, palette=4, big=1)
    assert T.layers(st)[0] == (0x4000, 0x6000) and T.cgram(st)[1] == 0x7FFF
    assert (0x100, 0x5000, 0x100) in T.sources(rom, bytes(st[T.VRAM:T.VRAM + 0x10000]))
    T.describe(rom, bytes(st))
    assert "layer 1: map at 4000" in capsys.readouterr().out
