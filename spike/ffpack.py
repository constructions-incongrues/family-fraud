"""Family Feud (USA, SNES) packed graphics. Usage: ffpack.py ROM  -> list every packed block found.

Block header (32 bytes): 4 x u16 packed size of each stream, byte ?, pad, byte stream count, byte ?,
8 "common" bytes, 8 bytes mapping a command (top 3 bits of a control byte) to an operation,
u16 dictionary entry count, u16 dictionary data size. Then the dictionary's u16 end offsets, its data,
and the streams. Stream k fills bytes k, k+count, k+2*count... of the output (for tiles: bitplane pairs).

Control byte c: c < 0x40 -> command 0, length c;  0x40..0x7F -> command 2, length c & 7, common byte (c >> 3) & 7;
otherwise command c >> 5, length c & 0x1F."""
import struct, sys

OPS = ('repeat', 'pair', 'up', 'down', 'zero', 'literal', 'flip', 'ones', 'dict', 'common')

def unpack(d, s):
    """-> (output bytes, end offset, header dict); raises on anything inconsistent"""
    sizes = struct.unpack_from('<4H', d, s); n = d[s+10]
    common, opmap = d[s+12:s+20], d[s+20:s+28]
    ndict, dsize = struct.unpack_from('<HH', d, s+28)
    assert 1 <= n <= 4 and all(m < len(OPS) for m in opmap) and ndict < 0x400, 'not a packed block'
    table = s + 32; ddata = table + 2 * ndict; p = ddata + dsize
    ends = struct.unpack_from('<%dH' % ndict, d, table) if ndict else ()
    assert list(ends) == sorted(ends) and (not ends or ends[-1] == dsize), 'bad dictionary'
    streams = []
    for k in range(n):
        out = bytearray(); stop = p + sizes[k]
        while p < stop:
            c = d[p]; p += 1
            if c < 0x40: cmd, ln = 0, c
            elif c < 0x80: cmd, ln = 2, c & 7
            else: cmd, ln = c >> 5, c & 0x1F
            op = OPS[opmap[cmd]]
            if op == 'repeat': out += bytes([d[p]]) * ln; p += 1
            elif op == 'pair': out += d[p:p+2] * ln; p += 2
            elif op == 'up': out += bytes((d[p] + i) & 255 for i in range(ln)); p += 1
            elif op == 'down': out += bytes((d[p] - i) & 255 for i in range(ln)); p += 1
            elif op == 'zero': out += bytes(ln)
            elif op == 'literal': out += d[p:p+ln]; p += ln
            elif op == 'flip': out += bytes([d[p], d[p] ^ 255]) * ln; p += 1
            elif op == 'ones': out += b'\xff' * ln
            elif op == 'common': out += bytes([common[(c >> 3) & 7]]) * ln
            else:                                       # dictionary entry: index in the length bits, or escaped
                i = c & 0x1F
                if i == 0x1F:
                    i = d[p] + 0x1F; p += 1
                    if i == 0xFF + 0x1F: i = d[p] + 0xFF + 0x1F; p += 1
                assert i < ndict, 'dictionary index out of range'
                out += d[ddata + (ends[i-1] if i else 0): ddata + ends[i]]
        assert p == stop, 'stream overran'
        streams.append(out)
    assert len({len(x) for x in streams}) == 1 and streams[0], 'streams differ in length'
    return bytes(b for group in zip(*streams) for b in group), p, dict(n=n, common=common, opmap=opmap, ndict=ndict)

def pack(data, like):
    """Pack bytes into a block that reuses the command map of an existing header (the 32 bytes at `like`).
    Uses runs of zeros, ones, one repeated byte or a "common" byte, literals for the rest; no dictionary."""
    n = like[10]; opmap = like[20:28]
    cmd = {OPS[m]: c for c, m in reversed(list(enumerate(opmap))) if c in (0, 2, 4, 5, 6, 7)}
    assert {'literal', 'zero', 'repeat'} <= set(cmd) and cmd['literal'] == 0, 'unsupported command map'
    streams = [data[k::n] for k in range(n)]
    freq = {}
    for s in streams:                                   # the 8 bytes most worth a 1-byte code
        for b in s:
            if b not in (0, 255): freq[b] = freq.get(b, 0) + 1
    common = sorted(freq, key=freq.get, reverse=True)[:8] if cmd.get('common') == 2 else []
    common += [0] * (8 - len(common))
    packed = []
    for s in streams:                                   # shortest encoding by dynamic programming, back to front
        n_s = len(s); run = [1] * (n_s + 1)
        for i in range(n_s - 2, -1, -1):
            if s[i] == s[i+1]: run[i] = run[i+1] + 1
        cost = [0] * (n_s + 1); step = [None] * n_s
        for i in range(n_s - 1, -1, -1):
            b, r = s[i], run[i]; opts = []
            if b == 0 and 'zero' in cmd: opts.append((1, min(r, 31), bytes([cmd['zero'] << 5 | min(r, 31)])))
            if b == 255 and 'ones' in cmd: opts.append((1, min(r, 31), bytes([cmd['ones'] << 5 | min(r, 31)])))
            if b in common and freq.get(b): opts.append((1, min(r, 7), bytes([0x40 | common.index(b) << 3 | min(r, 7)])))
            if r >= 2: opts.append((2, min(r, 31), bytes([cmd['repeat'] << 5 | min(r, 31), b])))
            best = min(((c + cost[i + ln], ln, tok) for c, ln, tok in opts), default=(1 << 30, 0, b''))
            for ln in range(1, min(63, n_s - i) + 1):
                c = 1 + ln + cost[i + ln]
                if c < best[0]: best = (c, ln, None)
            cost[i] = best[0]; step[i] = best[1:]
        out = bytearray(); i = 0
        while i < n_s:
            ln, tok = step[i]
            out += tok if tok is not None else bytes([ln]) + s[i:i+ln]
            i += ln
        packed.append(bytes(out))
    head = struct.pack('<4H', *[len(x) for x in packed] + [0] * (4 - n)) + bytes(like[8:12]) + bytes(common) + bytes(opmap) + bytes(4)
    return head + b''.join(packed)

def find_blocks(d):
    """every offset whose header and streams decode cleanly; two or more streams only, to keep chance hits out"""
    out, s = [], 0
    while s < len(d) - 40:
        if 2 <= d[s+10] <= 4 and d[s+9] == 0:
            try:
                data, e, h = unpack(d, s)
                if len(data) >= 64: out.append((s, e, len(data), h)); s = e; continue
            except (AssertionError, IndexError, struct.error): pass
        s += 1
    return out

if __name__ == '__main__':
    d = open(sys.argv[1], 'rb').read()
    for s, e, n, h in find_blocks(d):
        again = pack(unpack(d, s)[0], d[s:s+32])        # self-check: our packer must give the same picture back
        assert unpack(again, 0)[0] == unpack(d, s)[0]
        h['ours'] = len(again)
        print('%05x-%05x  packed %5d -> %5d bytes  streams %d  dict %3d  ops %s  (our packer: %d bytes)' % (s, e, e - s, n, h['n'], h['ndict'], h['opmap'].hex(), h['ours']))
