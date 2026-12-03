"""Family Feud (USA, SNES) question bank codec. Usage: ffcodec.py ROM  -> round-trip self-check."""
import re, struct, sys

OFF, TOK, CODES, THR = 0x4A69, 0x4AAA, 0x4C18, 0x4C5B   # token offsets, tokens, code table, length thresholds
TAB_A, N_A, TAB_B, N_B = 0x6DF49, 0x600, 0x6EB49, 0x200  # pointer tables (main series, second series)
BANK_THR = 0x49FB                                        # 3 x u16: question index -> bank 8..11 (series A)
LENS = [3]*3 + [4]*2 + [5]*4 + [6]*8 + [7]*16 + [8]*32   # code length of each of the 65 symbols
ENTRY = re.compile(r"^[A-Za-z0-9 ,.'\"?&!$\-#()+/;=\[\]^]+(%\d+[@`][^%@`]+)+$")   # # ( ) + / ; = [ ] ^ carry accented letters

def tables(rom):
    codes = list(rom[CODES+1:CODES+1+rom[CODES]])
    toks = []
    for i in range(len(codes)):
        o = TOK + rom[OFF+i]; n = rom[o]
        toks.append('SHIFT' if n == 0xFF else 'LOCK' if n == 0 else rom[o+1:o+1+n].decode('latin1'))
    return codes, toks, rom[THR:THR+8]

TOKEN_ROOM = 0x4B44 - TOK                               # the token strings must end where the decoder's code begins

def write_tables(rom, tokens):
    """tokens: 65 entries in code order (shortest codes first), each a str, 'SHIFT' or 'LOCK'"""
    assert len(tokens) == len(LENS)
    offs, blob = [], b''
    for t in tokens:
        offs.append(len(blob))
        blob += b'\xff' if t == 'SHIFT' else b'\x00' if t == 'LOCK' else bytes([len(t)]) + t.encode('latin1')
    assert len(blob) <= TOKEN_ROOM and max(offs) < 256, 'token table too large (%d bytes)' % len(blob)
    rom[OFF:OFF + len(offs)] = bytes(offs); rom[TOK:TOK + len(blob)] = blob

def best_tokens(texts):
    """A token table fitted to these entries: every character they use, then the letter groups that save most."""
    corpus = [normalize(t).upper() for t in texts]
    singles = sorted(set(''.join(corpus)) | {'\0'})
    room = len(LENS) - 2 - len(singles); assert room >= 0, 'trop de caractères différents (%d)' % len(singles)
    budget = TOKEN_ROOM - 2 - 2 * (len(LENS) - 2); groups = []; work = list(corpus)   # every slot costs two bytes as a single
    while len(groups) < room:
        count = {}
        for s in work:
            for n in (2, 3, 4):
                for i in range(len(s) - n + 1):
                    g = s[i:i+n]
                    if '\x01' not in g: count[g] = count.get(g, 0) + 1
        best = max(count, key=lambda g: count[g] * (len(g) - 1), default=None)
        if not best or count[best] < 2 or len(best) - 1 > budget: break
        groups.append(best); budget -= len(best) - 1
        work = [s.replace(best, '\x01') for s in work]     # counted: do not count its pieces again
    toks = singles + groups; use = dict.fromkeys(toks, 0)
    by_len = sorted(toks, key=len, reverse=True)
    for s in corpus:                                        # how often each would be used, longest match first
        s += '\0'; i = 0
        while i < len(s):
            t = next(t for t in by_len if s.startswith(t, i)); use[t] += 1; i += len(t)
    lower = sum(c.islower() for t in texts for c in t)
    use['SHIFT'] = lower // 3; use['LOCK'] = lower // 6
    ranked = sorted(use, key=use.get, reverse=True)
    return ranked + [' '] * (len(LENS) - len(ranked))

def decode(rom, pos):
    """Decode one NUL-terminated entry starting byte-aligned at file offset pos -> (text, end offset)."""
    codes, toks, thr = tables(rom)
    bits, out, shift, lock = [], '', False, False
    while True:
        code = n = 0
        while True:
            if not bits:
                bits = [(rom[pos] >> (7-k)) & 1 for k in range(8)]; pos += 1
            code = (code << 1 | bits.pop(0)) & 0xFF; n += 1
            if n >= 3 and (n == 8 or code < thr[n]):
                break
        t = toks[codes.index(code)]
        if t == 'SHIFT': shift = True; continue
        if t == 'LOCK': lock = not lock; continue
        for k, ch in enumerate(t):
            if ch == '\0': return normalize(out), pos
            if (shift and k == 0) or lock:
                ch = chr(ord(ch) | 0x20); ch = ' ' if ch == '-' else ch
            out += ch
        shift = False

def normalize(text):
    """the lower-case forms of the separators are an encoding artefact, not content"""
    return text.replace('`', '@').replace('|', '\\')

def encode(rom, text):
    """Encode one entry in the fewest bits: a shortest path over (position, case lock on/off).
    Lower-case letters cost a SHIFT (next character only) or a pair of LOCK toggles."""
    codes, toks, _ = tables(rom)
    code = {t: k for k, t in reversed(list(enumerate(toks)))}; cost = {t: LENS[k] for t, k in code.items()}   # a repeated token: its shortest code
    words = [t for t in toks if t not in ('SHIFT', 'LOCK')]
    cased = [t for t in words if '\0' not in t]                          # the decoder ends at NUL, whatever the case
    low = lambda ch: ' ' if ch == '-' else chr(ord(ch) | 0x20)          # what the game shows for ch under SHIFT/LOCK
    s = normalize(text) + '\0'; n = len(s); INF = 1 << 30
    best = {(n, 0): (0, None)}                                           # must finish with the lock off
    for i in range(n - 1, -1, -1):
        for lock in (1, 0):
            opts = []
            for t in words:
                seg = s[i:i+len(t)]
                if len(seg) < len(t) or (i + len(t), lock) not in best and (i + len(t), lock) != (n, 0): continue
                nxt = best.get((i + len(t), lock))
                if nxt is None: continue
                if lock:
                    if t in cased and normalize(''.join(low(c) for c in t)) == seg: opts.append((cost[t] + nxt[0], [code[t]], (i + len(t), 1)))
                else:
                    if t == seg: opts.append((cost[t] + nxt[0], [code[t]], (i + len(t), 0)))
                    if t in cased and normalize(low(t[0]) + t[1:]) == seg and t != seg:
                        opts.append((cost['SHIFT'] + cost[t] + nxt[0], [code['SHIFT'], code[t]], (i + len(t), 0)))
            if opts: best[(i, lock)] = min(opts, key=lambda o: o[0])
        for lock in (0, 1):                                              # toggling the lock at this position
            other = best.get((i, 1 - lock))
            if other and other[0] + cost['LOCK'] < best.get((i, lock), (INF,))[0]:
                best[(i, lock)] = (other[0] + cost['LOCK'], [code['LOCK']], (i, 1 - lock))
    if (0, 0) not in best: raise ValueError('impossible à coder : %r' % text)
    bits, at = '', (0, 0)
    while at != (n, 0):
        _, ks, at = best[at]
        bits += ''.join(format(codes[k], '0%db' % LENS[k]) for k in ks)
    bits += '0' * (-len(bits) % 8)
    return bytes(int(bits[j:j+8], 2) for j in range(0, len(bits), 8))

def entry_offset(rom, series, i):
    if series == 'A':
        thr = struct.unpack('<3H', rom[BANK_THR:BANK_THR+6])
        bank, tab = 8 + sum(i >= t for t in thr), TAB_A
    else:
        bank, tab = 5 + (i >= struct.unpack_from('<H', rom, 0x4A59)[0]), TAB_B
    return bank * 0x8000 + (struct.unpack_from('<H', rom, tab + 2*i)[0] & 0x7FFF)

def fix_checksum(rom):
    rom = bytearray(rom); rom[0x7FDC:0x7FE0] = b'\xff\xff\x00\x00'
    c = sum(rom) & 0xFFFF
    rom[0x7FDC:0x7FE0] = struct.pack('<HH', c ^ 0xFFFF, c)
    return bytes(rom)

if __name__ == '__main__':   # self-check: every entry decodes, and encode->decode gives it back
    rom = open(sys.argv[1], 'rb').read()
    assert fix_checksum(rom)[0x7FDC:0x7FE0] == rom[0x7FDC:0x7FE0] or print('note: header checksum differs')
    for series, n in (('A', N_A), ('B', N_B)):
        seen = set(); size = orig_size = 0
        for i in range(n):
            text, _ = decode(rom, entry_offset(rom, series, i))
            assert ENTRY.match(text), (series, i, text)
            enc = encode(rom, text)
            assert decode(rom + enc, len(rom))[0] == text, (series, i)
            size += len(enc); orig_size += _ - entry_offset(rom, series, i)
            seen.add(text)
        print('series', series, n, 'entries ok,', len(seen), 'distinct; our encoding', size, 'bytes, in this ROM', orig_size)
