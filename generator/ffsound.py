"""Family Feud (USA, SNES) sound samples. Usage: ffsound.py ROM  -> list samples and instruments.

At INSTRUMENTS: 58 records of 8 bytes, the first naming a sample (FF = unused). At DIRECTORY-1: sample count,
then (start, loop point) pairs counted from BASE. Samples are the console's BRR format: 9-byte blocks of
16 samples, the last block flagged END (and LOOP if the sound sustains)."""
import struct, sys, wave

INSTRUMENTS, N_INSTRUMENTS, DIRECTORY, BASE, AREA_END = 0x7000A, 58, 0x7020B, 0x70214, 0x7B788
FIRST = BASE + 0x80                                     # where the first sample sits
RATE = 32000                                            # the console's native rate; exported WAVs use it

def clamp16(v): return -32768 if v < -32768 else 32767 if v > 32767 else v

def step(nib, rng, flt, p1, p2):
    """one decoded sample from a 4-bit value and the two previous outputs (as the console computes it)"""
    s = (nib << rng) >> 1 if rng <= 12 else (-2048 if nib < 0 else 0)
    q = p2 >> 1
    if flt == 1: s += (p1 >> 1) + ((-p1) >> 5)
    elif flt == 2: s += p1 - q + (q >> 4) + ((p1 * -3) >> 6)
    elif flt == 3: s += p1 - q + ((p1 * -13) >> 7) + ((q * 3) >> 4)
    s = clamp16(s); s = (s << 1) & 0xFFFF
    return s - 0x10000 if s & 0x8000 else s

def directory(rom):
    n = rom[DIRECTORY - 1]
    return [struct.unpack_from('<HH', rom, DIRECTORY + 4 * k) for k in range(n)]

def sample_bytes(rom, k):
    start, loop = directory(rom)[k]; p = BASE + start
    while not rom[p] & 1: p += 9
    return bytes(rom[BASE + start: p + 9]), (loop - start) // 9 if rom[p] & 2 else None

def decode(brr):
    out, p1, p2 = [], 0, 0
    for b in range(0, len(brr), 9):
        h = brr[b]
        for i in range(16):
            v = brr[b + 1 + i // 2] >> (0 if i & 1 else 4) & 15
            s = step(v - 16 if v & 8 else v, h >> 4, h >> 2 & 3, p1, p2); out.append(s); p2, p1 = p1, s
    return out

def encode(pcm, loop_block=None):
    """PCM -> BRR, block by block, trying every filter and range and keeping the closest match"""
    pcm = list(pcm) + [0] * (-len(pcm) % 16); nblocks = len(pcm) // 16
    out = bytearray(); p1 = p2 = 0
    for b in range(nblocks):
        want = pcm[b*16:(b+1)*16]; best = None
        for flt in ((0,) if b == 0 or b == loop_block else (0, 1, 2, 3)):   # a loop must restart cleanly
            for rng in range(13):
                a1, a2, err, nibs = p1, p2, 0, []
                for t in want:
                    base = step(0, rng, flt, a1, a2)                       # what the filter alone predicts
                    n = max(-8, min(7, round((t - base) / (1 << rng)))) if rng else max(-8, min(7, t - base))
                    s = step(n, rng, flt, a1, a2); err += (s - t) ** 2; nibs.append(n & 15); a2, a1 = a1, s
                    if best and err >= best[0]: break
                else: best = (err, flt, rng, nibs, a1, a2)
        _, flt, rng, nibs, p1, p2 = best
        flags = (1 if b == nblocks - 1 else 0) | (2 if b == nblocks - 1 and loop_block is not None else 0)
        out.append(rng << 4 | flt << 2 | flags)
        out += bytes(nibs[i] << 4 | nibs[i+1] for i in range(0, 16, 2))
    return bytes(out)

def write_wav(path, pcm):
    with wave.open(path, 'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(RATE); w.writeframes(struct.pack('<%dh' % len(pcm), *pcm))

def read_wav(path):
    """-> 16-bit mono samples; stereo is mixed down, 8-bit widened; the rate is taken as is"""
    with wave.open(path, 'rb') as w:
        ch, width, n = w.getnchannels(), w.getsampwidth(), w.getnframes(); raw = w.readframes(n)
    assert width in (1, 2), 'le WAV doit être en 8 ou 16 bits'
    vals = [(b - 128) << 8 for b in raw] if width == 1 else list(struct.unpack('<%dh' % (len(raw) // 2), raw))
    return [sum(vals[i:i+ch]) // ch for i in range(0, len(vals), ch)]

def rebuild(rom, orig, new):
    """new: {sample number: PCM}. Lays every sample out again, one silent block between them."""
    n = len(directory(orig)); pos = FIRST; entries = []
    for k in range(n):
        brr, loop = sample_bytes(orig, k)
        if k in new:
            blocks = (len(new[k]) + 15) // 16
            loop = None if loop is None else min(blocks - 1, round(loop * blocks / (len(brr) // 9)))
            brr = encode(new[k], loop)
        assert pos + len(brr) + 9 <= AREA_END, 'sons trop longs : l\'enregistrement %d ne tient pas (%d octets de trop)' % (k, pos + len(brr) + 9 - AREA_END)
        rom[pos:pos + len(brr)] = brr; rom[pos + len(brr):pos + len(brr) + 9] = bytes(9)
        entries.append((pos - BASE, pos - BASE + 9 * (loop or 0))); pos += len(brr) + 9
    for k, (s, l) in enumerate(entries):
        old = directory(orig)[k]
        struct.pack_into('<HH', rom, DIRECTORY + 4 * k, s, l if sample_bytes(orig, k)[1] is not None else old[1] - old[0] + s)
    return AREA_END - pos

if __name__ == '__main__':
    rom = open(sys.argv[1], 'rb').read()
    for k in range(len(directory(rom))):
        brr, loop = sample_bytes(rom, k); pcm = decode(brr)
        users = ['%02x' % i for i in range(N_INSTRUMENTS) if rom[INSTRUMENTS + 8 * i] == k]
        print('sample %2d: %5d bytes, %.2f s, %s, instruments %s' % (k, len(brr), len(pcm) / RATE, 'loops from block %d' % loop if loop is not None else 'plays once', ' '.join(users) or '-'))
    r2 = bytearray(rom); free = rebuild(r2, rom, {})
    print('laid out again unchanged: %s, %d bytes free' % ('identical sound data' if all(sample_bytes(r2, k)[0] == sample_bytes(rom, k)[0] for k in range(23)) else 'DIFFERENT', free))
    brr, loop = sample_bytes(rom, 3); pcm = decode(brr); again = decode(encode(pcm, loop))
    err = (sum((a - b) ** 2 for a, b in zip(pcm, again)) / len(pcm)) ** .5; lvl = (sum(a * a for a in pcm) / len(pcm)) ** .5
    print('re-encoding sample 3: error %.1f against a signal level of %.0f' % (err, lvl))
