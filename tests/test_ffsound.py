"""Sound samples: BRR round trip, WAV files, and laying samples out again in a ROM-sized buffer."""
import math, struct, wave

import pytest

import ffsound as S


def tone(n, period=37, level=8000):
    return [int(level * math.sin(2 * math.pi * i / period)) for i in range(n)]


def rms(a, b):
    return (sum((x - y) ** 2 for x, y in zip(a, b)) / len(a)) ** .5


def test_brr_round_trip_stays_close_to_the_signal():
    pcm = tone(16 * 12)
    brr = S.encode(pcm)
    assert len(brr) == 9 * 12 and brr[-9] & 1 and not brr[-9] & 2
    assert rms(S.decode(brr), pcm) < 8000 * 0.05


def test_a_looping_sample_flags_its_last_block():
    brr = S.encode(tone(64), loop_block=1)
    assert brr[-9] & 3 == 3 and brr[9] >> 2 & 3 == 0      # the loop block uses no filter


def test_step_saturates_and_handles_out_of_range_shifts():
    assert S.clamp16(40000) == 32767 and S.clamp16(-40000) == -32768
    assert S.step(-1, 13, 0, 0, 0) == -4096
    assert S.step(5, 13, 0, 0, 0) == 0


def test_wav_round_trip(tmp_path):
    pcm = tone(100)
    S.write_wav(str(tmp_path / "a.wav"), pcm)
    assert S.read_wav(str(tmp_path / "a.wav")) == pcm


def test_read_wav_mixes_stereo_and_widens_8_bit(tmp_path):
    with wave.open(str(tmp_path / "b.wav"), "wb") as w:
        w.setnchannels(2); w.setsampwidth(1); w.setframerate(8000); w.writeframes(bytes([128, 130, 120, 128]))
    assert S.read_wav(str(tmp_path / "b.wav")) == [256, -1024]


def test_read_wav_refuses_24_bit(tmp_path):
    with wave.open(str(tmp_path / "c.wav"), "wb") as w:
        w.setnchannels(1); w.setsampwidth(3); w.setframerate(8000); w.writeframes(bytes(6))
    with pytest.raises(AssertionError, match="8 ou 16 bits"):
        S.read_wav(str(tmp_path / "c.wav"))


def two_samples():
    """a ROM-sized buffer with a directory of two samples: one plays once, one loops from its second block"""
    rom = bytearray(0x80000); rom[S.DIRECTORY - 1] = 2
    once, loop = S.encode(tone(48)), S.encode(tone(64, 20), loop_block=1)
    p = S.FIRST
    for k, (brr, loop_block) in enumerate(((once, None), (loop, 1))):
        rom[p:p + len(brr)] = brr
        start = p - S.BASE
        struct.pack_into("<HH", rom, S.DIRECTORY + 4 * k, start, start + 9 * (loop_block or 0))
        p += len(brr) + 9
    return rom, once, loop


def test_directory_and_sample_bytes_read_what_was_written():
    rom, once, loop = two_samples()
    assert len(S.directory(rom)) == 2
    assert S.sample_bytes(rom, 0) == (once, None)
    assert S.sample_bytes(rom, 1) == (loop, 1)


def test_rebuild_unchanged_keeps_every_sample():
    rom, once, loop = two_samples()
    out = bytearray(rom)
    free = S.rebuild(out, rom, {})
    assert [S.sample_bytes(out, k) for k in (0, 1)] == [(once, None), (loop, 1)]
    assert free == S.AREA_END - (S.FIRST + len(once) + 9 + len(loop) + 9)


def test_rebuild_replaces_a_sample_and_keeps_its_loop_proportion():
    rom, once, _ = two_samples()
    new = tone(128, 25)
    out = bytearray(rom)
    S.rebuild(out, rom, {1: new})
    brr, loop = S.sample_bytes(out, 1)
    assert S.sample_bytes(out, 0) == (once, None)
    assert len(brr) == 9 * 8 and loop == 2 and rms(S.decode(brr), new) < 8000 * 0.05


def test_rebuild_refuses_sounds_that_do_not_fit(monkeypatch):
    rom, _, _ = two_samples()
    monkeypatch.setattr(S, "AREA_END", S.FIRST + 50)
    with pytest.raises(AssertionError, match="sons trop longs"):
        S.rebuild(bytearray(rom), rom, {})
