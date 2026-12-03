"""Question bank codec, on a ROM-sized buffer that holds only the tables the codec reads."""
import struct

import pytest

import ffcodec as F

ENTRIES = ["CITEZ UN FROMAGE QUI SENT FORT%45@MUNSTER%25@MAROILLES\\MAROILLE",
           "CITEZ UN ANIMAL%40@RAT%30@CHAT",
           "Le Chat de la VOISINE%10@Le Chien"]


def fake_rom(texts=ENTRIES):
    """512 KB of zeros, a canonical code table, its length thresholds, and a token table fitted to texts"""
    rom = bytearray(0x80000)
    codes, c, prev = [], 0, F.LENS[0]
    for n in F.LENS:
        c <<= n - prev; prev = n; codes.append(c); c += 1
    rom[F.CODES] = len(codes); rom[F.CODES + 1:F.CODES + 1 + len(codes)] = bytes(codes)
    first = {n: codes[F.LENS.index(n)] for n in set(F.LENS)}
    for n in range(3, 8):
        rom[F.THR + n] = first[n + 1] >> 1          # an n-bit value below this is a whole code
    F.write_tables(rom, F.best_tokens(texts))
    return rom


@pytest.mark.parametrize("text", ENTRIES)
def test_encode_then_decode_gives_the_entry_back(text):
    rom = fake_rom()
    enc = F.encode(rom, text)
    assert F.decode(bytes(rom) + enc, len(rom)) == (text, len(rom) + len(enc))


def test_a_lower_case_space_is_not_written_as_the_end_marker():
    """the end marker shown in lower case is a space, but the game stops reading there"""
    rom = fake_rom()
    assert F.decode(bytes(rom) + F.encode(rom, "Le Chat de la VOISINE"), len(rom))[0] == "Le Chat de la VOISINE"


def test_tables_read_back_what_was_written():
    rom = fake_rom(); tokens = F.best_tokens(ENTRIES)
    codes, toks, thr = F.tables(rom)
    assert toks == tokens and len(codes) == len(F.LENS) and thr[3] == 3
    assert {"SHIFT", "LOCK", "\0"} <= set(toks)


def test_best_tokens_keeps_every_character_and_groups_frequent_ones():
    toks = F.best_tokens(ENTRIES)
    assert len(toks) == len(F.LENS)
    assert set("".join(ENTRIES).upper()) <= set(toks)
    assert any(len(t) > 1 and t not in ("SHIFT", "LOCK") for t in toks)


def test_a_character_outside_the_table_is_refused():
    with pytest.raises(ValueError, match="impossible à coder"):
        F.encode(fake_rom(), "CITEZ UN ZOO%1@X")


def test_a_token_table_too_large_is_refused():
    with pytest.raises(AssertionError, match="too large"):
        F.write_tables(bytearray(0x80000), ["ABCDEFGHIJ"] * len(F.LENS))


def test_normalize_turns_artefacts_back_into_separators():
    assert F.normalize("A%1`B|C") == "A%1@B\\C"


def test_entry_offset_picks_the_bank_from_the_thresholds():
    rom = bytearray(0x80000)
    struct.pack_into("<3H", rom, F.BANK_THR, 10, 20, 30)
    struct.pack_into("<H", rom, F.TAB_A + 2 * 25, 0x8123)
    struct.pack_into("<H", rom, 0x4A59, 100)
    struct.pack_into("<H", rom, F.TAB_B + 2 * 150, 0x8456)
    assert F.entry_offset(rom, "A", 25) == 10 * 0x8000 + 0x123
    assert F.entry_offset(rom, "B", 150) == 6 * 0x8000 + 0x456


def test_fix_checksum_writes_a_complement_pair_matching_the_sum():
    rom = bytearray(range(256)) * 2048
    out = F.fix_checksum(rom)
    comp, check = struct.unpack_from("<HH", out, 0x7FDC)
    assert comp ^ check == 0xFFFF and sum(out) & 0xFFFF == check
    assert out[:0x7FDC] == bytes(rom[:0x7FDC])
