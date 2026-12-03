"""Family Fraud generator: turn the original Family Feud SNES ROM into a themed one, and back into editable files.

The command-line help below is user documentation, so it is in French (ADR-0002).
"""
import json, os, re, statistics, struct, sys, zlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ffcodec as F
import ffmusic as M

USAGE = """Générateur Family Fraud : transforme le jeu Family Feud d'origine (Super Nintendo) en une version à thème,
et le jeu en fichiers modifiables.

  familyfraud.py extract  ORIGINE.sfc DOSSIER_THEME    écrit questions, textes, musiques et décors du jeu en fichiers modifiables
  familyfraud.py build    DOSSIER_THEME ORIGINE.sfc SORTIE.sfc
  familyfraud.py selftest ORIGINE.sfc                  extrait, refabrique, compare
  familyfraud.py check    DOSSIER_THEME | BANQUE.json  vérifie un thème ou une banque de questions, sans la ROM
  familyfraud.py schema   [bank]                       affiche le schéma JSON de theme.json, ou d'une banque
  familyfraud.py look     NOM ORIGINE.sfc SORTIE.png   dessine une famille dans les couleurs tirées de NOM
  familyfraud.py preview  DOSSIER_THEME DOSSIER_SORTIE [ORIGINE.sfc]   ce que le jeu fera des images du thème
  familyfraud.py similar  MOT...                       combien de questions d'origine ont 2 de ces mots anglais ou plus

DOSSIER_THEME/theme.json (toutes les clés sont facultatives ; une valeur peut être écrite sur place ou nommer un
fichier JSON posé à côté) :
  "questions": {"main": [...], "fast_money": [...]}  chacune {"q": "CITEZ ...", "answers": [["RAT", 40], ["GOELAND/MOUETTE", 10]]}
               "/" sépare les formes acceptées ; jusqu'à 1536 et 512 questions, s'il en manque elles reviennent.
               Les questions acceptent É È Ê À Ç Ù Â Î Ô Û (les autres accents, et tous ceux des réponses, sont retirés).
               (le jeu d'origine range les réponses du Fast Money par ordre alphabétique et non par points ; un autre
               ordre n'a pas été essayé)
  "settings":  {"answer_seconds": 45, "main_theme": true, "think_music": true, "timer": true, "bullseye_round": true}
               le temps laissé pour taper une réponse, et les positions de départ du menu des options
  "family_names": ["DUPONT", ...]   les huit noms que peut prendre la famille de l'ordinateur ; 49 lettres en tout,
               dix par nom
  "texts":     {"0x04c8a": "NOUVEAU TEXTE"}   textes d'interface, par adresse dans la ROM (voir le texts.json
               extrait) ; même longueur ou plus court
  "screens":   {"studio": "screens/studio.png"}   un plan de décor en image 256x256 (studio, options, question,
               family) ; partez de celui qui a été extrait. Seules les cases modifiées sont redessinées, avec les
               couleurs déjà présentes sur ce plan.
  "palettes":  "palettes.json"   les couleurs, 16 par rangée en "#rrggbb", regroupées par écran (voir celui qui a été
               extrait)
  "tiles":     {"font_game": "tiles/font_game.png"}   planches de ce qui n'a pas d'image fixe : game_tiles_1 et _2
               (tableau des réponses, grandes lettres, familles dessinées en décor), question_frames, title_coin,
               les trois polices, les rangées des quatre familles, l'animateur. Les couleurs d'une planche qui mêle
               plusieurs palettes sont approximatives.
  "sign":  "sign.png"   second mot de l'enseigne du studio, réduit à 32x8 ; tout ce qui n'est pas le fond est de l'encre
  "logo":  "logo.png"   lettrage de face de la pièce qui tourne sur l'écran titre, réduit à 119x66 ; foncé = face bleue
               de la pièce (remplissez un ovale derrière les lettres, sinon la pièce perd sa face et des tuiles
               parasites apparaissent), clair = encre
               Le fond d'un PNG, ce sont ses pixels transparents, ou à défaut la couleur du pixel en haut à gauche.
               Une grille de caractères en .txt convient aussi (sign : . # +   logo : . o + #).
  "contestants": ["gauche.png", "droite.png"]   la famille qui répond à gauche et celle de droite, à côté de la
               question ; chacune réduite à 32x64 avec ses 15 couleurs ; un seul nom = même image des deux côtés
  "families":  [["a.png", "b.png", "c.png", "d.png", "e.png"]]   1 à 4 familles de cinq portraits, de gauche à
               droite ; la n-ième remplace la n-ième famille que propose Select, dans la rangée et au face-à-face ;
               les personnes restent immobiles. Une famille partage 15 couleurs. Pas avec "contestants".
  "sounds":    {"3": "sounds/03.wav"}   l'enregistrement d'un instrument, en WAV mono ; gardez la hauteur de
               l'original et 32 kHz. Les 23 enregistrements se partagent environ 46 Ko (quelques dixièmes de
               seconde chacun).
  "instruments": "instruments.json"   les 58 instruments : l'enregistrement de chacun, et des réglages pas encore
               décodés
  "music": {"13": "air.mid", "14": "C4 D4 E4:2 R G4:.5"}   numéro de morceau -> un fichier MIDI, ou une mélodie à une
               voix (NOTE[:noires], R = silence). Un MIDI extrait revient piste pour piste ; un autre MIDI voit ses
               voix réparties sur les instruments du morceau, la plus aiguë d'abord, percussions ignorées.
"""

# ---------------------------------------------------------------- questions
B_THR = 0x4A59                                        # operand of "cmp #$01E6": second-series index -> bank 5 or 6
SERIES = {'A': (F.TAB_A, F.N_A, 0x40000, 8), 'B': (F.TAB_B, F.N_B, 0x28000, 5)}   # table, slots, data start, first bank

def series_end(orig, series):
    """where the original data of a series stops: the room a rebuilt series may use"""
    return max(F.decode(orig, F.entry_offset(orig, series, i))[1] for i in range(SERIES[series][1]))

# Accented capitals live in the game font in place of punctuation the questions never use. Answers are typed on
# an A-Z keyboard and shown in another font, so they lose their accents.
ACCENTS = {'É': '#', 'È': '(', 'Ê': ')', 'À': '+', 'Ç': '/', 'Ù': ';', 'Â': '=', 'Î': '[', 'Ô': ']', 'Û': '^'}
UNACCENT = dict(zip('ÉÈÊËÀÂÄÇÎÏÔÖÙÛÜŸ', 'EEEEAAACIIOOUUUY')); UNACCENT.update({'Œ': 'OE', 'Æ': 'AE'})

def question_text(q, language='fr'):
    """{'q': ..., 'answers': [[text, points], ...]} -> the game's one-line form. '/' separates accepted variants;
    a lower-case letter is kept only with "keep_case" (the original marks some answer letters this way).
    In French the accented capitals are drawn over punctuation; English keeps that punctuation and has no accents."""
    up = lambda s: ''.join(c if c.islower() and q.get('keep_case') else c.upper() for c in s)
    plain = lambda s: ''.join(UNACCENT.get(c, c) for c in s)
    if language == 'en':
        assert not any(c in UNACCENT for c in up(q['q'])), 'pas de lettre accentuée en anglais : %s' % q['q']
        question = up(q['q'])
    else:
        question = ''.join(ACCENTS.get(c) or UNACCENT.get(c, c) for c in up(q['q']))
    return question + ''.join('%%%d@%s' % (pts, plain(up(a)).replace('/', '\\')) for a, pts in q['answers'])

def question_dict(text):
    q, *answers = text.split('%')
    back = {v: k for k, v in ACCENTS.items()}
    if any(c in back for c in q): q = ''.join(back.get(c, c) for c in q)
    out = {'q': q, 'answers': [[a.partition('@')[2].replace('\\', '/'), int(a.partition('@')[0])] for a in answers]}
    if any(c.islower() for c in text): out['keep_case'] = True
    return out

FONT_GAME = 0x35C44                                    # 2bpp, tile = character code - 0x20

def patch_accent_glyphs(rom):
    """draw each accented capital from its plain letter: the letter squeezed to six rows under a two-row accent
    (or, for the cedilla, six rows above it)"""
    def get(ch):
        b = rom[FONT_GAME + (ord(ch) - 0x20) * 16:][:16]
        return [[((b[y*2] >> (7-x)) & 1) | (((b[y*2+1] >> (7-x)) & 1) << 1) for x in range(8)] for y in range(8)]
    marks = {'acute': [(5, 0), (4, 1)], 'grave': [(3, 0), (4, 1)], 'circumflex': [(4, 0), (3, 1), (5, 1)], 'cedilla': [(4, 6), (3, 7)]}
    kinds = {'É': 'acute', 'È': 'grave', 'À': 'grave', 'Ù': 'grave', 'Ç': 'cedilla'}
    for ch, slot in ACCENTS.items():
        base = get(UNACCENT[ch]); kind = kinds.get(ch, 'circumflex')
        ink = max(set(v for r in base for v in r if v), key=[v for r in base for v in r].count)
        if kind == 'cedilla': g = [base[y] for y in (0, 1, 2, 4, 5, 6)] + [[0] * 8, [0] * 8]
        else: g = [[0] * 8, [0] * 8] + [base[y] for y in (0, 2, 3, 4, 6, 7)]
        for x, y in marks[kind]: g[y][x] = ink
        b = bytearray(16)
        for y in range(8):
            for x in range(8):
                if g[y][x] & 1: b[y*2] |= 0x80 >> x
                if g[y][x] & 2: b[y*2+1] |= 0x80 >> x
        at = FONT_GAME + (ord(slot) - 0x20) * 16; rom[at:at+16] = b

def fit_token_table(rom, orig, texts):
    """keep the game's own letter table when it can spell everything; otherwise write one fitted to the theme"""
    try:
        for s in texts: F.encode(orig, s)
        return False
    except ValueError:
        F.write_tables(rom, F.best_tokens(texts)); return True

def patch_questions(rom, orig, questions, series='A', language='fr'):
    """Lay the questions out back to back from the start of the series' area. The game finds an entry's bank
    from its slot number alone, so slots past the last question cycle through the entries of the last bank used."""
    tab, slots, start, bank0 = SERIES[series]; limit = series_end(orig, series)
    questions = questions[:slots]; pos, where = start, []
    for q in questions:
        text = question_text(q, language)
        assert F.ENTRY.match(text), 'question illisible : %s' % text
        enc = F.encode(bytes(rom), text); where.append(pos)
        assert pos + len(enc) <= limit, 'trop de questions : la série %s est pleine à la question %d' % (series, len(where))
        rom[pos:pos+len(enc)] = enc; pos += len(enc)
    bank = lambda a: (a - start) // 0x8000
    tail = [a for a in where if bank(a) == bank(where[-1])]
    where += [tail[i % len(tail)] for i in range(slots - len(where))]
    for i, a in enumerate(where): struct.pack_into('<H', rom, tab + 2*i, a & 0x7FFF)
    firsts = [next((i for i, a in enumerate(where) if bank(a) >= k), 0xFFFF) for k in (1, 2, 3)]
    if series == 'A': struct.pack_into('<3H', rom, F.BANK_THR, *firsts)
    else:
        assert orig[B_THR-1:B_THR+2] == b'\xc9\xe6\x01', 'second-series bank test not where expected'
        struct.pack_into('<H', rom, B_THR, firsts[0])

def extract_questions(orig):
    return {name: [question_dict(F.decode(orig, F.entry_offset(orig, s, i))[0]) for i in range(SERIES[s][1])]
            for name, s in (('main', 'A'), ('fast_money', 'B'))}

# ---------------------------------------------------------------- interface texts
import re
TEXT = re.compile(rb"[A-Z0-9 ,.'!?*:<>_\-]{5,}")

def find_texts(orig):
    """plain-text runs in the program bank: menus, messages, credits. {offset: text}"""
    out = {}
    for m in TEXT.finditer(orig, 0, 0x8000):
        s = m.group().decode()
        if NAMES_PTR <= m.start() < NAMES_END: continue    # the family names have their own key
        if sum(c.isalpha() for c in s) >= 4 and len(set(s.strip())) >= 4 and s.strip() == s.strip('-_<>*:'):
            out[m.start()] = s
    return out

NAMES, NAMES_END, NAMES_PTR = 0x2FA1, 0x2FDA, 0x2F91      # eight computer family names, NUL-terminated, and their pointers

def extract_names(orig):
    return [orig[0x8000 * 0 + (p & 0x7FFF):].split(b'\0')[0].decode() for p in struct.unpack_from('<8H', orig, NAMES_PTR)]

def patch_names(rom, names):
    """the eight names share %d characters in all; the game shows about ten per name"""
    names = [''.join(UNACCENT.get(c, c) for c in n.upper()) for n in names]
    assert len(names) == 8 and all(n.isalpha() and len(n) <= 10 for n in names), 'huit noms, en lettres seulement, dix au plus'
    blob = b''; ptrs = []
    for n in names: ptrs.append(0x8000 | (NAMES + len(blob))); blob += n.encode() + b'\0'
    assert len(blob) <= NAMES_END - NAMES, 'noms des familles trop longs ensemble : %d caractères, place pour %d' % (len(blob) - 8, NAMES_END - NAMES - 8)
    rom[NAMES:NAMES + len(blob)] = blob; struct.pack_into('<8H', rom, NAMES_PTR, *ptrs)

def patch_texts(rom, orig, texts):
    """a text may be no longer than the one it replaces; shorter ones are padded with spaces"""
    known = find_texts(orig)
    for key, new in texts.items():
        at = int(key, 16); old = known.get(at); assert old is not None, 'pas de texte à %s' % key
        new = new.upper()
        assert len(new) <= len(old), 'texte à %s trop long : %d caractères, place pour %d' % (key, len(new), len(old))
        assert TEXT.fullmatch(new.ljust(5).encode()), 'caractères que le jeu ne connaît pas dans %r' % new
        rom[at:at+len(old)] = new.ljust(len(old)).encode()

# ---------------------------------------------------------------- studio sign (4bpp tiles)
SIGN, SIGN_COLOURS = 0x60000 + (10*32 + 14) * 32, {'.': 9, '#': 8, '+': 5}

def patch_sign(rom, grid):
    assert len(grid) == 8 and all(len(r) == 32 for r in grid), 'l\'enseigne doit faire 32x8'
    for t in range(4):
        b = bytearray(32)
        for y in range(8):
            for x in range(8):
                v = SIGN_COLOURS[grid[y][t*8 + x]]
                for p in range(4):
                    if v >> p & 1: b[(p//2)*16 + y*2 + (p & 1)] |= 0x80 >> x
        rom[SIGN + t*32: SIGN + t*32 + 32] = b

# ---------------------------------------------------------------- title logo lettering (2bpp, 8 frames)
L_START, L_END, L_FREE_END, L_TILES = 0x5F856, 0x5FD82, 0x60000, 0x38000
L_ORIGIN = (71, 77)                                   # where logo.txt's top-left sits in the 256x256 frame
INK, SHADOW, LIGHT = 3, 1, 2

def logo_stream(rom):
    s = []; i = L_START
    while len(s) < 8 * 1024:
        w = struct.unpack_from('<H', rom, i)[0]
        if w == 0: s += [0] * struct.unpack_from('<H', rom, i + 2)[0]; i += 4
        else: s.append(w); i += 2
    assert len(s) == 8 * 1024, 'lettering stream not where expected'
    return s

def logo_frame(rom, words):
    px = [[0] * 256 for _ in range(256)]
    for k, w in enumerate(words):
        if w:
            b = rom[L_TILES + (w & 0x3FF)*16: L_TILES + (w & 0x3FF)*16 + 16]
            for y in range(8):
                yy = 7 - y if w & 0x8000 else y
                for x in range(8):
                    xx = 7 - x if w & 0x4000 else x
                    px[(k//32)*8 + y][(k % 32)*8 + x] = ((b[yy*2] >> (7-xx)) & 1) | (((b[yy*2+1] >> (7-xx)) & 1) << 1)
    return px

def bbox(px):
    ys = [y for y, r in enumerate(px) if any(r)]; xs = [x for r in px for x, v in enumerate(r) if v]
    return (min(xs), min(ys), max(xs), max(ys)) if ys else None

def side_extents(px):
    """ink top/bottom measured on the left and right quarter of the bounding box"""
    x0, y0, x1, y1 = bbox(px); q = max(2, (x1 - x0 + 1) // 4)
    def ext(a, b):
        ys = [y for y in range(y0, y1+1) if any(px[y][a:b])]
        return ys[0], ys[-1]
    return (x0, x1), ext(x0, x0+q), ext(x1-q+1, x1+1)

def warp(master, mgeo, tgeo):
    """paint master onto a 256x256 frame so its side extents land on the target's"""
    (mx0, mx1), (mlt, mlb), (mrt, mrb) = mgeo
    (tx0, tx1), (tlt, tlb), (trt, trb) = tgeo
    out = [[0] * 256 for _ in range(256)]
    tw, mw = tx1 - tx0 + 1, mx1 - mx0 + 1
    lerp = lambda a, b, t: a + (b - a) * t
    for X in range(tx0, tx1 + 1):
        t0, t1 = (X - tx0) / tw, (X + 1 - tx0) / tw
        ua, ub = mx0 + t0 * mw, mx0 + t1 * mw
        e = ((t0 + t1) / 2 - 0.125) / 0.75             # 0 at the left-quarter centre, 1 at the right
        ttop, tbot = lerp(tlt, trt, e), lerp(tlb, trb, e) + 1
        mtop, mbot = lerp(mlt, mrt, e), lerp(mlb, mrb, e) + 1
        k = (mbot - mtop) / (tbot - ttop)
        for Y in range(max(0, int(ttop) - 3), min(256, int(tbot) + 4)):
            va, vb = mtop + (Y - ttop) * k, mtop + (Y + 1 - ttop) * k
            cov = [0.0] * 4; tot = 0.0
            for v in range(int(va), int(vb - 1e-9) + 1):
                if not 0 <= v < 256: continue
                wy = min(vb, v + 1) - max(va, v)
                for u in range(int(ua), int(ub - 1e-9) + 1):
                    if 0 <= u < 256:
                        a = wy * (min(ub, u + 1) - max(ua, u)); cov[master[v][u]] += a; tot += a
            if tot <= 0: continue
            ink, sh = (cov[INK] + cov[LIGHT]) / tot, cov[SHADOW] / tot
            if ink >= 0.34: out[Y][X] = LIGHT if cov[LIGHT] > cov[INK] else INK
            elif ink + sh >= 0.5: out[Y][X] = SHADOW
    return out

def flips(t):
    h = tuple(tuple(reversed(r)) for r in t)
    return ((t, 0), (h, 0x4000), (tuple(reversed(t)), 0x8000), (tuple(reversed(h)), 0xC000))

def patch_logo(rom, grid):
    old = logo_stream(rom)
    frames = [logo_frame(rom, old[f*1024:(f+1)*1024]) for f in range(8)]
    slots = sorted({w & 0x3FF for w in old if w})      # tile numbers only this animation uses
    master = [[0] * 256 for _ in range(256)]
    for y, row in enumerate(grid):
        for x, ch in enumerate(row): master[L_ORIGIN[1] + y][L_ORIGIN[0] + x] = '.#+o'.index(ch)
    mgeo = side_extents(frames[0])                     # warp reference = the ORIGINAL face-on frame
    new = [master if f == 0 else warp(master, mgeo, side_extents(frames[f])) if bbox(frames[f]) else None
           for f in range(8)]
    def build(tol):
        """tol = max differing pixels for two tiles to share a slot (0 = exact)"""
        bank, words = {}, []
        for f, px in enumerate(new):
            attr = max({w & 0x3C00 for w in old[f*1024:(f+1)*1024] if w} or {0x2000})
            for k in range(1024):
                r, c = divmod(k, 32)
                t = tuple(tuple(px[r*8 + y][c*8:c*8 + 8]) for y in range(8)) if px else ()
                if not t or not any(map(any, t)): words.append(0); continue
                hit = next(((bank[v], fl) for v, fl in flips(t) if v in bank), None)
                if not hit and tol:
                    for v, fl in flips(t):
                        fv = sum(v, ())
                        near = next((n for b, n in bank.items()
                                     if sum(a != z for a, z in zip(sum(b, ()), fv)) <= tol), None)
                        if near is not None: hit = (near, fl); break
                if not hit: bank[t] = len(bank); hit = (bank[t], 0)
                words.append((hit[0], hit[1] | attr))
        return bank, words
    tol = 0
    while True:                                        # ponytail: lossy tile sharing; hand-draw frames if it shows
        bank, words = build(tol)
        if len(bank) <= len(slots): break
        tol += 1
    words = [slots[w[0]] | w[1] if w else 0 for w in words]
    for t, n in bank.items():
        b = bytearray(16)
        for y in range(8):
            for x in range(8):
                if t[y][x] & 1: b[y*2] |= 0x80 >> x
                if t[y][x] & 2: b[y*2 + 1] |= 0x80 >> x
        rom[L_TILES + slots[n]*16: L_TILES + slots[n]*16 + 16] = b
    out = []; i = 0
    while i < len(words):                              # blank runs are stored as (0, count)
        if words[i] == 0:
            j = i
            while j < len(words) and words[j] == 0: j += 1
            out += [0, j - i]; i = j
        else: out.append(words[i]); i += 1
    data = struct.pack('<%dH' % len(out), *out)
    assert L_START + len(data) <= L_FREE_END and all(b == 0xFF for b in rom[L_END:L_START + len(data)]), 'logo trop complexe'
    rom[L_START:L_START + len(data)] = data
    return tol, len(bank), len(slots)

# ---------------------------------------------------------------- music
Q = 120                                                # ticks per quarter note
BAR = 4 * Q

def vlq(v):
    out = [v & 0x7F]; v >>= 7
    while v: out.insert(0, v & 0x7F | 0x80); v >>= 7
    return bytes(out)

def melody_voices(text):
    """'C4 D4:2 R G4:.5' -> one voice: [(start, length, note)], C4 = note 48 as the game counts"""
    notes, pos = [], 0
    for tok in text.split():
        name, _, q = tok.partition(':'); step = int(float(q or 1) * Q)
        if name.upper() != 'R': notes.append((pos, int(step * .8), M.NOTES.index(name[:-1].upper()) + 12 * int(name[-1])))
        pos += step
    return {None: [notes]}, pos, None

def midi_voices(path):
    """Standard MIDI file -> ({track name or None: [voices]}, length in ticks, bpm). A voice is one (track, channel):
    [(start, length, note)]. Drums (channel 10) are dropped unless the track is named "track N" (our own exports).
    Notes are lowered one octave: MIDI calls middle C 60, the game 48."""
    d = open(path, 'rb').read(); assert d[:4] == b'MThd', 'pas un fichier MIDI'
    ntrk, div = struct.unpack_from('>HH', d, 10); assert not div & 0x8000, 'temps SMPTE non pris en charge'
    p, voices, names, bpm, end = 14, {}, {}, None, 0
    def varlen(p):
        v = 0
        while True:
            c = d[p]; p += 1; v = v << 7 | c & 0x7F
            if c < 0x80: return v, p
    for trk in range(ntrk):
        assert d[p:p+4] == b'MTrk'; stop = p + 8 + struct.unpack_from('>I', d, p + 4)[0]; p += 8
        tick, status, on = 0, 0, {}
        while p < stop:
            dt, p = varlen(p); tick += dt; end = max(end, tick * Q // div)   # the end-of-track marker sets the loop length
            if d[p] >= 0x80: status = d[p]; p += 1
            if status == 0xFF:                          # meta: type, length, data
                kind = d[p]; ln, p = varlen(p + 1)
                if kind == 0x51 and bpm is None: bpm = 60000000 / int.from_bytes(d[p:p+3], 'big')
                if kind == 0x03: names[trk] = d[p:p+ln].decode('latin1')
                p += ln
            elif status in (0xF0, 0xF7): ln, p = varlen(p); p += ln
            else:
                kind, ch = status & 0xF0, status & 0x0F
                n, v = d[p], d[p+1] if kind not in (0xC0, 0xD0) else 0; p += 1 if kind in (0xC0, 0xD0) else 2
                t = tick * Q // div
                if kind == 0x90 and v: on.setdefault((ch, n), []).append((t, v))   # the same note may be struck again while held
                elif kind in (0x80, 0x90) and on.get((ch, n)):  # velocity 1 marks the game's zero-length notes
                    held = on[ch, n]; k = next((i for i, (_, v1) in enumerate(held) if v1 == 1), 0)
                    s, vel = held.pop(k); voices.setdefault((trk, ch), []).append((s, 0 if vel == 1 else max(1, t - s), max(0, n - 12)))
        p = stop
    out = {}
    for (trk, ch), v in voices.items():
        name = names.get(trk) if re.fullmatch(r'track \d+', names.get(trk, '')) else None
        if ch == 9 and name is None: continue
        out.setdefault(name, []).append(sorted(v))
    return out, end, bpm

def track_patterns(notes, total):
    """One voice -> the game's patterns, cut at bar lines wherever no note straddles one, so repeated bars are
    stored once. Notes sharing a start become a chord: every note but the last gets step 0."""
    ev, pos = [], 0                                    # (time, bytes)
    for i, (s, ln, n) in enumerate(notes):
        if s > pos: ev.append((pos, s - pos, None)); pos = s
        nxt = notes[i+1][0] if i + 1 < len(notes) else total
        ev.append((pos, nxt - pos, bytes([n]) + vlq(ln))); pos = nxt
    if pos < total: ev.append((pos, total - pos, None))
    pats, cur = [], b''
    for at, step, head in ev:
        while head is None and step > 0:               # a rest: split it at every bar line it crosses
            room = BAR - at % BAR if at % BAR or step > BAR else step
            room = min(room, step) if at % BAR else min(BAR, step)
            cur += b'\xEB' + vlq(room); at += room; step -= room
            if at % BAR == 0: pats.append(cur); cur = b''
        if head is not None:
            cur += head + vlq(step)
            if (at + step) % BAR == 0 and step: pats.append(cur); cur = b''
    if cur: pats.append(cur)
    return [b'\x01\x00' + p + b'\xE8' for p in pats]

def song_timeline(sg):
    """parsed song -> per track [(start, length, note)] and the length in ticks"""
    out, total = [], 0
    for t in sg['tracks']:
        notes, pos = [], 0
        for _, wait, evs, _ in t:
            pos += wait
            for ev in evs:
                if ev[0] == 'note': notes.append((pos, ev[2], ev[1])); pos += ev[3]
                elif ev[0] == 'rest': pos += ev[1]
        out.append(notes); total = max(total, pos)
    return out, total

def build_song(header, nt, per_track, total):
    """header bytes + one note list per track -> song bytes"""
    end = b'\x01\x00\xEB\x00\xE3\x00\xE8'              # the closing pattern original tracks share
    lists = [track_patterns(v, total) + [end] for v in per_track]
    table = 2 * sum(len(l) for l in lists); body = b''; where = {}
    for l in lists:                                     # track 0's first pattern lands first, as in the original
        for pat in l:
            if pat not in where: where[pat] = table + len(body); body += pat
    hl = len(header); out = header; at = hl + 2 * nt
    for l in lists: out += struct.pack('<H', at); at += 2 * len(l)
    for l in lists: out += struct.pack('<%dH' % len(l), *[where[pat] for pat in l])
    return out + body

def patch_music(rom, orig, songs, theme_dir='.'):
    """songs: {number: MIDI file name or one-voice melody}. The whole song block is laid out again, so a song
    may grow as long as the block still fits where the original one was."""
    spans = M.songs(orig); blobs = [bytes(orig[s:e]) for s, e in spans]; report = []
    for num, src in songs.items():
        s, e = spans[int(num)]; sg = M.parse_song(orig, s)
        hl, nt = struct.unpack_from('<HB', orig, s); header = bytearray(orig[s:s + hl])
        voices, total, bpm = midi_voices(os.path.join(theme_dir, src)) if src.lower().endswith('.mid') else melody_voices(src)
        named = {int(k.split()[1]): v for k, v in voices.items() if k}
        if named:                                       # one of our own exports: track N goes back to track N
            per_track = [sorted(n for v in named.get(k, []) for n in v) for k in range(nt)]; used = len(named)
        else:
            # the theme's highest voice goes to the song's highest pitched track, and so on down;
            # tracks that only ever played one or two pitches are percussion and stay silent
            loose = sorted(voices.get(None, []), key=lambda v: -statistics.mean(n for _, _, n in v))
            pitches = [[n for _, _, n in tr] for tr in song_timeline(sg)[0]]
            pitched = sorted((k for k in range(nt) if len(set(pitches[k])) > 2), key=lambda k: -statistics.mean(pitches[k]))
            if len(loose) == 1: pitched.sort(key=lambda k: (-len(set(pitches[k])), -statistics.mean(pitches[k])))
            assign = dict(zip(pitched, loose)); per_track = [assign.get(k, []) for k in range(nt)]; used = len(assign)
        if bpm: header[5] = max(1, min(255, round(bpm / 2)))   # ponytail: tempo byte = BPM/2 is a guess from the originals (65, 50)
        blobs[int(num)] = build_song(bytes(header), nt, per_track, total)
        report.append('morceau %s : %d piste(s), %d octets (contre %d)' % (num, used, len(blobs[int(num)]), e - s))
    table = 4 + 2 * len(blobs); offs = []; at = table - 2            # offsets count from the song-count word
    for b in blobs: offs.append(at); at += len(b)
    block = struct.pack('<HH%dH' % len(blobs), at + 2, len(blobs), *offs) + b''.join(blobs)
    room = spans[-1][1] - M.TABLE
    assert len(block) <= room, 'musique trop longue : %d octets, place pour %d' % (len(block), room)
    rom[M.TABLE:M.TABLE + len(block)] = block
    return report

def extract_midi(orig, number, path):
    """one song -> a MIDI file whose tracks are named "track N" so it can be put back unchanged"""
    s, _ = M.songs(orig)[number]; sg = M.parse_song(orig, s); tracks, total = song_timeline(sg)
    def chunk(events):                                  # [(tick, bytes)] -> MTrk
        out, last = b'', 0
        for tick, data in sorted(events, key=lambda e: e[0]): out += vlq(tick - last) + data; last = tick
        return b'MTrk' + struct.pack('>I', len(out)) + out
    eot = b'\xFF\x2F\x00'
    chunks = [chunk([(0, b'\xFF\x51\x03' + (60000000 // (sg['tempo'] * 2)).to_bytes(3, 'big')), (total, eot)])]
    for k, notes in enumerate(tracks):
        ch = k if k < 9 else k + 1; name = ('track %d' % k).encode()
        ev = [(0, b'\xFF\x03' + bytes([len(name)]) + name), (0, bytes([0xC0 | ch, sg['voices'][min(k, len(sg['voices']) - 1)][2] & 0x7F]))]
        for i, (start, ln, n) in enumerate(notes):
            ev += [(start, bytes([0x90 | ch, min(127, n + 12), 100 if ln else 1])), (start + max(ln, 1), bytes([0x80 | ch, min(127, n + 12), 0]))]
        chunks.append(chunk(sorted(ev + [(total, eot)], key=lambda e: (e[0], e[1][0] & 0xF0 != 0x80))))
    open(path, 'wb').write(b'MThd' + struct.pack('>IHHH', 6, 1, len(chunks), Q) + b''.join(chunks))

# ---------------------------------------------------------------- pictures (PNG -> character grid)
def read_png(path):
    """-> (width, height, [(r, g, b, a)]) for 8-bit non-interlaced PNGs of any colour type"""
    d = open(path, 'rb').read(); assert d[:8] == b'\x89PNG\r\n\x1a\n', 'pas un PNG'
    p, idat, pal, trns = 8, b'', None, b''
    while p < len(d):
        ln, kind = struct.unpack_from('>I4s', d, p); body = d[p+8:p+8+ln]; p += 12 + ln
        if kind == b'IHDR': w, h, depth, ctype, _, _, lace = struct.unpack('>IIBBBBB', body)
        elif kind == b'PLTE': pal = body
        elif kind == b'tRNS': trns = body
        elif kind == b'IDAT': idat += body
    assert depth == 8 and lace == 0, 'seuls les PNG 8 bits non entrelacés sont pris en charge'
    n = {0: 1, 2: 3, 3: 1, 4: 2, 6: 4}[ctype]; raw = zlib.decompress(idat); prev = bytearray(w * n); px = []
    for y in range(h):
        f = raw[y * (w*n + 1)]; row = bytearray(raw[y * (w*n + 1) + 1:(y + 1) * (w*n + 1)])
        for i in range(w * n):                         # undo the per-row filter
            a = row[i-n] if i >= n else 0; b = prev[i]; c = prev[i-n] if i >= n else 0
            if f == 1: row[i] = (row[i] + a) & 255
            elif f == 2: row[i] = (row[i] + b) & 255
            elif f == 3: row[i] = (row[i] + (a + b) // 2) & 255
            elif f == 4:
                pa, pb, pc = abs(b - c), abs(a - c), abs(a + b - 2*c)
                row[i] = (row[i] + (a if pa <= pb and pa <= pc else b if pb <= pc else c)) & 255
        prev = row
        for x in range(w):
            v = row[x*n:x*n + n]
            if ctype == 0: px.append((v[0], v[0], v[0], 255))
            elif ctype == 2: px.append((v[0], v[1], v[2], 255))
            elif ctype == 3: px.append(tuple(pal[v[0]*3:v[0]*3 + 3]) + (trns[v[0]] if v[0] < len(trns) else 255,))
            elif ctype == 4: px.append((v[0], v[0], v[0], v[1]))
            else: px.append(tuple(v))
    return w, h, px

def picture_grid(path, W, H, shades):
    """Fit a PNG into WxH characters. Background = transparent pixels if there are any, else the top-left colour.
    shades = characters from darkest to lightest for everything else, e.g. '#o' (dark shadow, light ink)."""
    w, h, px = read_png(path)
    bg = None if any(c[3] < 128 for c in px) else px[0]   # transparency wins over the top-left rule
    lum = lambda c: (299*c[0] + 587*c[1] + 114*c[2]) / 255000
    def cls(c):
        if c[3] < 128 or (bg and max(abs(c[i] - bg[i]) for i in range(3)) < 24): return '.'
        return shades[min(len(shades) - 1, int(lum(c) * len(shades)))]
    k = min(W / w, H / h); nw, nh = max(1, round(w * k)), max(1, round(h * k))   # keep proportions, centre
    ox, oy = (W - nw) // 2, (H - nh) // 2
    grid = [['.'] * W for _ in range(H)]
    for Y in range(nh):
        for X in range(nw):
            x0, x1 = X * w // nw, max(X * w // nw + 1, (X + 1) * w // nw)
            y0, y1 = Y * h // nh, max(Y * h // nh + 1, (Y + 1) * h // nh)
            box = [cls(px[y * w + x]) for y in range(y0, y1) for x in range(x0, x1)]
            solid = [c for c in box if c != '.']
            if len(solid) * 2 >= len(box): grid[oy + Y][ox + X] = max(set(solid), key=solid.count)
    return [''.join(r) for r in grid]

def load_grid(path, kind):
    if not path.lower().endswith('.png'): return open(path).read().split()
    if kind == 'logo': return picture_grid(path, 119, 66, '#o')          # dark = shadow, light = ink
    rows = [list(r) for r in picture_grid(path, 32, 8, '#')]              # sign: one ink colour...
    for r in rows:                                                        # ...plus the game's 1-pixel drop shadow
        for x in range(31, 0, -1):
            if r[x] == '.' and r[x-1] == '#': r[x] = '+'
    return [''.join(r) for r in rows]

# ---------------------------------------------------------------- contestants (packed sprites)
# Five scene blocks hold the people shown beside the question. For each, a table lists animation frames:
# (pointer, flags) pairs, then the frames, each a grid of 16x16 sprites as (tile number, attributes) words.
SCENES = ((0x20000, 0x6C656), (0x30609, 0x6C7C2), (0x31D69, 0x6C912), (0x3316E, 0x6CA42), (0x34784, 0x6CBA2))
CONTESTANT_PALETTES = ((4, 0xEA80), (5, 0xEAA0))        # sprite palettes only the replaced contestants used; palette 0 also colours the family line-up

def picture_rgb(path, W, H):
    """PNG fitted into WxH, proportions kept, centred -> rows of (r, g, b) or None where transparent"""
    w, h, px = read_png(path)
    k = min(W / w, H / h); nw, nh = max(1, round(w * k)), max(1, round(h * k)); ox, oy = (W - nw) // 2, (H - nh) // 2
    out = [[None] * W for _ in range(H)]
    for Y in range(nh):
        for X in range(nw):
            box = [px[y * w + x] for y in range(Y * h // nh, max(Y * h // nh + 1, (Y + 1) * h // nh))
                   for x in range(X * w // nw, max(X * w // nw + 1, (X + 1) * w // nw))]
            solid = [c for c in box if c[3] >= 128]
            if len(solid) * 2 >= len(box): out[oy + Y][ox + X] = tuple(sum(c[i] for c in solid) // len(solid) for i in range(3))
    return out

def quantize(rows, n=15):
    """-> (palette of n (r, g, b), rows of colour indices 1..n, 0 = transparent); crude k-means on 5-bit colours"""
    pts = [tuple(v >> 3 for v in c) for r in rows for c in r if c]
    seeds = sorted(set(pts), key=pts.count, reverse=True)
    pal = [seeds[i * max(1, len(seeds) // n) % len(seeds)] for i in range(n)] if seeds else [(0, 0, 0)] * n
    near = lambda c: min(range(n), key=lambda i: sum((a - b) ** 2 for a, b in zip(c, pal[i])))
    for _ in range(8):
        groups = [[] for _ in range(n)]
        for c in pts: groups[near(c)].append(c)
        pal = [tuple(sum(c[i] for c in g) // len(g) for i in range(3)) if g else pal[k] for k, g in enumerate(groups)]
    return pal, [[near(tuple(v >> 3 for v in c)) + 1 if c else 0 for c in r] for r in rows]

def scene_frames(rom, table):
    """-> [(frame offset, width, height)] ; the pair list ends where the first frame begins"""
    first = 0x60000 + struct.unpack_from('<H', rom, table)[0]; out = []
    for p in range(table, first, 4):
        ptr, flags = struct.unpack_from('<HH', rom, p)
        assert flags >> 8 == 0xD0, 'scene table not where expected'
        out.append((0x60000 + ptr, (flags & 0x0F) + 1, (flags >> 5 & 3) + 1))
    return out

PERSON_POSES, OVERLAY_POSES = ((4, 5), (6, 7), (16, 17), (18, 19)), range(8, 16)   # positions in a scene's pose list

def tile_at(c, tx, ty):
    """byte offset, in a packed sprite block, of the 8x8 tile (tx, ty) of 16x16 sprite c"""
    return (c & 0x100) * 0x20 + ((c + tx + 16 * ty) & 0xFF) * 32

def draw_sprite(data, c, pix, j):
    """draw 16x16 sprite j of a 32-wide grid of colour indices (two sprites a row) into sprite c of a block"""
    for ty in range(2):
        for tx in range(2):
            b = bytearray(32)
            for y in range(8):
                for x in range(8):
                    v = pix[(j // 2) * 16 + ty * 8 + y][(j % 2) * 16 + tx * 8 + x]
                    for pl in range(4):
                        if v >> pl & 1: b[(pl // 2) * 16 + y * 2 + (pl & 1)] |= 0x80 >> x
            if tile_at(c, tx, ty) + 32 <= len(data): data[tile_at(c, tx, ty):tile_at(c, tx, ty) + 32] = b

def patch_contestants(rom, paths):
    """paths = [left picture, right picture] (or one picture for both). Each scene holds four people, two poses
    each: the first is always the family answering on the left, the other three are looks of the family on the
    right. Each picture is shrunk to 32x64 and gets its own 15 colours. The game mirrors the right-hand
    contestant, so that picture is stored mirrored to appear as supplied. Overlay layers are switched off.
    Seen in play: family 1 on the left, family 2 on the right; the two other right-hand looks are inferred."""
    import ffpack as K
    paths = list(paths); n = len(paths); assert 1 <= n <= 2
    which = lambda person: min(person, n - 1)             # person 0 -> left picture, persons 1-3 -> right picture
    rgb = [picture_rgb(f, 32, 64) for f in paths]; pix = []
    if n == 2: rgb[1] = [row[::-1] for row in rgb[1]]
    for (number, where), rows in zip(CONTESTANT_PALETTES, rgb):
        pal, idx = quantize(rows); pix.append(idx)
        struct.pack_into('<16H', rom, where, 0, *[b << 10 | g << 5 | r for r, g, b in pal])
    for block, table in SCENES:
        data, end, _ = K.unpack(rom, block); data = bytearray(data)
        frames = scene_frames(rom, table); assert len(frames) == 20, 'unexpected pose list in scene %05x' % block
        old = []
        for k in (k for person in PERSON_POSES for k in person):
            off, w, h = frames[k]
            for x in struct.unpack_from('<%dH' % (w * h), rom, off):
                if x and x & 0x1FF not in old: old.append(x & 0x1FF)   # each sprite once, even if a pose repeats it
        spare = [c for c in old if tile_at(c, 1, 1) + 32 <= len(data)]
        assert len(spare) >= 8 * n, 'not enough sprites in scene %05x' % block
        shared = [spare[8*i:8*i + 8] for i in range(n)]    # eight sprites per picture, shared by all its poses
        for k, (off, w, h) in enumerate(frames):
            person = next((i for i, poses in enumerate(PERSON_POSES) if k in poses), None)
            if k in OVERLAY_POSES: words = [0] * (w * h)
            elif person is not None and w == 2:           # shorter poses show the top rows
                words = [c | CONTESTANT_PALETTES[which(person)][0] << 9 for c in shared[which(person)][:w * h]]
            else: continue                                # the host, and one-off pieces
            struct.pack_into('<%dH' % (w * h), rom, off, *words)
        for c in old:                                     # blank everything the old people used...
            for tx in (0, 1):
                for ty in (0, 1):
                    if tile_at(c, tx, ty) + 32 <= len(data): data[tile_at(c, tx, ty):tile_at(c, tx, ty) + 32] = bytes(32)
        for i, chars in enumerate(shared):                # ...then draw the pictures
            for j, c in enumerate(chars): draw_sprite(data, c, pix[i], j)
        new = K.pack(bytes(data), rom[block:block+32])
        assert len(new) <= end - block, 'images trop détaillées pour la scène %05x (%d > %d octets)' % (block, len(new), end - block)
        rom[block:block+len(new)] = new

# ---------------------------------------------------------------- theme families (ADR-0008, arc42 section 8)
# Select position -> (line-up block, its pose table, person k in every scene block, sprite colour row). The theme's
# family keeps one row on every screen; rows 2 and 6 are free there, so families 0 and 2 leave row 0, which they shared.
FAMILIES = ((0x3A710, 0x6BEBA, 0, 2), (0x13B00, 0x6C0B0, 2, 4), (0x1CFC0, 0x6C292, 1, 6), (0x5D78B, 0x6C484, 3, 5))
LINEUP_REST, LINEUP_GESTURES = 4, (9, 14, 19, 24)        # line-up person p: at rest pose 4 + p, gestures 9 + p ...
OVERLAYS_OF = ((8, 9), (12, 13), (10, 11), (14, 15))     # face-off overlay poses of person k
# Each family also draws arms and jacket edges in background layer 1, from its own tile set, copied to video memory
# as is: tiles 0-0x4E (frames, the letter grid) are shared, the rest is the family's bodies, at rest and clapping.
FAMILY_BACKS = ((0x3CFC7, 308), (0x64680, 376), (0x22C00, 351), (0x690C0, 367))   # Select position -> (tile set, tiles)
BACK_PEOPLE = 0x4F
LINEUP_SHEETS = ('lineup_3', 'lineup_1', 'lineup_2', 'lineup_4')   # Select position -> its sheet in "tiles"
LINEUP_HEIGHTS = ((3, 4, 3, 4, 4), (3, 4, 3, 4, 3), (3, 4, 3, 4, 3), (3, 4, 3, 2, 3))   # rest pose of each person, in
                                                         # 16-pixel sprites: the line-up shows the top 16 h rows
ABOVE_DESK = 3                                           # sprite rows of a line-up person above the desk; the
                                                         # game draws the taller ones over it, so they stop there
SPRITE_ROWS = 0xEA00                                     # sprite row r's 16 colours at 0xEA00 + 32 r

def family_pictures(paths):
    """five portraits -> (15 colours shared by the family, five 32x64 grids of colour indices, 0 = transparent)"""
    rgb = [picture_rgb(f, 32, 64) for f in paths]
    pal, idx = quantize([row for rows in rgb for row in rows])
    return pal, [idx[64 * i:64 * i + 64] for i in range(len(paths))]

def frame_words(rom, frame):
    off, w, h = frame
    return list(struct.unpack_from('<%dH' % (w * h), rom, off))

def repack(rom, orig, block, data, what, drawn):
    """pack a block back in place, refusing it when it outgrows the original's space. drawn = {portrait: its sprites};
    the refusal names the portrait whose sprites cost the most bytes"""
    import ffpack as K
    pack = lambda d: K.pack(bytes(d), rom[block:block + 32])
    new = pack(data); room = K.unpack(orig, block)[1] - block
    if len(new) > room:
        def without(chars):
            d = bytearray(data)
            for c in chars:
                for tx in (0, 1):
                    for ty in (0, 1):
                        if tile_at(c, tx, ty) + 32 <= len(d): d[tile_at(c, tx, ty):tile_at(c, tx, ty) + 32] = bytes(32)
            return len(new) - len(pack(d))
        heaviest = max(drawn, key=lambda f: without(drawn[f]))
        raise AssertionError('%s : portraits trop détaillés (%d octets, place pour %d) ; le plus lourd est %s, donnez-lui des aplats '
                             'et pas de trame' % (what, len(new), room, os.path.basename(heaviest)))
    rom[block:block + len(new)] = new
    rom[block + len(new):block + room] = orig[block + len(new):block + room]   # no leftovers of an earlier repack

def patch_families(rom, orig, families):
    """families = up to four lists of five portraits, people left to right. The n-th replaces the family Select offers
    n-th: its line-up and its member in each face-off scene, every pose pointing at the picture at rest (poses stay
    still, gestures, overlays and the bodies it draws in the background are cleared). Each family shares 15 colours,
    in its own sprite row."""
    import ffpack as K
    drawn = [family_pictures(f) for f in families]
    for n, (pal, pix) in enumerate(drawn):
        block, table, _, row = FAMILIES[n]
        struct.pack_into('<16H', rom, SPRITE_ROWS + 32 * row, 0, *[b << 10 | g << 5 | r for r, g, b in pal])
        base, count = FAMILY_BACKS[n]; rom[base + 32 * BACK_PEOPLE:base + 32 * count] = bytes(32 * (count - BACK_PEOPLE))
        frames = scene_frames(rom, table); data = bytearray(K.unpack(rom, block)[0])
        assert all(frames[LINEUP_REST + p][1] == 2 for p in range(5)), 'family %d: unexpected line-up width' % (n + 1)
        rest = [frame_words(rom, frames[LINEUP_REST + p]) for p in range(5)]
        below = {x & 0x1FF for words in rest for x in words[2 * ABOVE_DESK:] if x}     # rows hidden behind the desk
        kept = {x & 0x1FF for k in range(LINEUP_REST) for x in frame_words(rom, frames[k]) if x} \
             | {x & 0x1FF for words in rest for x in words[:2 * ABOVE_DESK] if x}
        cleared = ({x & 0x1FF for g in LINEUP_GESTURES for p in range(5) for x in frame_words(rom, frames[g + p]) if x}
                   | below) - kept
        for c in cleared:
            for tx in (0, 1):
                for ty in (0, 1):
                    if tile_at(c, tx, ty) + 32 <= len(data): data[tile_at(c, tx, ty):tile_at(c, tx, ty) + 32] = bytes(32)
        drawn_here = {}
        for p, words in enumerate(rest):
            words = [x & ~0x0E00 | row << 9 if x and j < 2 * ABOVE_DESK else 0 for j, x in enumerate(words)]
            drawn_here.setdefault(families[n][p], []).extend(x & 0x1FF for x in words if x)   # a file may be reused
            for k in [LINEUP_REST] + list(LINEUP_GESTURES):
                off, w, h = frames[k + p]
                struct.pack_into('<%dH' % (w * h), rom, off, *(words + [0] * (w * h))[:w * h])
            for j, x in enumerate(words):
                if x: draw_sprite(data, x & 0x1FF, pix[p], j)
        repack(rom, orig, block, data, 'famille %d' % (n + 1), drawn_here)
    for s, (block, table) in enumerate(SCENES):        # scene s holds member 4 - s of every family
        frames = scene_frames(rom, table); data = bytearray(K.unpack(rom, block)[0])
        for n, (pal, pix) in enumerate(drawn):
            _, _, k, row = FAMILIES[n]; poses = PERSON_POSES[k]
            mine = list(dict.fromkeys(x & 0x1FF for p in poses for x in frame_words(rom, frames[p]) if x))
            others = {x & 0x1FF for i in range(len(frames)) if i not in poses + OVERLAYS_OF[k] for x in frame_words(rom, frames[i]) if x}
            assert all(frames[p][1] == 2 for p in poses), 'family %d: unexpected pose width in scene %05x' % (n + 1, block)
            need = max(frames[p][1] * frames[p][2] for p in poses)       # two sprites a row, shorter poses show the top
            chars = [c for c in mine if c not in others and tile_at(c, 1, 1) + 32 <= len(data)][:need]
            assert len(chars) == need, 'family %d: not enough sprites in scene %05x' % (n + 1, block)
            for p in poses:
                off, w, h = frames[p]
                struct.pack_into('<%dH' % (w * h), rom, off, *[c | row << 9 for c in chars[:w * h]])
            for p in OVERLAYS_OF[k]:
                off, w, h = frames[p]; struct.pack_into('<%dH' % (w * h), rom, off, *[0] * (w * h))
            for j, c in enumerate(chars): draw_sprite(data, c, pix[4 - s], j)
            repack(rom, orig, block, data, 'famille %d, scène de face-à-face %05x' % (n + 1, block), {families[n][4 - s]: chars})   # names the family that overflows

# ---------------------------------------------------------------- screen backgrounds (plain 4bpp layers)
# name: (32x32 tilemap, tile 0, {palette number: where its 16 colours live}). Found by reading emulator states
# on each screen; where the same colours exist twice in the ROM the copy in the screen's own set is assumed.
SCREENS = {
    'studio':   (0x8000, 0x61C80, {0: 0xD400, 1: 0xD020, 3: 0xD060, 4: 0xD080}),    # title, menu, behind the options
    'options':  (0xB800, 0x15F38, {2: 0xDA40, 3: 0xDA60, 7: 0xDAE0}),
    'question': (0xB000, 0x216A0, {3: 0xE060}),
    'family':   (0xA000, 0x60000, {0: 0xDE00, 3: 0xDC60, 4: 0xDC80, 5: 0xDCA0}),    # behind the family line-up
}

def write_png(path, w, h, rgba):
    """rgba: flat list of (r, g, b, a)"""
    raw = b''.join(b'\x00' + bytes(v for px in rgba[y*w:(y+1)*w] for v in px) for y in range(h))
    chunk = lambda k, b: struct.pack('>I', len(b)) + k + b + struct.pack('>I', zlib.crc32(k + b))
    open(path, 'wb').write(b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>IIBBBBB', w, h, 8, 6, 0, 0, 0))
                           + chunk(b'IDAT', zlib.compress(raw)) + chunk(b'IEND', b''))

def tile4(rom, off):
    b = rom[off:off+32]
    return tuple(tuple(sum(((b[(p//2)*16 + y*2 + (p & 1)] >> (7-x)) & 1) << p for p in range(4)) for x in range(8)) for y in range(8))

def pack4(t):
    b = bytearray(32)
    for y in range(8):
        for x in range(8):
            for p in range(4):
                if t[y][x] >> p & 1: b[(p//2)*16 + y*2 + (p & 1)] |= 0x80 >> x
    return bytes(b)

def screen_cells(rom, name):
    """-> (map words, palettes {n: 16 colours as 5-bit (r, g, b)}, cell k -> 8x8 of colour or None)"""
    m, tiles, where = SCREENS[name]; words = list(struct.unpack_from('<1024H', rom, m))
    pal = {n: [(c & 31, c >> 5 & 31, c >> 10 & 31) for c in struct.unpack_from('<16H', rom, off)] for n, off in where.items()}
    def cell(w):
        t = tile4(rom, tiles + (w & 0x3FF) * 32); p = pal.get(w >> 10 & 7)
        rows = [r[::-1] if w & 0x4000 else r for r in (t[::-1] if w & 0x8000 else t)]
        return tuple(tuple(p[v] if v and p else None for v in r) for r in rows)
    return words, pal, [cell(w) for w in words]

def extract_screen(rom, name, path):
    """one layer as a 256x256 picture; transparent where the layer shows what is behind it"""
    _, _, cells = screen_cells(rom, name); up = lambda v: v << 3 | v >> 2
    write_png(path, 256, 256, [(up(c[0]), up(c[1]), up(c[2]), 255) if c else (0, 0, 0, 0)
                               for y in range(256) for x in range(256) for c in [cells[(y // 8) * 32 + x // 8][y % 8][x % 8]]])

def patch_screen(rom, orig, name, path):
    """Put an edited picture back. Cells that still look like the original keep their tiles; a changed cell is
    redrawn with the palette that fits it best (the theme's colours, if it changed them) and takes a tile no
    untouched cell still needs."""
    m, tiles, _ = SCREENS[name]; words, _, cells = screen_cells(orig, name); _, pal, _ = screen_cells(rom, name)
    w, h, px = read_png(path); assert (w, h) == (256, 256), '%s doit faire 256x256' % path
    want = [tuple(tuple((c[0] >> 3, c[1] >> 3, c[2] >> 3) if c[3] >= 128 else None for c in px[(k // 32 * 8 + y) * 256 + k % 32 * 8:][:8])
                  for y in range(8)) for k in range(1024)]
    changed = [k for k in range(1024) if want[k] != cells[k]]
    if not changed: return 0
    keep = {words[k] & 0x3FF for k in range(1024) if k not in set(changed)}
    free = sorted({words[k] & 0x3FF for k in changed} - keep)
    known = {}
    for i in sorted(keep):
        t = tile4(rom, tiles + i * 32)
        for v, fl in flips(t): known.setdefault(v, (i, fl))
    dist = lambda a, b: sum((x - y) ** 2 for x, y in zip(a, b))
    drawn = {}
    for k in changed:
        best = None
        for n, colours in pal.items():                 # the palette whose colours come closest wins the whole cell
            idx = tuple(tuple(0 if c is None else min(range(1, 16), key=lambda i: dist(c, colours[i])) for c in row) for row in want[k])
            err = sum(dist(c, colours[i]) for row, irow in zip(want[k], idx) for c, i in zip(row, irow) if c is not None)
            if best is None or err < best[0]: best = (err, n, idx)
        drawn[k] = best[1:]
    fresh = []
    for n, idx in drawn.values():                       # shapes no kept tile can show, even flipped
        if idx not in known and not any(v in fresh for v, _ in flips(idx)): fresh.append(idx)
    assert len(fresh) <= len(free), ('%s : l\'image demande %d nouveaux motifs de tuile, mais seules %d tuiles se libèrent ; '
        'changez moins de cases ou réemployez des motifs déjà présents' % (name, len(fresh), len(free)))
    for idx in fresh:
        i = free.pop(0); rom[tiles + i*32: tiles + i*32 + 32] = pack4(idx)
        for v, fl in flips(idx): known.setdefault(v, (i, fl))
    for k, (n, idx) in drawn.items():
        i, fl = known[idx]
        words[k] = i | n << 10 | fl | words[k] & 0x2000
    struct.pack_into('<1024H', rom, m, *words)
    return len(changed)

# ---------------------------------------------------------------- colours
# Where each screen reads its 16-colour rows, traced with a ROM whose every colour named its own address.
# Rows 0-7 colour the backgrounds, the sprite rows colour everything drawn on top. None = shared with another group.
PALETTES = {
    'title_bg':      [0xD400, 0xD020, 0xD440, 0xD060, 0xD080, 0xD4A0, 0xD4C0, 0xD4E0],
    'options_bg':    [0xEC00, 0xDA20, 0xDA40, 0xDA60, 0xDA80, 0xDAA0, 0xDAC0, 0xDAE0],
    'title_sprites': [0xE600 + 0x20 * i for i in range(8)],          # also used by the menu and the options
    'game_bg':       [0xDE00, 0xDE20, 0xDC40, 0xDC60, 0xDC80, 0xDCA0, 0xDCC0, 0xDCE0],   # families, answer board
    'question_bg':   [None, None, 0xE040, 0xE060, 0xE080, 0xE0A0, 0xE0C0, 0xE0E0],       # rows 0-1 are game_bg's
    'publisher_bg':  [None, None, 0xDE40, 0xDE60, 0xDE80, 0xDEA0, 0xDEC0, 0xDEE0],       # the start-up logo; rows 0-1 are game_bg's
    'game_sprites':  [0xEA00 + 0x20 * i for i in range(8)],          # rows 4 and 5 are taken by "contestants"
}

def colours_at(rom, off, n=16):
    return [(c & 31, c >> 5 & 31, c >> 10 & 31) for c in struct.unpack_from('<%dH' % n, rom, off)]

def extract_palettes(rom):
    hexa = lambda c: '#%02x%02x%02x' % tuple(v << 3 | v >> 2 for v in c)
    return {name: [[hexa(c) for c in colours_at(rom, off)] if off else None for off in rows] for name, rows in PALETTES.items()}

def patch_palettes(rom, palettes):
    for name, rows in palettes.items():
        for off, row in zip(PALETTES[name], rows):
            if off is None or row is None: continue
            assert len(row) == 16, '%s : une rangée compte 16 couleurs' % name
            vals = [int(c[1:3], 16) >> 3 | (int(c[3:5], 16) >> 3) << 5 | (int(c[5:7], 16) >> 3) << 10 for c in row]
            struct.pack_into('<16H', rom, off, *vals)

# ---------------------------------------------------------------- tile sheets
# Layers the game assembles itself have no fixed picture, so their tiles are edited as a sheet, 16 per row.
# name: (first tile, tile count, bits per pixel, (colour row, first colour)) - the colours are one of the
# palettes the game shows them with, for display; only the tiles you change are rewritten.
TILESETS = {
    'game_tiles_1':    (0x22C00, 351, 4, (0xDE20, 0)),   # answer board pieces, big letters, a family drawn as background
    'question_frames': (0x1B260, 234, 4, (0xE0C0, 0)),
    'game_tiles_2':    (0x3CFC7, 308, 4, (0xDE20, 0)),   # the same for the family entry screen
    'title_coin':      (0x10000, 470, 4, (0xD440, 0)),
    'font_title':      (0x38000, 61, 2, (0xD400, 0)),
    'font_game':       (0x35C44, 278, 2, (0xDE00, 0)),   # also holds the publisher's start-up logo, in its lower rows
    'font_options':    (0x1F568, 62, 2, (0xEC00, 0)),
}
# Packed sprite blocks. The four line-ups are the families seen from the front; the host stands in the first
# tiles of every question scene. name: (blocks sharing these tiles, tiles shown, colour row)
PACKED = {
    'lineup_1': ((0x13B00,), None, 0xEA00), 'lineup_2': ((0x1CFC0,), None, 0xEA00),
    'lineup_3': ((0x3A710,), None, 0xEA00), 'lineup_4': ((0x5D78B,), None, 0xEA00),
    'host':     (tuple(b for b, _ in SCENES), 60, 0xEA60),   # tiles 44-47 are the top of a contestant's head
}

def tile_px(data, i, bpp):
    b = data[i * 8 * bpp:(i + 1) * 8 * bpp]
    return [[sum(((b[(p//2)*16 + y*2 + (p & 1)] >> (7-x)) & 1) << p for p in range(bpp)) for x in range(8)] for y in range(8)]

def sheet_png(path, data, n, bpp, colours):
    rows = (n + 15) // 16; up = lambda v: v << 3 | v >> 2; out = [(0, 0, 0, 0)] * (128 * rows * 8)
    for i in range(n):
        t = tile_px(data, i, bpp)
        for y in range(8):
            for x in range(8):
                if t[y][x]: out[((i // 16) * 8 + y) * 128 + (i % 16) * 8 + x] = tuple(up(v) for v in colours[t[y][x]]) + (255,)
    write_png(path, 128, rows * 8, out)

def sheet_apply(data, path, n, bpp, colours):
    """-> (data with the changed tiles redrawn, how many changed). A tile counts as changed when the picture no
    longer matches what the original tile looks like; its pixels then take the nearest of the sheet's colours."""
    w, h, px = read_png(path); assert w == 128 and h == (n + 15) // 16 * 8, '%s : 128x%d attendu' % (path, (n + 15) // 16 * 8)
    data = bytearray(data); changed = 0
    dist = lambda a, b: sum((x - y) ** 2 for x, y in zip(a, b))
    for i in range(n):
        t = tile_px(data, i, bpp)
        want = [[(c[0] >> 3, c[1] >> 3, c[2] >> 3) if c[3] >= 128 else None for c in px[((i // 16) * 8 + y) * 128 + (i % 16) * 8:][:8]] for y in range(8)]
        if all(want[y][x] == (colours[t[y][x]] if t[y][x] else None) for y in range(8) for x in range(8)): continue
        b = bytearray(8 * bpp)
        for y in range(8):
            for x in range(8):
                v = 0 if want[y][x] is None else min(range(1, 1 << bpp), key=lambda k: dist(want[y][x], colours[k]))
                for pl in range(bpp):
                    if v >> pl & 1: b[(pl//2)*16 + y*2 + (pl & 1)] |= 0x80 >> x
        data[i * 8 * bpp:(i + 1) * 8 * bpp] = b; changed += 1
    return bytes(data), changed

def patch_tileset(rom, orig, name, path):
    off, n, bpp, (row, first) = TILESETS[name]
    new, changed = sheet_apply(orig[off:off + n * 8 * bpp], path, n, bpp, colours_at(orig, row + 2 * first, 1 << bpp))
    for i in range(n):                                   # only touch tiles the picture changed
        a, b = i * 8 * bpp, (i + 1) * 8 * bpp
        if new[a:b] != orig[off + a:off + b]: rom[off + a:off + b] = new[a:b]
    return changed

def patch_packed(rom, orig, name, path):
    import ffpack as K
    blocks, shown, row = PACKED[name]; colours = colours_at(orig, row); changed = 0
    ref = K.unpack(orig, blocks[0])[0]; n = shown or len(ref) // 32
    new, changed = sheet_apply(ref[:n * 32], path, n, 4, colours)
    if not changed: return 0
    for block in blocks:
        data, end, _ = K.unpack(rom, block); data = bytearray(data)
        for i in range(n):
            if new[i*32:(i+1)*32] != ref[i*32:(i+1)*32]: data[i*32:(i+1)*32] = new[i*32:(i+1)*32]
        packed = K.pack(bytes(data), rom[block:block+32])
        room = K.unpack(orig, block)[1] - block
        assert len(packed) <= room, '%s : image trop détaillée (%d octets, place pour %d)' % (name, len(packed), room)
        rom[block:block + len(packed)] = packed
    return changed

# ---------------------------------------------------------------- instrument sounds
def patch_sounds(rom, orig, sounds, theme_dir):
    """sounds: {sample number: WAV file}. A sound is re-encoded only if it no longer matches the original;
    replacements should keep the original's pitch and rate (32 kHz) and all 23 share about 46 KB."""
    import ffsound as S
    new = {}
    for k, f in sounds.items():
        pcm = S.read_wav(os.path.join(theme_dir, f)); ref = S.decode(S.sample_bytes(orig, int(k))[0])
        if pcm != ref: new[int(k)] = pcm
    if new: S.rebuild(rom, orig, new)
    return len(new)

def patch_instruments(rom, records):
    """58 records of 8 numbers: sample (255 = none), then seven settings whose meaning is not decoded"""
    import ffsound as S
    assert len(records) == S.N_INSTRUMENTS and all(len(r) == 8 for r in records)
    for i, r in enumerate(records): rom[S.INSTRUMENTS + 8*i: S.INSTRUMENTS + 8*i + 8] = bytes(r)

# ---------------------------------------------------------------- 65816 mini-assembler (ADR-0003)
# Only what the added code uses. Operand width comes from the digits: #$12 is 8-bit, #$1234 16-bit; $1234 is
# absolute, $123456 long, $123456,x long indexed, $12,s stack relative. Anything else is refused.
ASM_IMPLIED = dict(php=0x08, plp=0x28, pha=0x48, pla=0x68, phx=0xDA, plx=0xFA, phy=0x5A, ply=0x7A, rtl=0x6B, rts=0x60,
                   inx=0xE8, iny=0xC8, dex=0xCA, dey=0x88, clc=0x18, sec=0x38, tax=0xAA, txa=0x8A, tay=0xA8, tya=0x98,
                   nop=0xEA, xba=0xEB, cld=0xD8)
ASM_ACC = dict(asl=0x0A, lsr=0x4A, rol=0x2A, ror=0x6A)
ASM_IMM = dict(rep=0xC2, sep=0xE2, lda=0xA9, ldx=0xA2, ldy=0xA0, cmp=0xC9, cpx=0xE0, cpy=0xC0, adc=0x69, sbc=0xE9)
ASM_IMM.update({'and': 0x29, 'ora': 0x09, 'eor': 0x49})
ASM_ABS = dict(lda=0xAD, sta=0x8D, ldx=0xAE, stx=0x8E, ldy=0xAC, sty=0x8C, stz=0x9C, jsr=0x20, jmp=0x4C, inc=0xEE, dec=0xCE)
ASM_LONG = dict(lda=0xAF, sta=0x8F, jsl=0x22, jml=0x5C, cmp=0xCF, adc=0x6F)
ASM_LONG_X = dict(lda=0xBF, sta=0x9F)
ASM_SR = dict(lda=0xA3, sta=0x83, cmp=0xC3, adc=0x63, sbc=0xE3)
ASM_SR.update({'and': 0x23, 'ora': 0x03, 'eor': 0x43})
ASM_BRANCH = dict(bne=0xD0, beq=0xF0, bpl=0x10, bmi=0x30, bcc=0x90, bcs=0xB0, bra=0x80)

def assemble(lines, org):
    """65816 source lines -> bytes placed at SNES address org (bank << 16 | address). Two passes: sizes, then bytes."""
    def parse(line):
        op, _, arg = line.split(';')[0].strip().partition(' '); return op.lower(), arg.strip().lower()
    def encode(op, arg, pc, labels):
        hexa = lambda s: int(s, 16)
        if not arg and op in ASM_IMPLIED: return bytes([ASM_IMPLIED[op]])
        if arg == 'a' and op in ASM_ACC: return bytes([ASM_ACC[op]])
        if op in ASM_BRANCH:
            if labels is None: return bytes(2)
            assert arg in labels, 'unknown label: %s' % arg
            d = labels[arg] - (pc + 2); assert -128 <= d <= 127, 'branch out of range: %s' % arg
            return bytes([ASM_BRANCH[op], d & 0xFF])
        m = re.fullmatch(r'#\$([0-9a-f]{2}|[0-9a-f]{4})', arg)
        if m and op in ASM_IMM:
            assert op not in ('rep', 'sep') or len(m[1]) == 2, 'rep and sep take an 8-bit operand'
            return bytes([ASM_IMM[op]]) + hexa(m[1]).to_bytes(len(m[1]) // 2, 'little')
        if (m := re.fullmatch(r'\$([0-9a-f]{2}),s', arg)) and op in ASM_SR: return bytes([ASM_SR[op], hexa(m[1])])
        if (m := re.fullmatch(r'\$([0-9a-f]{6}),x', arg)) and op in ASM_LONG_X: return bytes([ASM_LONG_X[op]]) + hexa(m[1]).to_bytes(3, 'little')
        if (m := re.fullmatch(r'\$([0-9a-f]{6})', arg)) and op in ASM_LONG: return bytes([ASM_LONG[op]]) + hexa(m[1]).to_bytes(3, 'little')
        if (m := re.fullmatch(r'\$([0-9a-f]{4})', arg)) and op in ASM_ABS: return bytes([ASM_ABS[op]]) + hexa(m[1]).to_bytes(2, 'little')
        if re.fullmatch(r'[a-z_][a-z0-9_]*', arg or '-') and op in ('jsl', 'jml', 'jsr', 'jmp'):
            if labels is None: return bytes(4 if op in ('jsl', 'jml') else 3)
            assert arg in labels, 'unknown label: %s' % arg
            table, size = (ASM_LONG, 3) if op in ('jsl', 'jml') else (ASM_ABS, 2)
            return bytes([table[op]]) + (labels[arg] & (0xFFFFFF if size == 3 else 0xFFFF)).to_bytes(size, 'little')
        raise AssertionError('unknown instruction: %s %s' % (op, arg))
    labels, pc = {}, org
    for line in lines:
        op, arg = parse(line)
        if op.endswith(':'): assert op[:-1] not in labels, 'label defined twice: %s' % op[:-1]; labels[op[:-1]] = pc
        elif op: pc += len(encode(op, arg, pc, None))
    out, pc = b'', org
    for line in lines:
        op, arg = parse(line)
        if op and not op.endswith(':'): code = encode(op, arg, pc, labels); out += code; pc += len(code)
    return out

# ---------------------------------------------------------------- game settings
TIMER_SITES = (0x19B9, 0x1E8D, 0x2403)                  # "lda #46": the answer clock, one more than it first shows

OPTIONS = ('main_theme', 'think_music', 'timer', 'bullseye_round')   # the option menu, in order: memory $06BA-$06BD, 0 = on
BOOT_CALL, PATCH_AREA = 0x30, 0xEE00                    # a start-up "jsl $008149", and unused space in bank 1

def option_code(settings):
    """the start-up call it replaces, then each option's starting position into $06BA-$06BD (0 = on)"""
    return assemble(['jsl $008149', 'php', 'sep #$20']
                    + [l for i, k in enumerate(OPTIONS) for l in ('lda #$%02x' % (0 if settings.get(k, True) else 1), 'sta $%04x' % (0x06BA + i))]
                    + ['plp', 'rtl'], 0x010000 | PATCH_AREA)

# ---------------------------------------------------------------- family colours drawn from the family name (ADR-0003)
# Found on save states of the original game, 2026-11-29 (issue #50):
#   $0234-$0433  the game's copy of the 256 colours, sent to the console every frame by the routine at $00:93D7
#   $0701, $070E family 1's and family 2's names, ASCII, 12 bytes, ended by 0 (playing the computer, the game copies
#                its name, offered at $06F5, to $070E)
#   $08DF        the family that has control: 0 for family 1, 1 or 2 for family 2; it keeps its value between turns
#   $0828        how many families play: 1 against the computer, 2 for two players
#   sprite row 0 (copy at $0334) colours the families: skin in slots 1-4, hair and jackets in 6-9. Against the
#                computer both families are drawn with it; with two players, family 2 is drawn with row 4 (same slots)
COLOUR_HOOK = 0x13D7                                    # first instruction of $93D7: "lda #$00 ; sta $4300"
FAMILY_CODE = PATCH_AREA + 0x40                          # after the option code
SKIN, HAIR = (1, 2, 3, 4), (6, 7, 8, 9)                  # darkest first
ROW0 = 0x7E0334                                          # colour 0 of sprite row 0 in the copy
ROW4 = 0x80                                              # sprite row 4, from row 0

def xorshift16(h):
    h ^= (h << 7) & 0xFFFF; h ^= h >> 9; return h ^ (h << 8) & 0xFFFF

def darker(c):
    """about three quarters of each 5-bit channel: never brighter, so a ramp stays ordered"""
    return ((c >> 1) & 0x3DEF) + ((c >> 2) & 0x1CE7)

def family_colours(name):
    """{slot: 15-bit colour} for sprite row 0, as the added code computes it in the game"""
    h = 0x7A3B
    for ch in name.encode('latin1')[:12]:
        if not ch: break
        h = (((h << 3) | (h >> 13)) & 0xFFFF) ^ ch
    h = xorshift16(xorshift16(h)) or 1
    out = {}
    for part in (SKIN, HAIR):
        h = xorshift16(h); c = (h & 0x7FFF) | 0x2108         # each channel at least 8: the lightest is never dark
        for slot in reversed(part): out[slot] = c; c = darker(c)
    return out

def family_colour_code(row4=True):
    """Called with jsl from the colour transfer, every frame: draws the families' skin and hair from their names into
    the colour copy, then does the instruction it replaced and returns. The Python twin is family_colours.
    Against the computer, row 0 takes the colours of the family that has control. With two players, row 0 takes
    family 1's and row 4 family 2's; row4=False leaves row 4 alone, for themes that draw their own contestants."""
    slot = lambda i: '$%06x,x' % (ROW0 + 2 * i)          # x: 0 for row 0, $80 for row 4
    def ramp(part):                                       # A = state; writes the part's ramp, keeps the state
        return (['jsr xorshift', 'pha', 'and #$7fff', 'ora #$2108', 'sta %s' % slot(part[-1])]
                + [l for i in reversed(part[:-1]) for l in ('jsr darker', 'sta %s' % slot(i))] + ['pla'])
    two = (['ldx #$0000', 'lda #$0000', 'jsr colours']
           + (['ldx #$000d', 'lda #$%04x' % ROW4, 'jsr colours'] if row4 else []) + ['bra done'])
    src = (['php', 'rep #$30', 'pha', 'phx', 'phy', 'cld',
            'lda $7e0828', 'and #$00ff', 'cmp #$0002', 'bne one'] + two
           + ['one:', 'ldx #$0000', 'lda $7e08df', 'and #$00ff', 'beq family_1', 'ldx #$000d', 'family_1:',
              'lda #$0000', 'jsr colours',
              'done:', 'ply', 'plx', 'pla', 'plp', 'lda #$00', 'sta $004300', 'rtl',
              # colours: x = name offset from $0701 (0 or 13), a = row offset (0 or $80)
              'colours:', 'pha', 'lda #$7a3b', 'pha', 'ldy #$000c',
              'letter:', 'lda $7e0701,x', 'and #$00ff', 'beq hashed', 'pha',
              'lda $03,s'] + ['asl a', 'adc #$0000'] * 3 + ['eor $01,s', 'sta $03,s', 'pla', 'inx', 'dey', 'bne letter',
              'hashed:', 'pla', 'jsr xorshift', 'jsr xorshift', 'cmp #$0000', 'bne seeded', 'lda #$0001', 'seeded:',
              'pha', 'lda $03,s', 'tax', 'pla']
           + ramp(SKIN) + ramp(HAIR) + ['pla', 'rts',
              'xorshift:', 'pha'] + ['asl a'] * 7 + ['eor $01,s', 'sta $01,s'] + ['lsr a'] * 9
           + ['eor $01,s', 'sta $01,s', 'xba', 'and #$ff00', 'eor $01,s', 'ply', 'rts',
              'darker:', 'pha', 'lsr a', 'and #$3def', 'pha', 'lda $03,s', 'lsr a', 'lsr a', 'and #$1ce7', 'clc', 'adc $01,s',
              'ply', 'ply', 'rts'])
    return assemble(src, 0x010000 | FAMILY_CODE)

def look(name, game, out):
    """Draw the first family line-up with the colours the game will draw from NAME."""
    import ffpack as K
    orig = open(game, 'rb').read(); colours = colours_at(orig, 0xEA00)
    for slot, c in family_colours(name.upper()).items(): colours[slot] = (c & 31, c >> 5 & 31, c >> 10 & 31)
    data = K.unpack(orig, PACKED['lineup_1'][0][0])[0]
    sheet_png(out, data, len(data) // 32, 4, colours); print('%s : la famille %s' % (out, name.upper()))

# ---------------------------------------------------------------- likeness to the original game (curation, C5)
ENGLISH_STOP = {'A', 'AN', 'THE', 'OF', 'TO', 'IN', 'ON', 'AT', 'FOR', 'WITH', 'AND', 'OR', 'YOU', 'YOUR', 'THAT', 'IS', 'ARE',
                'DO', 'NAME', 'SOMETHING', 'THING', 'THINGS', 'PEOPLE', 'MOST', 'PERSON', 'WOULD', 'MIGHT'}
def similar(words, path=None):
    """How many questions of the original game share 2+ of WORDS (English, common words ignored), and the most any
    shares. Never prints their text: themes/original stays on this machine."""
    path = path or os.path.join(REPOSITORY, 'themes', 'original', 'questions.json')
    if not os.path.exists(path):
        sys.exit('%s introuvable : extrayez d\'abord le jeu (familyfraud.py extract ORIGINE.sfc themes/original)' % path)
    want = {w.upper() for w in words} - ENGLISH_STOP
    data = json.load(open(path, encoding='utf-8'))
    shared = [len(want & set(re.findall(r'[A-Z]+', q['q'].upper()))) for series in data.values() for q in series]
    n, most = sum(k >= 2 for k in shared), max(shared, default=0)
    print('%d question(s) du jeu d\'origine ont 2 de ces mots ou plus ; au plus %d en commun' % (n, most))
    return n, most

# ---------------------------------------------------------------- preview of a theme's pictures
PREVIEW_SCALE = 4                                         # each game pixel drawn as 4x4, no smoothing
PREVIEW_INKS = {'#': (232, 184, 48), '+': (96, 48, 16)}                          # sign: ink, drop shadow (approximate)
LOGO_INKS = {'#': (40, 60, 170), 'o': (240, 200, 60), '+': (255, 240, 180)}       # logo: coin face, ink, light (approximate)

def scaled_png(path, w, h, pixel):
    """pixel(x, y) -> (r, g, b, a) for a w x h picture, written PREVIEW_SCALE times larger"""
    k = PREVIEW_SCALE
    write_png(path, w * k, h * k, [pixel(x // k, y // k) for y in range(h * k) for x in range(w * k)])

def outside_git(out_dir):
    """True unless out_dir lies in a git working tree without being ignored"""
    import subprocess
    probe = os.path.dirname(os.path.abspath(out_dir)) if not os.path.isdir(out_dir) else out_dir
    while not os.path.isdir(probe): probe = os.path.dirname(probe)
    run = lambda *a: subprocess.run(['git', '-C', probe, *a], capture_output=True).returncode
    try:
        if run('rev-parse', '--is-inside-work-tree') != 0: return True
        return run('check-ignore', '-q', os.path.abspath(out_dir) + os.sep) == 0     # with a slash: a folder rule matches before it exists
    except OSError: return True

def preview(theme_dir, out_dir, game=None):
    """Write OUT_DIR/*.png: what the game will draw from the theme's pictures, computed by the same functions as
    build. Without the ROM: contestants, the theme's families, logo, sign. With it: also the replaced screens and tile sheets, and the
    first family's look when family_colours is set; pictures taken from the ROM never go to a folder git tracks."""
    theme = read_theme(theme_dir); inside = lambda f: os.path.join(theme_dir, f); up = lambda v: v << 3 | v >> 2
    if game and not outside_git(out_dir):
        sys.exit('%s est suivi par git : un aperçu fait avec la ROM contient des images du jeu ; choisissez un dossier hors '
                 'du dépôt, ou couvert par .gitignore' % out_dir)
    jobs = []
    for i, f in enumerate(theme.get('contestants', []), 1):
        pal, idx = quantize(picture_rgb(inside(f), 32, 64))
        colour = lambda x, y, pal=pal, idx=idx: tuple(up(v) for v in pal[idx[y][x] - 1]) + (255,) if idx[y][x] else (0, 0, 0, 0)
        jobs.append(('contestant-%d.png' % i, 32, 64, colour))
    for i, family in enumerate(theme.get('families', []), 1):    # the line-up shows each person's top rows only
        pal, pix = family_pictures([inside(f) for f in family])
        def colour(x, y, pal=pal, pix=pix, rows=None):
            v = pix[x // 32][y][x % 32] if rows is None or y < 16 * rows[x // 32] else 0
            return tuple(up(c) for c in pal[v - 1]) + (255,) if v else (0, 0, 0, 0)
        jobs.append(('family-%d-line-up.png' % i, 5 * 32, 64, lambda x, y, c=colour, r=[min(h, ABOVE_DESK) for h in LINEUP_HEIGHTS[i - 1]]: c(x, y, rows=r)))
        jobs.append(('family-%d-face-off.png' % i, 5 * 32, 64, colour))
    for key, w, h in (('logo', 119, 66), ('sign', 32, 8)):
        if theme.get(key):
            grid = load_grid(inside(theme[key]), key)
            inks = LOGO_INKS if key == 'logo' else PREVIEW_INKS
            jobs.append((key + '.png', w, h, lambda x, y, g=grid, inks=inks: inks[g[y][x]] + (255,) if g[y][x] in inks else (0, 0, 0, 0)))
    if game:
        orig = load(game); rom = bytearray(orig)
        if theme.get('palettes'): patch_palettes(rom, theme['palettes'])
        for name, f in theme['screens'].items():
            patch_screen(rom, orig, name, inside(f))
            jobs.append(('screen-%s.png' % name, None, None, lambda path, name=name: extract_screen(rom, name, path)))
        for name, f in theme['tiles'].items():
            if name in TILESETS:
                off, n, bpp, (row, first) = TILESETS[name]; patch_tileset(rom, orig, name, inside(f))
                jobs.append(('tiles-%s.png' % name, None, None, lambda path, off=off, n=n, bpp=bpp, row=row, first=first:
                             sheet_png(path, rom[off:off + n * 8 * bpp], n, bpp, colours_at(rom, row + 2 * first, 1 << bpp))))
            else:
                import ffpack as K
                blocks, shown, row = PACKED[name]; patch_packed(rom, orig, name, inside(f))
                jobs.append(('tiles-%s.png' % name, None, None, lambda path, blocks=blocks, shown=shown, row=row: (lambda data:
                             sheet_png(path, data, shown or len(data) // 32, 4, colours_at(rom, row)))(K.unpack(rom, blocks[0])[0])))
        if theme.get('settings', {}).get('family_colours') == 'name':
            name = (theme.get('family_names') or ['FAMILLE'])[0]
            jobs.append(('family-%s.png' % name, None, None, lambda path, name=name: look(name, game, path)))
    if not jobs: print('%s : rien à prévisualiser (ni candidats, ni familles, ni logo, ni enseigne%s)' % (theme_dir, '' if game else ' ; donnez la ROM pour les décors et les planches')); return
    os.makedirs(out_dir, exist_ok=True)
    for name, w, h, draw in jobs:
        path = os.path.join(out_dir, name)
        if w: scaled_png(path, w, h, draw)
        else: draw(path)
        print(path)

def patch_family_colours(rom, orig, row4=True):
    assert orig[COLOUR_HOOK:COLOUR_HOOK + 5] == bytes.fromhex('a9008d0043'), 'colour transfer not where expected at %#x' % COLOUR_HOOK
    code = family_colour_code(row4)
    assert set(orig[FAMILY_CODE:FAMILY_CODE + len(code)]) == {0xFF}, 'free space not where expected at %#x' % FAMILY_CODE
    rom[FAMILY_CODE:FAMILY_CODE + len(code)] = code
    rom[COLOUR_HOOK:COLOUR_HOOK + 5] = bytes([0x22, FAMILY_CODE & 0xFF, FAMILY_CODE >> 8, 0x01, 0xEA])   # jsl ; nop

def patch_settings(rom, orig, settings):
    """{"answer_seconds": 45, "main_theme": true, "think_music": true, "timer": true, "bullseye_round": true}
    The four switches are the option menu's starting positions; the player can still change them."""
    unknown = set(settings) - set(OPTIONS) - {'answer_seconds', 'family_colours'}; assert not unknown, 'réglages inconnus : %s' % sorted(unknown)
    if 'answer_seconds' in settings:
        n = int(settings['answer_seconds']); assert 1 <= n <= 99, 'answer_seconds doit aller de 1 à 99'
        for at in TIMER_SITES:
            assert orig[at-1] == 0xA9 and orig[at] == 46, 'timer code not where expected'
            rom[at] = n + 1
    if any(k in settings and not settings[k] for k in OPTIONS):
        # the game starts with all four on because it clears its memory; to start one off, a few instructions are
        # added in unused space and run right after that clearing, in place of one start-up call (which they make)
        assert orig[BOOT_CALL:BOOT_CALL+4] == b'\x22\x49\x81\x00' and set(orig[PATCH_AREA:PATCH_AREA+64]) == {0xFF}, 'start-up code not where expected'
        code = option_code(settings)
        rom[PATCH_AREA:PATCH_AREA+len(code)] = code
        rom[BOOT_CALL:BOOT_CALL+4] = bytes([0x22, PATCH_AREA & 0xFF, PATCH_AREA >> 8, 0x01])   # jsl $01EE00

# ---------------------------------------------------------------- the theme format (ADR-0005)
# theme.schema.json is derived from these models (`familyfraud.py schema`); the models are authoritative.
from typing import Annotated, Literal
from pydantic import BaseModel, ConfigDict, Field, TypeAdapter, ValidationError, field_validator, model_validator

class Strict(BaseModel):
    model_config = ConfigDict(extra='forbid')

class Question(Strict):
    q: str = Field(min_length=1, description='the question, in capitals; É È Ê À Ç Ù Â Î Ô Û are kept')
    answers: list[tuple[str, int]] = Field(min_length=1, description='[answer, points]; "/" separates accepted variants')
    keep_case: bool = Field(False, description='keep lower-case letters in answers, as the original marks some')

class Questions(Strict):
    main: list[Question] = Field(min_length=1, max_length=F.N_A, description='main rounds')
    fast_money: list[Question] | None = Field(None, max_length=F.N_B, description='Fast Money; absent: the main list is reused')

class Settings(Strict):
    answer_seconds: int | None = Field(None, ge=1, le=99, description='time allowed to type an answer')
    main_theme: bool | None = None
    think_music: bool | None = None
    timer: bool | None = None
    bullseye_round: bool | None = None
    family_colours: Literal['name'] | None = Field(None, description='"name": each family\'s skin and hair drawn from its name, in play')

FileName = Annotated[str, Field(min_length=1, description='a file beside theme.json')]
QuestionsData = Questions | list[Question]

# ---------------------------------------------------------------- question banks (ADR-0001 of this repository)
# What the game can show in a question, by language: French gives up the punctuation its accented capitals are
# drawn over (ACCENTS); answers are typed on a grid of letters and digits, so they hold nothing else.
SHOWN = {'fr': set("ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789 ,.'\"?&!$-") | set(ACCENTS) | set(UNACCENT),
         'en': set("ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789 ,.'\"?&!$-#()+/;=[]^")}
TYPED = set('ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789 /')
FAST_MONEY_ANSWERS = 6                                   # a typed answer nobody listed scores nothing

class BankQuestion(Strict):
    q: str = Field(min_length=1, description='the question; see the bank rules in the README')
    answers: list[tuple[str, int]] = Field(min_length=1, description='[answer, points]; capitals; "/" separates accepted spellings')

class Bank(Strict):
    model_config = ConfigDict(extra='forbid', title='Family Fraud question bank', populate_by_name=True)
    schema_: str | None = Field(None, alias='$schema')
    language: Literal['fr', 'en']
    title: str = Field(min_length=1)
    authors: list[Annotated[str, Field(min_length=1)]] = Field(min_length=1)
    source: Literal['sondage', 'inventé'] = Field(description='where the points come from: a survey, or invented')
    main: list[BankQuestion] | None = Field(None, description='main rounds')
    fast_money: list[BankQuestion] | None = Field(None, description='Fast Money: at least %d answers each' % FAST_MONEY_ANSWERS)

    @model_validator(mode='after')
    def playable(self):
        assert self.main or self.fast_money, 'une banque a besoin de main, de fast_money, ou des deux'
        problems = []
        for series in ('main', 'fast_money'):
            for i, x in enumerate(getattr(self, series) or [], 1):
                where = '%s %d « %s »' % (series, i, x.q)
                bad = sorted(set(x.q.upper()) - SHOWN[self.language])
                if bad: problems.append('%s : le jeu ne sait pas afficher %s' % (where, ' '.join(bad)))
                for a, _ in x.answers:
                    if set(''.join(UNACCENT.get(c, c) for c in a.upper())) - TYPED:
                        problems.append('%s : réponse « %s » : seuls les lettres, les chiffres, les espaces et / se tapent' % (where, a))
                if series == 'fast_money' and len(x.answers) < FAST_MONEY_ANSWERS:
                    problems.append('%s : %d réponses, %d au moins' % (where, len(x.answers), FAST_MONEY_ANSWERS))
        assert not problems, '; '.join(problems)
        return self

class QuestionsFromBanks(Strict):
    banks: list[FileName] = Field(min_length=1, description='bank files, merged in this order: beside theme.json, else from the repository')

PYDANTIC_FR = {          # pydantic's English messages, said in French for theme and bank authors (ADR-0002)
    'missing': 'clé obligatoire', 'extra_forbidden': 'clé inconnue', 'string_type': 'doit être un texte',
    'int_type': 'doit être un nombre entier', 'int_parsing': 'doit être un nombre entier', 'bool_type': 'doit être true ou false',
    'bool_parsing': 'doit être true ou false', 'list_type': 'doit être une liste', 'dict_type': 'doit être un objet',
    'tuple_type': 'doit être une liste', 'json_invalid': 'JSON illisible',
    'literal_error': 'doit être {expected}', 'too_short': 'au moins {min_length} élément(s)',
    'too_long': 'au plus {max_length} élément(s)', 'string_too_short': 'au moins {min_length} caractère(s)',
    'string_too_long': 'au plus {max_length} caractère(s)', 'greater_than_equal': 'doit valoir au moins {ge}',
    'less_than_equal': 'doit valoir au plus {le}',
}

def said(x):
    """one pydantic error -> its message in French; our own assertions are already in French"""
    if x['type'] in ('assertion_error', 'value_error'):
        return x['msg'].removeprefix('Assertion failed, ').removeprefix('Value error, ')
    ctx = {k: str(v).replace(' or ', ' ou ') for k, v in x.get('ctx', {}).items()}
    try: return PYDANTIC_FR[x['type']].format(**ctx)
    except KeyError: return x['msg']

def unreadable(e):
    """a theme or bank file that cannot be read -> pydantic-shaped errors"""
    if isinstance(e, ValidationError): return e.errors()
    return [{'loc': (), 'type': 'value_error', 'msg': 'fichier introuvable' if isinstance(e, OSError) else 'JSON illisible (%s)' % e}]

REPOSITORY = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def read_bank(path):
    """one bank file, validated -> dict. Exits with one line per problem, each naming the file."""
    try:
        return Bank.model_validate(json.load(open(path, encoding='utf-8'))).model_dump(exclude_none=True, exclude={'schema_'})
    except OSError:
        sys.exit('%s : banque introuvable' % path)
    except ValueError as e:
        sys.exit('\n'.join('%s : %s%s' % (path, '.'.join(map(str, x['loc'])) + ' : ' if x['loc'] else '', said(x))
                            for x in unreadable(e)))

def merge_banks(theme_dir, names, language):
    """-> {'main': [...], 'fast_money': [...] if any, 'from_banks': [...], 'repeats': n}; stops on any bank problem"""
    seen, out, report, repeats, problems = set(), {'main': [], 'fast_money': []}, [], 0, []
    for name in names:
        path = next((p for p in (os.path.join(theme_dir, name), os.path.join(REPOSITORY, name)) if os.path.exists(p)), None)
        if path is None: problems.append('%s : banque introuvable' % name); continue
        try: b = read_bank(path)
        except SystemExit as e: problems.append(str(e)); continue
        if b['language'] != language: problems.append('%s : la banque est en %s, le thème en %s' % (name, b['language'], language)); continue
        counts = []
        for series in ('main', 'fast_money'):
            kept = 0
            for x in b.get(series, []):
                key = x['q'].strip().upper()
                if key in seen: repeats += 1; continue
                seen.add(key); out[series].append(x); kept += 1
            counts.append(kept)
        report.append('%s: %d + %d' % (os.path.basename(name), *counts))
    if problems: sys.exit('\n'.join(problems))
    out['main'] = out['main'][:F.N_A]; out['fast_money'] = out['fast_money'][:F.N_B]
    if not out['fast_money']: del out['fast_money']       # no Fast Money: the main series is reused, as before
    return dict(out, from_banks=report, repeats=repeats)
TextsData = dict[str, str]
PalettesData = dict[str, list[list[str] | None]]   # None: a row the screen does not use
InstrumentsData = list[Annotated[list[int], Field(min_length=8, max_length=8)]]

class Credit(Strict):
    author: str = Field(min_length=1, description='who made the file')
    licence: str = Field(min_length=1, description='an SPDX identifier, such as CC-BY-SA-4.0, or a short text')
    source: str = Field('', description='where it comes from: an address, a description; the model, if a model made it')
    made: Literal['personne', 'photo', 'agent', 'modèle', 'domaine public', "jeu d'origine"] = Field(
        description="how it was made; \"jeu d'origine\" declares material taken from the original game")

    @model_validator(mode='after')
    def model_named(self):
        assert self.made != 'modèle' or self.source.strip(), 'nommez le modèle dans source'
        return self

class Theme(Strict):
    model_config = ConfigDict(extra='forbid', title='Family Fraud theme', populate_by_name=True)
    schema_: str | None = Field(None, alias='$schema')
    name: str | None = None
    language: Literal['fr', 'en'] = Field('fr', description='fr draws the accented capitals; en has no accents')
    questions: FileName | QuestionsFromBanks | QuestionsData | None = None
    questions2: list[Question] | None = Field(None, description='deprecated: Fast Money when "questions" is a list')
    settings: Settings | None = None
    family_names: list[Annotated[str, Field(min_length=1, max_length=10)]] | None = Field(None, min_length=8, max_length=8)
    texts: FileName | TextsData | None = Field(None, description='interface text by ROM offset, same length or shorter')
    screens: dict[str, FileName] = Field({}, description='background layers: ' + ', '.join(SCREENS))
    palettes: FileName | PalettesData | None = None
    tiles: dict[str, FileName] = Field({}, description='tile sheets: ' + ', '.join(list(TILESETS) + list(PACKED)))
    sign: FileName | None = None
    logo: FileName | None = None
    contestants: list[FileName] | None = Field(None, min_length=1, max_length=2)
    families: list[Annotated[list[FileName], Field(min_length=5, max_length=5)]] | None = Field(
        None, min_length=1, max_length=4, description='1 to 4 families of five portraits, left to right; the n-th replaces '
        'the n-th family Select offers')
    sounds: dict[str, FileName] | None = Field(None, description='sample number -> mono WAV')
    instruments: FileName | InstrumentsData | None = None
    music: dict[str, str] | None = Field(None, description='song number -> MIDI file, or a melody such as "C4 D4 E4:2 R"')
    credits: dict[str, Credit] | None = Field(None, description='optional: file -> who made it, how, under which licence')

    @field_validator('screens')
    @classmethod
    def known_screens(cls, v):
        bad = set(v) - set(SCREENS); assert not bad, 'décor(s) inconnu(s) : %s ; connus : %s' % (', '.join(sorted(bad)), ', '.join(SCREENS))
        return v

    @field_validator('tiles')
    @classmethod
    def known_tiles(cls, v):
        bad = set(v) - set(TILESETS) - set(PACKED); assert not bad, 'planche(s) inconnue(s) : %s' % ', '.join(sorted(bad))
        return v

    @field_validator('families')
    @classmethod
    def not_with_contestants(cls, v, info):
        assert v is None or not info.data.get('contestants'), 'families dessine déjà les candidats ; retirez contestants'
        for n in range(len(v or [])):
            sheet = LINEUP_SHEETS[n]
            assert sheet not in info.data.get('tiles', {}), 'tiles.%s est dessinée par la famille %d du thème ; retirez l\'une des deux' % (sheet, n + 1)
        return v

    @field_validator('sounds', 'music')
    @classmethod
    def numbered(cls, v):
        assert v is None or all(k.isdigit() for k in v), 'les clés sont des nombres écrits en texte, comme "13"'
        return v

FAMILY_LETTERS = NAMES_END - NAMES - 8                    # 49: the eight computer family names share this room, less their 8 ends

def read_theme(theme_dir):
    """theme.json and every JSON file it names, validated; every other file it names must exist.
    -> the theme as a dict, with JSON files already loaded. Exits with one line per problem."""
    path = os.path.join(theme_dir, 'theme.json'); problems = []
    try:
        theme = Theme.model_validate(json.load(open(path, encoding='utf-8'))).model_dump(exclude_none=True, exclude={'schema_'})
    except (OSError, ValueError) as e:
        sys.exit('\n'.join('%s : %s : %s' % (path, '.'.join(map(str, x['loc'])) or '-', said(x)) for x in unreadable(e)))
    for key, shape in (('questions', QuestionsData), ('texts', TextsData), ('palettes', PalettesData), ('instruments', InstrumentsData)):
        if isinstance(theme.get(key), str):
            f = os.path.join(theme_dir, theme[key])
            try: theme[key] = TypeAdapter(shape).dump_python(TypeAdapter(shape).validate_json(open(f, 'rb').read()))
            except OSError: problems.append('%s : fichier introuvable' % f)
            except ValidationError as e: problems += ['%s : %s : %s' % (f, '.'.join(map(str, x['loc'])), said(x)) for x in e.errors()]
    if isinstance(theme.get('questions'), dict) and 'banks' in theme['questions']:
        theme['questions'] = merge_banks(theme_dir, theme['questions']['banks'], theme['language'])
    q = theme.get('questions')
    if theme['language'] == 'en' and q:
        q = q if isinstance(q, dict) else {'main': q}
        problems += ['questions : pas de lettre accentuée en anglais : %s' % x['q'] for s in ('main', 'fast_money') for x in q.get(s) or []
                     if any(c in UNACCENT for c in x['q'].upper())]
    named = [theme.get('sign'), theme.get('logo')] + theme.get('contestants', []) + [f for family in theme.get('families', []) for f in family] + list(theme['screens'].values()) + list(theme['tiles'].values())
    named += list(theme.get('sounds', {}).values()) + [v for v in theme.get('music', {}).values() if v.lower().endswith(('.mid', '.midi'))]
    problems += ['%s : fichier introuvable' % os.path.join(theme_dir, f) for f in named if f and not os.path.exists(os.path.join(theme_dir, f))]
    problems += ['credits : %s : aucun fichier du thème ne porte ce nom' % f for f in theme.get('credits', {}) if f not in named]
    letters = sum(map(len, theme.get('family_names', [])))
    if letters > FAMILY_LETTERS: problems.append('family_names : %d lettres en tout, %d de plus que les %d que le jeu peut tenir' % (letters, letters - FAMILY_LETTERS, FAMILY_LETTERS))
    for f in [v for v in theme.get('music', {}).values() if v.lower().endswith(('.mid', '.midi'))]:
        path = os.path.join(theme_dir, f)
        if os.path.exists(path):
            try: midi_voices(path)
            except Exception: problems.append('%s : pas un fichier MIDI que le générateur sait lire' % path)
    if theme.get('sounds'):
        import ffsound as S
        paths = [os.path.join(theme_dir, f) for f in theme['sounds'].values()]
        if all(os.path.exists(p) for p in paths):
            size = sum((len(S.read_wav(p)) + 15) // 16 * 9 for p in paths); room = S.AREA_END - S.BASE
            if size > room: problems.append('sounds : %d octets une fois encodés, plus que les %d que le jeu réserve à tous ses sons' % (size, room))
    if problems: sys.exit('\n'.join(problems))
    return theme

def check(path):
    """a bank file or a theme folder, validated without the ROM"""
    if os.path.isfile(path): read_bank(path); print('%s : banque correcte' % path)
    else: read_theme(path); print('%s : thème correct' % path)

# ---------------------------------------------------------------- build, extract, self-test
def load(rom_path):
    rom = open(rom_path, 'rb').read()
    assert rom[0x7FC0:0x7FCB] == b'FAMILY FEUD' and len(rom) == 0x80000, 'pas la ROM attendue'
    return rom

def build(theme_dir, rom_path, out_path):
    theme = read_theme(theme_dir)
    inside = lambda name: os.path.join(theme_dir, name)
    data = lambda key: theme[key]                        # read_theme has loaded the JSON files a theme names
    orig = load(rom_path); rom = bytearray(orig); done = []
    if theme.get('questions'):
        q = data('questions'); q = q if isinstance(q, dict) else {'main': q, 'fast_money': theme.get('questions2')}
        second = q.get('fast_money') or q['main']        # no second list: reuse the main one, so nothing stays original
        language = theme['language']; texts = [question_text(x, language) for x in q['main'] + second]
        if q.get('from_banks'): done.append('banques %s, %d doublon(s) retiré(s)' % (', '.join(q['from_banks']), q['repeats']))
        if fit_token_table(rom, orig, texts): done.append('table de lettres propre')
        if language == 'fr' and any(c in ACCENTS.values() for s in texts for c in s.split('%')[0]): patch_accent_glyphs(rom); done.append('lettres accentuées')
        patch_questions(rom, orig, q['main'], 'A', language); patch_questions(rom, orig, second, 'B', language)
        done.append('%d + %d questions' % (len(q['main']), len(second)))
    if theme.get('settings'): patch_settings(rom, orig, theme['settings']); done.append('réglages')
    if theme.get('settings', {}).get('family_colours') == 'name':     # a theme family at Select position 1 draws in row 4
        patch_family_colours(rom, orig, row4=not theme.get('contestants') and len(theme.get('families', [])) < 2)
        done.append('couleurs des familles tirées des noms')
    if theme.get('texts'): patch_texts(rom, orig, data('texts')); done.append('%d textes' % len(data('texts')))
    if theme.get('family_names'): patch_names(rom, theme['family_names']); done.append('noms des familles')
    if theme.get('palettes'): patch_palettes(rom, data('palettes')); done.append('palettes')
    if theme.get('sign'): patch_sign(rom, load_grid(inside(theme['sign']), 'sign')); done.append('enseigne')
    if theme.get('logo'): done.append('logo (tolérance %d px, %d/%d tuiles)' % patch_logo(rom, load_grid(inside(theme['logo']), 'logo')))
    if theme.get('music'): done += patch_music(rom, orig, theme['music'], theme_dir)
    for name, f in theme.get('screens', {}).items():
        n = patch_screen(rom, orig, name, inside(f)); done.append('décor %s : %d cases redessinées' % (name, n))
    for name, f in theme.get('tiles', {}).items():
        n = (patch_tileset if name in TILESETS else patch_packed)(rom, orig, name, inside(f)); done.append('%s : %d tuiles redessinées' % (name, n))
    if theme.get('instruments'): patch_instruments(rom, data('instruments')); done.append('instruments')
    if theme.get('sounds'): done.append('%d sons réencodés' % patch_sounds(rom, orig, theme['sounds'], theme_dir))
    if theme.get('contestants'):
        patch_contestants(rom, [inside(f) for f in theme['contestants']]); done.append('%d image(s) de candidat' % len(theme['contestants']))
    if theme.get('families'):
        try: patch_families(rom, orig, [[inside(f) for f in family] for family in theme['families']])
        except AssertionError as e: sys.exit('%s : families : %s' % (theme_dir, e))
        done.append('%d famille(s) du thème' % len(theme['families']))
    rom = F.fix_checksum(rom)
    logo_stream(rom)                                     # self-check: the independent readers must still parse everything
    for s, _ in M.songs(rom): M.parse_song(rom, s)
    for series in 'AB':
        for i in range(SERIES[series][1]): assert F.ENTRY.match(F.decode(rom, F.entry_offset(rom, series, i))[0])
    os.makedirs(os.path.dirname(out_path) or '.', exist_ok=True)   # build/ does not exist in a fresh clone
    open(out_path, 'wb').write(rom)
    print('%s: %s -> %s' % (theme.get('name', theme_dir), ', '.join(done), out_path))

def extract(rom_path, theme_dir):
    """write everything the generator understands from a ROM into an editable theme folder"""
    orig = load(rom_path); os.makedirs(os.path.join(theme_dir, 'music'), exist_ok=True)
    dump = lambda name, obj: json.dump(obj, open(os.path.join(theme_dir, name), 'w'), indent=1, ensure_ascii=False)
    dump('questions.json', extract_questions(orig))
    dump('texts.json', {'0x%05x' % at: s for at, s in find_texts(orig).items()})
    music = {}
    for n in range(len(M.songs(orig))):
        extract_midi(orig, n, os.path.join(theme_dir, 'music', '%02d.mid' % n)); music[str(n)] = 'music/%02d.mid' % n
    os.makedirs(os.path.join(theme_dir, 'screens'), exist_ok=True)
    for name in SCREENS: extract_screen(orig, name, os.path.join(theme_dir, 'screens', name + '.png'))
    import ffpack as K, ffsound as S
    os.makedirs(os.path.join(theme_dir, 'sounds'), exist_ok=True); sounds = {}
    for k in range(len(S.directory(orig))):
        S.write_wav(os.path.join(theme_dir, 'sounds', '%02d.wav' % k), S.decode(S.sample_bytes(orig, k)[0])); sounds[str(k)] = 'sounds/%02d.wav' % k
    dump('instruments.json', [list(orig[S.INSTRUMENTS + 8*i: S.INSTRUMENTS + 8*i + 8]) for i in range(S.N_INSTRUMENTS)])
    dump('palettes.json', extract_palettes(orig))
    os.makedirs(os.path.join(theme_dir, 'tiles'), exist_ok=True)
    for name, (off, n, bpp, (row, first)) in TILESETS.items():
        sheet_png(os.path.join(theme_dir, 'tiles', name + '.png'), orig[off:off + n * 8 * bpp], n, bpp, colours_at(orig, row + 2 * first, 1 << bpp))
    for name, (blocks, shown, row) in PACKED.items():
        data = K.unpack(orig, blocks[0])[0]
        sheet_png(os.path.join(theme_dir, 'tiles', name + '.png'), data, shown or len(data) // 32, 4, colours_at(orig, row))
    sheets = {name: 'tiles/%s.png' % name for name in list(TILESETS) + list(PACKED)}
    dump('theme.json', {'name': os.path.basename(os.path.normpath(theme_dir)), 'questions': 'questions.json', 'texts': 'texts.json',
                        'settings': dict({'answer_seconds': orig[TIMER_SITES[0]] - 1}, **{k: True for k in OPTIONS}), 'family_names': extract_names(orig), 'palettes': 'palettes.json', 'screens': {name: 'screens/%s.png' % name for name in SCREENS},
                        'tiles': sheets, 'music': music, 'instruments': 'instruments.json', 'sounds': sounds})
    print('extrait dans %s : 2 séries de questions, %d textes, %d morceaux, %d décors, %d planches, palettes' % (theme_dir, len(find_texts(orig)), len(music), len(SCREENS), len(sheets)))

def selftest(rom_path):
    """extract, rebuild, and require the same content back"""
    import tempfile
    with tempfile.TemporaryDirectory() as tmp:
        extract(rom_path, tmp); out = os.path.join(tmp, 'out.sfc'); build(tmp, rom_path, out)
        a, b = load(rom_path), load(out)
        for series in 'AB':
            for i in range(SERIES[series][1]):
                assert F.decode(a, F.entry_offset(a, series, i))[0] == F.decode(b, F.entry_offset(b, series, i))[0], (series, i)
        assert find_texts(a) == find_texts(b)
        assert extract_names(a) == extract_names(b)
        for name, (m, tiles, _) in SCREENS.items(): assert a[m:m+0x800] == b[m:m+0x800], name   # untouched pictures change nothing
        for rows in PALETTES.values():
            for off in rows: assert off is None or a[off:off+32] == b[off:off+32]
        for off, n, bpp, _ in TILESETS.values(): assert a[off:off + n*8*bpp] == b[off:off + n*8*bpp]
        import ffsound as S
        assert a[S.INSTRUMENTS:S.AREA_END] == b[S.INSTRUMENTS:S.AREA_END]   # sounds and instruments untouched
        import ffpack as K
        for blocks, _, _ in PACKED.values():
            for blk in blocks: assert K.unpack(a, blk)[0] == K.unpack(b, blk)[0]
        for (sa, _), (sb, _) in zip(M.songs(a), M.songs(b)):
            pa, pb = M.parse_song(a, sa), M.parse_song(b, sb)
            ta, tb = song_timeline(pa), song_timeline(pb)   # chord notes may come back in another order
            assert [sorted(x) for x in ta[0]] == [sorted(x) for x in tb[0]] and ta[1] == tb[1]
            assert pa['voices'] == pb['voices'] and pa['tempo'] == pb['tempo']
        changed = sum(x != y for x, y in zip(a, b))
        print('selftest correct : mêmes questions, textes, musiques, sons, décors, planches et couleurs après l\'aller-retour (%d octets placés autrement)' % changed)

if __name__ == '__main__':
    cmd = sys.argv[1] if len(sys.argv) > 1 else ''
    if cmd == 'extract': extract(*sys.argv[2:4])
    elif cmd == 'selftest': selftest(sys.argv[2])
    elif cmd == 'build': build(*sys.argv[2:5])
    elif cmd == 'check': check(sys.argv[2])
    elif cmd == 'look': look(*sys.argv[2:5])
    elif cmd == 'preview': preview(*sys.argv[2:5])
    elif cmd == 'similar': similar(sys.argv[2:])
    elif cmd == 'schema': print(json.dumps((Bank if sys.argv[2:] == ['bank'] else Theme).model_json_schema(by_alias=True), indent=1, ensure_ascii=False))
    else: sys.exit(USAGE)
