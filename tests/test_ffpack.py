"""Packed graphics: blocks built by hand, and the packer's round trip."""
import struct

import pytest

import ffpack as K

# command -> operation index in K.OPS; only commands 0, 2 and 4-7 are reachable from a control byte
TILES = bytes([5, 1, 9, 3, 4, 0, 7, 8])      # literal, -, common, -, zero, repeat, ones, dict
SHAPES = bytes([5, 0, 9, 0, 1, 2, 3, 6])     # literal, -, common, -, pair, up, down, flip


def header(n, opmap, stream_sizes, common=bytes(8), ndict=0, dsize=0):
    sizes = list(stream_sizes) + [0] * (4 - len(stream_sizes))
    return struct.pack("<4H", *sizes) + bytes([0, 0, n, 0]) + common + opmap + struct.pack("<HH", ndict, dsize)


def picture(n):
    """tile-like bytes: runs of zeros and ones, repeats, frequent values and noise"""
    out = bytearray()
    for k in range(40):
        out += bytes(7) + b"\xff" * 3 + bytes([k % 5 + 1]) * 4 + bytes([(k * 37) % 251 + 2]) + b"\x11\x22"
    return bytes(out[:len(out) - len(out) % n])


@pytest.mark.parametrize("n", [2, 4])
def test_pack_then_unpack_gives_the_picture_back(n):
    data = picture(n)
    block = K.pack(data, header(n, TILES, [0]))
    out, end, h = K.unpack(block, 0)
    assert out == data and end == len(block) and h["n"] == n and len(block) < len(data)


def test_each_operation_expands_as_documented():
    stream = bytes([0x82, 0xAB, 0xCD,      # pair x2
                    0xA3, 0x10,            # up x3
                    0xC3, 0x10,            # down x3
                    0xE2, 0x55,            # flip x2
                    0x02, 0x01, 0x02,      # literal x2
                    0x4A])                 # common byte 1, x2
    common = bytes([0, 0x77]) + bytes(6)
    out, _, _ = K.unpack(header(1, SHAPES, [len(stream)], common) + stream, 0)
    assert out == bytes.fromhex("abcdabcd 101112 100f0e 55aa55aa 0102 7777".replace(" ", ""))


def test_dictionary_entries_ones_and_zeros():
    words = [b"ab", b"cde"]
    table = struct.pack("<2H", 2, 5) + b"".join(words)
    stream = bytes([0xE0, 0xE1, 0xC2, 0x82, 0xA1, 0x09])   # dict 0, dict 1, ones x2, zero x2, repeat x1 of 09
    out, _, h = K.unpack(header(1, TILES, [len(stream)], ndict=2, dsize=5) + table + stream, 0)
    assert out == b"abcde\xff\xff\x00\x00\x09" and h["ndict"] == 2


def test_dictionary_index_past_the_end_is_refused():
    table = struct.pack("<H", 2) + b"ab"
    with pytest.raises(AssertionError, match="out of range"):
        K.unpack(header(1, TILES, [1], ndict=1, dsize=2) + table + b"\xe3", 0)


@pytest.mark.parametrize("bad, reason", [
    (header(0, TILES, [0]), "not a packed block"),
    (header(1, TILES, [0], ndict=1, dsize=3) + struct.pack("<H", 2) + b"abc", "bad dictionary"),
    (header(1, TILES, [1]) + b"\x05", "overran"),
    (header(2, TILES, [3, 2]) + b"\x02\x0a\x0b" + b"\x01\x0c", "differ in length"),
])
def test_inconsistent_blocks_are_refused(bad, reason):
    with pytest.raises(AssertionError, match=reason):
        K.unpack(bad + bytes(8), 0)


def test_find_blocks_spots_a_block_inside_other_bytes():
    block = K.pack(picture(2), header(2, TILES, [0]))
    found = K.find_blocks(b"\x07" * 50 + block + b"\x07" * 50)
    assert [(s, e, n) for s, e, n, _ in found] == [(50, 50 + len(block), len(picture(2)))]


def test_pack_refuses_a_command_map_without_literals_first():
    with pytest.raises(AssertionError, match="unsupported"):
        K.pack(b"\x00" * 8, header(2, SHAPES[::-1], [0]))
