"""Music reader, on a one-song table written by hand at the address the game uses."""
import struct

import pytest

import ffmusic as M

PATTERN = bytes([0x01, 0x00,                 # header, wait 0
                 0x3C, 0x81, 0x00, 0x10,     # note C5, gate 128, step 16
                 0xEB, 0x20,                 # rest 32
                 0xE3, 0x00,                 # end of track
                 0xE8])


def one_song():
    song = struct.pack("<HBBBBB", 14, 1, 1, 0x80, 60, 0) + bytes([100, 64, 3, 0, 0, 0, 0])
    song += struct.pack("<H", 16)            # track 0 -> its pattern list, just after
    song += struct.pack("<H", 2)             # one pattern, right after the list
    song += PATTERN
    d = bytearray(M.TABLE) + struct.pack("<HHH", 4 + len(song), 1, 4) + song
    return bytes(d), M.TABLE + 6


def test_vlq_reads_seven_bits_per_byte():
    assert M.vlq(b"\x7f", 0) == (127, 1)
    assert M.vlq(b"\x81\x00", 0) == (128, 2)


def test_songs_lists_start_and_end_of_each_song():
    d, s = one_song()
    assert M.songs(d) == [(s, len(d))]


def test_parse_pattern_reads_notes_rests_and_end():
    wait, events, end = M.parse_pattern(PATTERN, 0)
    assert (wait, end) == (0, len(PATTERN))
    assert events == [("note", 0x3C, 128, 16), ("rest", 32), ("end",)]


def test_parse_song_reads_header_voices_and_tracks():
    d, s = one_song()
    sg = M.parse_song(d, s)
    assert sg["tempo"] == 60 and sg["loops"] and sg["voices"] == [(100, 64, 3, 0, 0, 0, 0)]
    [[(at, wait, events, _)]] = sg["tracks"]
    assert at == s + 18 and events[0] == ("note", 0x3C, 128, 16)


def test_unknown_command_and_bad_header_are_refused():
    with pytest.raises(ValueError, match="unknown command f0"):
        M.parse_pattern(b"\x01\x00\xf0", 0)
    with pytest.raises(AssertionError, match="pattern header"):
        M.parse_pattern(b"\x02", 0)
