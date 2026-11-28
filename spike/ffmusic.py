"""Family Feud (USA, SNES) music data reader. Usage: ffmusic.py ROM [song#]  -> summary, or one song as text.

Layout at TABLE: u16 total size, u16 song count, u16 offsets (from TABLE+2).
Song: u16 header size, tracks, voices, flags (0x80 = loops), tempo, 0, then 7 bytes per voice
(volume, pan, instrument, ?, voice#, flags, transpose). Then one u16 per track -> its pattern list
(u16 offsets from the first list). Pattern: 01, wait, events..., E8.
Event: note, gate, step (gate/step are MIDI-style variable-length) | EB wait | E3 00 = end of track."""
import struct, sys

TABLE = 0x7B788
NOTES = 'C C# D D# E F F# G G# A A# B'.split()

def vlq(d, p):
    v = 0
    while True:
        b = d[p]; p += 1; v = v << 7 | b & 0x7F
        if b < 0x80: return v, p

def songs(d):
    total, n = struct.unpack_from('<HH', d, TABLE)
    offs = list(struct.unpack_from('<%dH' % n, d, TABLE + 4)) + [total]
    return [(TABLE + 2 + offs[i], TABLE + 2 + offs[i+1]) for i in range(n)]

def parse_pattern(d, p):
    """-> (wait, events, end offset); events are ('note', n, gate, step) | ('rest', step) | ('end',)"""
    assert d[p] == 1, 'pattern header %02x at %x' % (d[p], p)
    wait, p = vlq(d, p + 1); ev = []
    while d[p] != 0xE8:
        c = d[p]
        if c < 0x80:
            gate, q = vlq(d, p + 1); step, p = vlq(d, q); ev.append(('note', c, gate, step))
        elif c == 0xEB: step, p = vlq(d, p + 1); ev.append(('rest', step))
        elif c == 0xE3: assert d[p+1] == 0; p += 2; ev.append(('end',))
        else: raise ValueError('unknown command %02x at %x' % (c, p))
    return wait, ev, p + 1

def parse_song(d, s):
    hl, nt, nv, flags, tempo, _ = struct.unpack_from('<HBBBBB', d, s)
    assert hl == 7 + 7 * nv
    voices = [tuple(d[s+7+7*k: s+14+7*k]) for k in range(nv)]
    tracks = []
    tps = struct.unpack_from('<%dH' % nt, d, s + hl)
    base = s + tps[0]                                  # pattern offsets count from the first list
    ends = list(tps[1:]) + [tps[0] + struct.unpack_from('<H', d, base)[0]]
    for tp, te in zip(tps, ends):
        order = struct.unpack_from('<%dH' % ((te - tp) // 2), d, s + tp)
        tracks.append([(base + o,) + parse_pattern(d, base + o) for o in order])
    return dict(tempo=tempo, loops=bool(flags & 0x80), voices=voices, tracks=tracks)

if __name__ == '__main__':
    d = open(sys.argv[1], 'rb').read()
    for i, (s, e) in enumerate(songs(d)):
        sg = parse_song(d, s)
        ticks = [sum(w + sum(ev[-1] for ev in evs if ev[0] != 'end') for _, w, evs, _ in t) for t in sg['tracks']]
        notes = sum(1 for t in sg['tracks'] for _, _, evs, _ in t for ev in evs if ev[0] == 'note')
        if len(sys.argv) < 3:
            print('song %2d @%05x %4d bytes  tempo %3d  %s  tracks %d  notes %4d  ticks/track %s  instruments %s'
                  % (i, s, e - s, sg['tempo'], 'loop' if sg['loops'] else 'once', len(sg['tracks']), notes,
                     sorted(set(ticks)), ' '.join('%02x' % v[2] for v in sg['voices'])))
        elif i == int(sys.argv[2]):
            for k, t in enumerate(sg['tracks']):
                print('track', k)
                for at, w, evs, _ in t:
                    print('  @%05x wait %d: ' % (at, w) + ' '.join(
                        '%s%d/%d/%d' % (NOTES[ev[1] % 12], ev[1] // 12, ev[2], ev[3]) if ev[0] == 'note'
                        else 'r%d' % ev[1] if ev[0] == 'rest' else 'END' for ev in evs))
