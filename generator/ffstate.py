"""Read an ares save state taken on the question screen (debug aid). Usage: ffstate.py ROM STATE
Edit one to jump to a moment of play: ffstate.py edit STATE OUT score1=310 time=99 control=2
Keys that type a word on the answer grid: ffstate.py keys WORD [PAD]
Prints which packed scene block is loaded and, for each contestant sprite group, which pose of the scene it is."""
import struct, sys
sys.path.insert(0, __file__.rsplit("/", 1)[0])
import familyfraud as G, ffpack as K

WRAM = 0x28C                          # the game's working memory: address $xxxx is at WRAM + xxxx (checked on the option flags)
VRAM = 0x20428                        # offset inside an ares v146 Super Famicom state (found by inspection)

def find_oam(st):
    """the sprite list: 128 ten-byte records, right after the display settings that follow video memory"""
    return VRAM + 0x10080

def sprites(st):
    out = []; OAM = find_oam(st)
    for k in range(128):
        r = st[OAM + 10*k: OAM + 10*k + 10]
        x = r[0] | r[1] << 8
        out.append(dict(i=k, x=x, y=r[2], char=r[3] | r[4] << 8, vflip=r[5], hflip=r[6], palette=r[8], big=r[9]))
    return out

def layers(st):
    """the three background layers (mode 1): tilemap and tile addresses in video memory, in bytes"""
    blk = st[VRAM + 0x10000: VRAM + 0x10080]
    return [(blk[o] << 9 & 0xFFFF, blk[o + 2] << 9 & 0xFFFF) for o in (0x44, 0x5B, 0x72)]   # stored as the high byte of a word address

def cgram(st):
    """256 colours; the table sits right after the sprite list and its size bytes"""
    base = find_oam(st) + 1280 + 0x33
    return struct.unpack_from('<256H', st, base)

def sources(rom, blob, min_run=64, step=16):
    """[(offset in blob, offset in rom, length)]: stretches of blob that are verbatim ROM data"""
    idx = {}
    for i in range(len(rom) - step):
        k = rom[i:i+step]
        if len(set(k)) > 3: idx.setdefault(k, []).append(i)
    out, p = [], 0
    while p < len(blob) - step:
        best = None
        for r in idx.get(blob[p:p+step], [])[:8]:
            n = step
            while p + n < len(blob) and r + n < len(rom) and blob[p+n] == rom[r+n]: n += 1
            if not best or n > best[2]: best = (p, r, n)
        if best and best[2] >= min_run: out.append(best); p += best[2]
        else: p += 1
    return out

def describe(rom, st):
    v = st[VRAM:VRAM + 0x10000]; runs = sources(rom, v); pal = cgram(st)
    covering = lambda a, n: [(s, r, ln) for s, r, ln in runs if s < a + n and s + ln > a]
    for k, (m, td) in enumerate(layers(st)):
        words = struct.unpack_from('<1024H', v, m); used = sorted({w & 0x3FF for w in words})
        bpp = 2 if k == 2 else 4; tsz = 8 * bpp
        live = [i for i in used if any(v[(td + i*tsz) & 0xFFFF:((td + i*tsz) & 0xFFFF) + tsz])]
        pals = sorted({w >> 10 & 7 for w in words if w & 0x3FF in live})
        print('layer %d: map at %04x, tiles at %04x (%dbpp), %d tile numbers, palettes %s' % (k + 1, m, td, bpp, len(live), pals))
        for s, r, ln in covering(m, 0x800): print('   map   video %04x <- rom %05x (%x bytes)' % (s, r, ln))
        lo, hi = td + min(live, default=0) * tsz, td + (max(live, default=0) + 1) * tsz
        for s, r, ln in covering(lo, hi - lo): print('   tiles video %04x <- rom %05x (%x bytes)' % (s, r, ln))
    for row in range(16):
        b = struct.pack('<15H', *pal[row*16 + 1: row*16 + 16]); i = rom.find(b)
        if any(pal[row*16 + 1: row*16 + 16]): print('   %s palette %d <- rom %s' % ('BG ' if row < 8 else 'OBJ', row % 8, '%05x' % (i - 2) if i >= 0 else 'not found verbatim'))

# ---------------------------------------------------------------- editing a state, to jump to a moment of play
# Addresses found on states of the original game (arc42 section 8): scores and time are binary-coded decimal.
SCORE1, SCORE2, ANSWER_TIME, CONTROL, FAMILIES = 0xAA4, 0xAA6, 0x43F, 0x8DF, 0x828

def bcd(n, digits):
    return int(str(n).zfill(digits), 16)

def read(st):
    """-> the values edit() writes, read back from a state"""
    word = lambda a: st[WRAM + a] | st[WRAM + a + 1] << 8
    return dict(score1=int('%x' % word(SCORE1)), score2=int('%x' % word(SCORE2)), time=int('%x' % st[WRAM + ANSWER_TIME]),
                control=1 if st[WRAM + CONTROL] == 0 else 2, families=st[WRAM + FAMILIES])

def edit(st, score1=None, score2=None, time=None, control=None):
    """-> a copy of the state with the given values: scores 0-9999, seconds left to answer 1-99, family 1 or 2 in control"""
    st = bytearray(st)
    for a, v in ((SCORE1, score1), (SCORE2, score2)):
        if v is not None:
            assert 0 <= v <= 9999, 'a score is 0 to 9999'
            st[WRAM + a:WRAM + a + 2] = bcd(v, 4).to_bytes(2, 'little')
    if time is not None:
        assert 1 <= time <= 99, 'answer time is 1 to 99 seconds'
        st[WRAM + ANSWER_TIME] = bcd(time, 2)
    if control is not None:
        assert control in (1, 2), 'the family in control is 1 or 2'
        st[WRAM + CONTROL] = 0 if control == 1 else 2
    return bytes(st)

# ---------------------------------------------------------------- typing on the letter grid
GRID = ('ABCDEFGHIJKLM', 'NOPQRSTUVWXYZ', '0123456789_')          # the third row ends with END, never typed
PADS = {1: dict(up='i', down='k', left='j', right='l', a='z', start='Return'),
        2: dict(up='h', down='n', left='b', right='c', a='s', start='space')}   # ares keys, AZERTY, as macOS sends them

def keys(text, pad=1):
    """-> the ares key presses that type TEXT on the answer grid from its A, then Start; moves never wrap"""
    k = PADS[int(pad)]; r = c = 0; out = []
    for ch in text.upper().replace(' ', '_'):
        at = [(i, row.index(ch)) for i, row in enumerate(GRID) if ch in row]
        assert at, '%r cannot be typed on the grid (letters, digits and spaces only)' % ch
        (tr, tc), = at
        out += [k['down'] if tr > r else k['up']] * abs(tr - r) + [k['right'] if tc > c else k['left']] * abs(tc - c) + [k['a']]
        r, c = tr, tc
    return out + [k['start']]

def edit_file(src, dst, **values):
    st = edit(open(src, 'rb').read(), **values)
    open(dst, 'wb').write(st)

if __name__ == '__main__' and sys.argv[1:2] == ['keys']:
    print('\n'.join(keys(sys.argv[2], *sys.argv[3:4])))
elif __name__ == '__main__' and sys.argv[1:2] == ['edit']:
    # ffstate.py edit STATE OUT [score1=310] [score2=43] [time=99] [control=1]
    edit_file(sys.argv[2], sys.argv[3], **{k: int(v) for k, v in (a.split('=') for a in sys.argv[4:])})
    print(read(open(sys.argv[3], 'rb').read()))
elif __name__ == '__main__':
    rom = open(sys.argv[1], 'rb').read(); st = open(sys.argv[2], 'rb').read(); v = st[VRAM:VRAM + 0x10000]
    describe(rom, st)
    if '--screen' in sys.argv: sys.exit()
    for block, table in G.SCENES:
        data = K.unpack(rom, block)[0]; m = min(len(data), 0x2000)
        if data[:m] != v[:m]: continue
        print('scene block %05x, pose table %05x' % (block, table))
        frames = G.scene_frames(rom, table)
        pose_chars = [set(x & 0x1FF for x in struct.unpack_from('<%dH' % (w*h), rom, o) if x) for o, w, h in frames]
        for side, lo, hi in (('left', 150, 195), ('right', 198, 250)):
            mine = [s for s in sprites(st) if lo <= s['x'] <= hi and 50 <= s['y'] <= 125 and s['palette'] != 3]
            chars = sorted({s['char'] for s in mine})
            poses = [k for k, pc in enumerate(pose_chars) if pc and pc >= set(chars) and chars] or \
                    [k for k, pc in enumerate(pose_chars) if pc & set(chars)]
            print(' %-5s %d sprites, palettes %s, flipped %s, chars %s -> candidate poses %s'
                  % (side, len(mine), sorted({s['palette'] for s in mine}), sorted({s['hflip'] for s in mine}), [hex(c) for c in chars], poses))
    odd = [s for s in sprites(st) if (s['x'] < 16 or s['x'] > 250) and (s['y'] < 16 or s['y'] > 230)]
    print(' sprites parked near a corner:', [(s['i'], s['x'], s['y'], hex(s['char']), s['palette']) for s in odd][:12])
