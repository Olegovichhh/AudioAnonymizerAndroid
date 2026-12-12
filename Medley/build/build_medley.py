#!/usr/bin/env python3
"""Reproducible build of output/Medley_Orchestra_Logic.mid.

Pipeline: source extraction (exact pitch/onset mapping) -> role separation per quote ->
harmonic reduction (lead / bass / 4 harmony voices, transitions composed from
plan/MODULATION_MAP.md) -> orchestration onto 40 named tracks -> SMF Type 1 export.
Run from the project root:  python3 build/build_medley.py
"""
import json, math, sys
from collections import defaultdict
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import mido
from lib import (ROOT, PPQ, N, P, B, nn, seq, shift, window, src_notes, dedup, quant, take,
                 voice_chords, merge_ties, load_json, log, stat, STATS, LOG, bar_of)
from harmony import pcs_window, name_chord
import lepestok_transcription as LT

# =============================================================== tracks
TRACKS = [  # (name, range lo, hi, sustaining?)
    ('01 WW Piccolo', 74, 108, 1), ('02 WW Flute 1', 60, 98, 1), ('03 WW Flute 2', 60, 98, 1),
    ('04 WW Oboe 1', 58, 89, 1), ('05 WW Oboe 2', 58, 89, 1), ('06 WW English Horn', 52, 82, 1),
    ('07 WW Clarinet 1', 50, 94, 1), ('08 WW Clarinet 2', 50, 94, 1), ('09 WW Bass Clarinet', 34, 79, 1),
    ('10 WW Bassoon 1', 34, 76, 1), ('11 WW Bassoon 2', 34, 76, 1),
    ('12 BR Horn 1', 41, 72, 1), ('13 BR Horn 2', 41, 72, 1), ('14 BR Horn 3', 41, 72, 1), ('15 BR Horn 4', 41, 72, 1),
    ('16 BR Trumpet 1', 52, 82, 1), ('17 BR Trumpet 2', 52, 82, 1), ('18 BR Trumpet 3', 52, 82, 1),
    ('19 BR Trombone 1', 40, 70, 1), ('20 BR Trombone 2', 40, 70, 1), ('21 BR Bass Trombone', 34, 65, 1),
    ('22 BR Tuba', 26, 65, 1),
    ('23 PRC Timpani', 38, 57, 0), ('24 PRC Orchestral Percussion', 0, 127, 0), ('25 PRC Tubular Bells', 60, 77, 0),
    ('26 KEY Concert Piano', 21, 108, 0), ('27 KEY Harp', 23, 104, 0),
    ('28 STR Violin I', 55, 100, 1), ('29 STR Violin II', 55, 100, 1), ('30 STR Viola', 48, 88, 1),
    ('31 STR Cello', 36, 84, 1), ('32 STR Contrabass', 28, 55, 1),
    ('33 RHY Drum Kit', 0, 127, 0), ('34 RHY Electric Bass', 28, 67, 0), ('35 RHY Electric Guitar', 40, 88, 0),
    ('36 RHY Acoustic Guitar', 40, 88, 0), ('37 RHY Pop Keys', 36, 96, 0), ('38 RHY Synth Lead', 48, 96, 1),
    ('39 RHY Synth Pad', 36, 96, 1), ('40 RHY Aux Percussion', 0, 127, 0),
]
UNPITCHED = {'24 PRC Orchestral Percussion', '33 RHY Drum Kit', '40 RHY Aux Percussion'}
T = {k[3:].split(' ', 1)[1] if False else k: k for k, *_ in TRACKS}
def tk(short):
    for k, *_ in TRACKS:
        if k.endswith(short):
            return k
    raise KeyError(short)
RANGE = {k: (lo, hi) for k, lo, hi, _ in TRACKS}
SUSTAIN = {k for k, lo, hi, s in TRACKS if s}
PARTS = defaultdict(list)      # track -> [N]
PEDAL = []                     # piano sustain changes (beat, value)

# =============================================================== dynamics
DYN_PTS = [(1, .32), (4, .36), (5, .42), (8, .48), (9, .45), (12, .66), (13, .70), (20, .76), (21, .80), (27, .9),
           (28, .96), (29, .58), (32, .64), (36, .86), (37, .80), (44, .84), (52, .96), (53, .58), (56, .62),
           (60, .78), (64, .9), (65, .95), (68, 1.0), (69, .74), (72, .78), (76, .9), (77, .84), (84, .86),
           (92, .96), (93, .9), (100, .92), (108, 1.0), (110, .8), (111, .62), (112, .56), (114, .45),
           (116, .34), (117, .38), (124, .44), (125, .5), (132, .6), (133, .64), (141, .84), (142, .86),
           (143, .5), (146, .56), (150, .86), (151, .70), (158, .74), (159, .85), (166, .88), (174, .96),
           (175, .86), (178, .72), (179, .6), (182, .7), (186, .95), (187, 1.0), (198, 1.0)]

def dyn(t):
    b = t / 4 + 1
    for (b0, v0), (b1, v1) in zip(DYN_PTS, DYN_PTS[1:]):
        if b0 <= b <= b1:
            return v0 + (v1 - v0) * (b - b0) / (b1 - b0) if b1 > b0 else v1
    return DYN_PTS[-1][1]

def vel_of(base, n):
    d = dyn(n.s)
    v = base * (0.5 + 0.5 * d) + (n.v - 80) * 0.35
    return max(18, min(127, int(round(v))))

# =============================================================== add helpers
def add(track, notes, base=80, octave=0, legato=1.0, minlen=0.06, keep_vel=False, fold=True):
    tr = tk(track) if not track[:2].isdigit() else track
    lo, hi = RANGE[tr]
    for n in notes:
        p = n.p + 12 * octave
        if fold and tr not in UNPITCHED:
            while p < lo:
                p += 12; stat('octave_fold')
            while p > hi:
                p -= 12; stat('octave_fold')
        v = n.v if keep_vel else vel_of(base, n)
        PARTS[tr].append(N(n.s, max(minlen, n.d * legato), p, v, n.src))

def sustain_line(notes, until=None):
    """Extend each note to the next onset (legato line for winds/strings)."""
    ns = sorted(notes, key=lambda n: n.s)
    out = []
    for i, n in enumerate(ns):
        nxt = ns[i + 1].s if i + 1 < len(ns) else (until if until else n.e)
        m = n.copy(); m.d = max(n.d, nxt - n.s) if nxt - n.s < 4.01 else n.d
        out.append(m)
    return out

def top_line(notes, minvel=0):
    """Highest note per onset."""
    g = defaultdict(list)
    for n in notes:
        g[round(n.s, 3)].append(n)
    return [max(v, key=lambda n: n.p) for k, v in sorted(g.items()) if max(v, key=lambda n: n.p).v >= minvel]

def low_line(notes):
    g = defaultdict(list)
    for n in notes:
        g[round(n.s, 3)].append(n)
    return [min(v, key=lambda n: n.p) for k, v in sorted(g.items())]

def minus(a, b):
    ids = {id(x) for x in b}
    return [x for x in a if id(x) not in ids]

def in_bars(notes, b0, b1):
    return window(notes, B(b0), B(b1 + 1))

def chord_notes(t, dur, pitches, vel=80, src='composed'):
    return [N(t, dur, p, vel, src) for p in pitches]

# =============================================================== reduction store
RED = {'lead': [], 'bass': [], 'h1': [], 'h2': [], 'h3': [], 'h4': []}
HARM = []   # (bar, beat, chord, function, comment) for documentation
QUOTE_LEAD = defaultdict(list)  # section -> lead notes (with src mapping)
QUOTE_BASS = defaultdict(list)
PAD_CHORDS = []  # (start, dur, pcs, section) for QA vs source

def red_voices(chords, lo=48, hi=79, n=4, section=''):
    v = voice_chords(chords, lo, hi, n)
    for i, k in enumerate(['h1', 'h2', 'h3', 'h4'][:n]):
        RED[k] += v[i]
    for c in chords:
        PAD_CHORDS.append((c[0], c[1], c[2], section))
    return v

def explicit_voices(bar0, rows, beat_len=4.0, section=''):
    """rows: list of (chord_name, function, bass, [v1..v4]) one per bar. Returns voices incl. bass."""
    out = {'bass': [], 'h1': [], 'h2': [], 'h3': [], 'h4': []}
    for i, (nm, fn, bass, ups) in enumerate(rows):
        t = B(bar0 + i)
        out['bass'].append(N(t, beat_len, P(bass), 80, f'{section} bar{bar0 + i}'))
        for k, u in zip(['h1', 'h2', 'h3', 'h4'], ups):
            out[k].append(N(t, beat_len, P(u), 70, f'{section} bar{bar0 + i}'))
        HARM.append((bar0 + i, 1, nm, fn, section))
    for k in out:
        RED[k if k != 'bass' else 'bass'] += out[k]
    return out

# ================================================================ source roles
V_RH = src_notes('volna', [1]); V_LH = src_notes('volna', [2])
VI_LEAD = quant(dedup(src_notes('virus', [8]), key='dup_virus'), key='quant_virus')
VI_PAD = quant(dedup(src_notes('virus', [4]), key='dup_virus'), key='quant_virus')
VI_SAW = quant(dedup(src_notes('virus', [5]), key='dup_virus'), key='quant_virus')
VI_BASS = quant(dedup(src_notes('virus', [6]), key='dup_virus'), key='quant_virus')
VI_BASS2 = quant(dedup(src_notes('virus', [3]), key='dup_virus'), key='quant_virus')
SO_LEAD = dedup(src_notes('solnyshko', [1]), key='dup_solnyshko')
SO_BASS = dedup(src_notes('solnyshko', [4]), key='dup_solnyshko')
SO_RIFF = dedup(src_notes('solnyshko', [3]), key='dup_solnyshko')
SO_OCT = dedup(src_notes('solnyshko', [8]), key='dup_solnyshko')
SO_OCT12 = dedup(src_notes('solnyshko', [12]), key='dup_solnyshko')
SO_STAB = dedup(src_notes('solnyshko', [10]), key='dup_solnyshko')
SO_PAD5 = dedup(src_notes('solnyshko', [5]), key='dup_solnyshko')
SO_ORG = dedup(src_notes('solnyshko', [9]), key='dup_solnyshko')
ZI_RH = src_notes('zima', [1]); ZI_LH = src_notes('zima', [2])

def lepestok(bars, gb0):
    rh, lh = [], []
    for i, b in enumerate(bars):
        r, l, ch = LT.BARS[b]
        t = B(gb0 + i)
        for o, d, ps in r:
            for k, p in enumerate(ps):
                rh.append(N(t + o, d, p, 84 if k == len(ps) - 1 else 72, f'lepestok:pdf b{b}:{o + 1:g}'))
        for o, d, ps in l:
            for p in ps:
                lh.append(N(t + o, d, p, 70, f'lepestok:pdf b{b}:{o + 1:g}'))
    return rh, lh

def auto_chords(notes, b0, b1, step=2.0, k=3):
    """Half-bar pitch-class sets from source texture (duration-weighted, bass pc first)."""
    out = []
    dn = [dict(start=n.s, dur=n.d, pitch=n.p) for n in notes]
    for bar in range(b0, b1 + 1):
        for h in range(int(4 / step)):
            t0 = B(bar) + h * step
            w, bass = pcs_window(dn, t0, t0 + step)
            order = sorted(range(12), key=lambda i: -w[i])
            pcs = [i for i in order if w[i] > 0][:k]
            if bass is not None and bass % 12 in pcs:
                pcs.remove(bass % 12)
            if bass is not None:
                pcs = [bass % 12] + pcs[:k - 1] + ([pcs[k - 1]] if len(pcs) >= k else [])
            out.append((t0, step, pcs[:k + 1]))
    return out

def table_chords(bar0, names, per_bar=1):
    pcmap = {'Cm': [0, 3, 7], 'Ab': [8, 0, 3], 'Bb': [10, 2, 5], 'G': [7, 11, 2], 'Fm': [5, 8, 0], 'Fm7': [5, 8, 0, 3],
             'Db': [1, 5, 8], 'Dbmaj7': [1, 5, 8, 0], 'Eb': [3, 7, 10], 'C5': [0, 7], 'C7no3': [0, 7, 10], 'Fm/C': [0, 5, 8],
             'Dbadd9': [1, 5, 8, 3], 'Ebm': [3, 6, 10], 'Cb': [11, 3, 6], 'Bb5': [10, 5], 'Bbm': [10, 1, 5],
             'Db/Ab': [8, 1, 5], 'Ebsus': [3, 10, 8]}
    out = []
    step = 4 / per_bar
    for i, nm in enumerate(names):
        t = B(bar0) + i * step
        out.append((t, step, pcmap[nm]))
        HARM.append((bar_of(t), 1 + (t - B(bar_of(t))), nm, '', 'quote'))
    return out

# =============================================================== section A: Volna 1-28
def section_A():
    # ---- 1-8 = Volna 1-8
    rh = take(V_RH, 1, 8, 1); lh = take(V_LH, 1, 8, 1)
    mel = top_line(rh, minvel=55)          # melody encoded by velocity (dyad top notes v55+)
    inner = minus(rh, mel)
    bass = low_line(lh); lhup = minus(lh, bass)
    QUOTE_LEAD['A 1-8 (Volna 1-8)'] += mel; QUOTE_BASS['A 1-8 (Volna 1-8)'] += bass
    RED['lead'] += mel; RED['bass'] += bass
    ch = auto_chords(rh + lh, 1, 8); red_voices(ch, 55, 79, 4, 'Volna 1-8')
    add('Concert Piano', in_bars(rh + lh, 1, 4), 66)
    add('Concert Piano', in_bars(inner + lh, 5, 8), 60)
    add('Clarinet 1', sustain_line(in_bars(mel, 1, 4)), 72)
    add('Violin I', sustain_line(in_bars(mel, 5, 8)), 76)
    add('Flute 1', sustain_line(in_bars(mel, 5, 8)), 66)
    add('Violin II', [n for n in in_bars(inner, 5, 8) if n.p >= 74], 56, legato=1.6)  # lower dyad notes
    add('Harp', shift([n for n in in_bars(inner, 5, 8) if n.p < 74], 12), 58)
    add('Cello', sustain_line(bass), 64)
    add('Contrabass', sustain_line(in_bars(bass, 3, 8)), 58, octave=-1)
    add('Viola', sustain_line(lhup), 54)
    v = voice_chords(ch[8:], 55, 74, 3)
    for vv in v:
        add('Synth Pad', merge_ties(vv), 44)
    PARTS[tk('Timpani')] += roll(B(1), 2, P('G2'), 34, 52) + roll(B(8, 3), 2, P('D3'), 40, 78)
    PARTS[tk('Orchestral Percussion')] += roll(B(8, 1), 4, 51, 30, 88, step=0.125)
    PARTS[tk('Tubular Bells')] += [N(B(1), 3, P('G4'), 52), N(B(5), 3, P('G4'), 58)]
    # ---- 9-12 = Volna 25-28 (motivic pre-chorus over G pedal)
    rh = take(V_RH, 25, 28, 9); lh = take(V_LH, 25, 28, 9)
    pulse = [n for n in rh if n.p == P('G3')]; dy = minus(rh, pulse)
    chrom = [n for n in dy if n.p < P('G4')]; g4 = [n for n in dy if n.p == P('G4')]
    bass = [n for n in lh if n.p <= P('G2')]; lhup = minus(lh, bass)
    lowb = low_line(lh)          # G1 on 1, then the moving LH bass (Bb2 / D3 / C3) as in the source
    lhup = minus(lh, lowb)
    RED['lead'] += merge_ties([n.copy(d=0.5) for n in chrom]); RED['bass'] += lowb
    QUOTE_BASS['A 9-12 (Volna 25-28)'] += lowb
    ch = auto_chords(rh + lh, 9, 12); red_voices(ch, 55, 79, 4, 'Volna 25-28')
    add('Concert Piano', rh + lh, 64)
    add('Viola', pulse, 60, legato=0.8)
    add('Violin II', dy, 58, legato=0.8)
    hl = [N(B(9 + i), 4, p, 70, 'volna chromatic inner') for i, p in enumerate([P('D4'), P('Eb4'), P('E4'), P('D4')])]
    add('Horn 2', hl, 64); add('Horn 1', [N(B(9), 16, P('G4'), 66, 'volna G4 pedal')], 60)
    add('Bassoon 1', sustain_line([n for n in lhup if n.p >= P('A3') or n.p == P('Bb3')]), 56)
    add('Bassoon 2', sustain_line([n for n in lhup if n.p < P('A3') and n.p != P('Bb3')]), 56)
    add('Cello', sustain_line(lhup), 60)
    add('Contrabass', sustain_line(lowb), 62)
    add('Electric Bass', in_bars(lowb, 11, 12), 70)
    for b in range(9, 13):
        PARTS[tk('Timpani')].append(N(B(b), 0.9, P('G2'), vel_of(70, N(B(b), 1, 0))))
    PARTS[tk('Timpani')] += roll(B(12, 3), 2, P('D3'), 50, 96)
    # ---- 13-20 = Volna 29-36 (B1) and 21-28 = Volna 37-44 (B2)
    volna_B1(29, 36, 13, tutti=False)
    volna_B2(37, 44, 21)

def volna_split_B1(sb0, sb1, gb0):
    rh = take(V_RH, sb0, sb1, gb0); lh = take(V_LH, sb0, sb1, gb0)
    mel = [n for n in rh if n.d >= 1.5]
    cell = minus(rh, mel)
    g = defaultdict(list)
    for n in lh:
        g[round(n.s, 3)].append(n)
    bass = [min(v, key=lambda n: n.p) for k, v in sorted(g.items()) if len(v) >= 2]
    arp = minus(lh, bass)
    return rh, lh, mel, cell, bass, arp

def volna_B1(sb0, sb1, gb0, tutti):
    rh, lh, mel, cell, bass, arp = volna_split_B1(sb0, sb1, gb0)
    gb1 = gb0 + (sb1 - sb0)
    lab = f"{'A' if not tutti else 'Reprise'} {gb0}-{gb1} (Volna {sb0}-{sb1})"
    QUOTE_LEAD[lab] += mel; QUOTE_BASS[lab] += bass
    RED['lead'] += mel; RED['bass'] += bass
    ch = auto_chords(rh + lh, gb0, gb1); red_voices(ch, 52, 76, 4, f'Volna {sb0}-{sb1}')
    pad = voice_chords(ch, 53, 72, 4)
    if not tutti:
        add('Violin I', mel, 96, legato=1.0)
        add('Cello', mel, 90, octave=-1)
        add('Flute 1', in_bars(mel, gb0 + 4, gb1), 78, octave=1)
        add('Concert Piano', rh + lh, 74)
        add('Viola', cell, 64, legato=0.7)
        add('Electric Guitar', cell, 58, legato=0.5)
        add('Harp', arp, 60)
        add('Electric Bass', bass, 84)
        add('Contrabass', bass, 72)
        for i, k in enumerate(['Horn 4', 'Horn 3', 'Horn 2', 'Horn 1']):
            add(k, merge_ties(pad[i]), 58)
        add('Violin II', merge_ties(pad[3]), 60, octave=1 if pad[3] and pad[3][0].p < 67 else 0)
        for vv in pad[:3]:
            add('Synth Pad', merge_ties(vv), 46)
        drums_style(gb0, gb1, 'poprock', fills={gb1: 'snare'}, crash={gb0, gb0 + 4})
        aux_shaker(gb0, gb1, 46)
    else:
        # general climax: wide brass + string octaves
        for k, o in (('Horn 1', 0), ('Horn 3', 0), ('Horn 2', -1), ('Horn 4', -1)):
            add(k, mel, 104, octave=o)
        add('Trumpet 1', mel, 102); add('Trumpet 2', mel, 92, octave=-1)
        add('Violin I', mel, 108, octave=1); add('Violin II', mel, 104); add('Cello', mel, 100, octave=-1)
        add('Piccolo', in_bars(mel, gb0 + 4, gb1), 82, octave=1); add('Flute 1', mel, 88, octave=1)
        add('Oboe 1', mel, 86); add('Clarinet 1', mel, 84)
        add('Concert Piano', rh + lh, 92)
        add('Viola', cell, 82, legato=0.7); add('Clarinet 2', cell, 70, legato=0.6)
        add('Electric Guitar', cell, 74, legato=0.5); add('Pop Keys', cell, 66, legato=0.6)
        add('Harp', arp, 74)
        add('Electric Bass', bass, 98); add('Contrabass', bass, 92); add('Tuba', bass, 90)
        add('Bass Trombone', bass, 88); add('Bassoon 2', bass, 80)
        for i, k in enumerate(['Bassoon 1', 'Trombone 2', 'Trombone 1', 'Trumpet 3']):
            add(k, merge_ties(pad[i]), 82)
        add('Bass Clarinet', merge_ties(pad[0]), 70, octave=-1)
        for vv in pad[:3]:
            add('Synth Pad', merge_ties(vv), 60)
        add('Oboe 2', merge_ties(pad[3]), 72); add('Flute 2', merge_ties(pad[3]), 70, octave=1)
        add('English Horn', merge_ties(pad[2]), 66)
        drums_style(gb0, gb1, 'rockbig', fills={gb1: 'toms'}, crash={gb0, gb0 + 2, gb0 + 4, gb0 + 6})
        aux_tamb(gb0, gb1, 70)
        for b in range(gb0, gb1 + 1):
            c = ch[(b - gb0) * 2]
            root = c[2][0]
            PARTS[tk('Tubular Bells')].append(N(B(b), 2.5, 60 + ((root - 0) % 12) if 60 + root % 12 <= 77 else 48 + root % 12, vel_of(86, N(B(b), 1, 0))))
            PARTS[tk('Timpani')].append(N(B(b), 0.5, timp_pitch(root), vel_of(100, N(B(b), 1, 0))))
        PARTS[tk('Orchestral Percussion')] += [N(B(gb0), 2, 49, 110), N(B(gb0 + 4), 2, 49, 104)]

def volna_B2(sb0, sb1, gb0):
    rh = take(V_RH, sb0, sb1, gb0); lh = take(V_LH, sb0, sb1, gb0)
    gb1 = gb0 + (sb1 - sb0)
    inner = [n for n in rh if 67 <= n.p <= 72 and abs((n.s % 4) - 1.0) < 1e-6 or 67 <= n.p <= 72 and abs((n.s % 4) - 3.0) < 1e-6]
    inner = [n for n in inner if bar_of(n.s) < gb1]
    rest = minus(rh, inner)
    top = [n for n in rest if n.p >= P('D5')]
    lowoct = minus(rest, top)
    g = defaultdict(list)
    for n in lh:
        g[round(n.s, 3)].append(n)
    bass = [min(v, key=lambda n: n.p) for k, v in sorted(g.items()) if len(v) >= 2]
    arp = minus(lh, bass)
    lab = f'A {gb0}-{gb1} (Volna {sb0}-{sb1})'
    QUOTE_LEAD[lab] += top; QUOTE_BASS[lab] += bass
    RED['lead'] += top; RED['bass'] += bass
    ch = auto_chords(rh + lh, gb0, gb1); red_voices(ch, 52, 76, 4, f'Volna {sb0}-{sb1}')
    pad = voice_chords(ch, 50, 70, 4)
    add('Violin I', top, 96, legato=0.9); add('Violin II', lowoct + [n for n in rest if n.p < P('D5') and n not in lowoct], 86, legato=0.9)
    add('Flute 1', in_bars(top, gb0 + 4, gb1), 80); add('Oboe 1', in_bars(top, gb0 + 4, gb1), 80)
    inl = sustain_line(inner)
    add('Horn 1', inl, 90); add('Horn 2', inl, 86); add('Clarinet 1', inl, 76); add('Viola', inl, 80)
    add('Concert Piano', rh + lh, 82)
    add('Cello', [n for n in lh if n not in bass and n.p < P('C3')] + [n.copy(p=n.p + 12) for n in bass], 78)
    add('Harp', arp, 62)
    add('Electric Bass', bass, 92); add('Contrabass', bass, 84)
    add('Bass Trombone', merge_ties([n.copy(d=max(n.d, 1.0)) for n in in_bars(bass, gb0 + 4, gb1)]), 78)
    add('Tuba', merge_ties([n.copy(d=max(n.d, 1.0)) for n in in_bars(bass, gb0 + 4, gb1)]), 74)
    add('Horn 3', merge_ties(pad[2]), 70); add('Horn 4', merge_ties(pad[1]), 70)
    add('Trombone 1', merge_ties(pad[3]), 72); add('Trombone 2', merge_ties(pad[1]), 68)
    for i, k in enumerate(['Trumpet 3', 'Trumpet 2', 'Trumpet 1']):
        add(k, merge_ties(in_bars(pad[i + 1], gb0 + 4, gb1)), 74, octave=1 if pad[i + 1] and pad[i + 1][0].p < 60 else 0)
    for vv in pad[:3]:
        add('Synth Pad', merge_ties(vv), 50)
    drums_style(gb0, gb1, 'agitato', fills={gb1: 'toms'}, crash={gb0, gb0 + 4})
    aux_shaker(gb0, gb1, 56)
    PARTS[tk('Timpani')] += [N(B(gb0), 1, P('G2'), 92), N(B(gb0 + 4), 1, P('G2'), 96)] + roll(B(gb1, 1), 3.5, P('D3'), 60, 110)
    PARTS[tk('Tubular Bells')] += [N(B(gb0), 3, P('D5'), 82), N(B(gb0 + 4), 3, P('D5'), 88)]
    PARTS[tk('Orchestral Percussion')] += [N(B(gb0), 2, 49, 96)] + roll(B(gb1, 1), 3.75, 51, 50, 112, step=0.125)

# =============================================================== percussion helpers
def roll(t, dur, pitch, v0, v1, step=0.125):
    n = int(round(dur / step))
    return [N(t + i * step, step * 0.9, pitch, int(v0 + (v1 - v0) * i / max(1, n - 1)), 'roll') for i in range(n)]

TIMP = {0: 'C3', 2: 'D3', 3: 'Eb3', 5: 'F2', 7: 'G2', 8: 'Ab2', 9: 'A2', 10: 'Bb2', 1: 'Db3', 4: 'E3', 6: 'Gb2', 11: 'B2'}
def timp_pitch(pc):
    return P(TIMP[pc % 12])

K = dict(kick=36, snare=38, side=37, clap=39, esnare=40, hh=42, ph=44, oh=46, crash=49, ride=51, bell=53,
         splash=55, crash2=57, china=52, t1=50, t2=48, t3=47, t4=45, t5=43, t6=41)

def hit(t, note, v, d=0.1, track='33 RHY Drum Kit'):
    PARTS[track].append(N(t, d, note, max(1, min(127, int(v))), 'drums'))

def drums_style(b0, b1, style, fills=None, crash=(), nokick=()):
    fills = fills or {}
    for b in range(b0, b1 + 1):
        t = B(b); d = dyn(t); A = 0.55 + 0.45 * d
        if b in fills:
            fill(b, fills[b], style); continue
        if b in crash:
            hit(t, K['crash'], 112 * A, 1.0)
        if style == 'poprock':
            for i in range(8):
                hit(t + i * .5, K['hh'], (88 if i % 2 == 0 else 64) * A)
            if b not in nokick:
                for x in (0, 1.5, 2.5): hit(t + x, K['kick'], (104 if x == 0 else 88) * A)
            for x in (1, 3): hit(t + x, K['snare'], 102 * A)
        elif style == 'agitato':
            for i in range(16):
                hit(t + i * .25, K['hh'], (90 if i % 4 == 0 else 70 if i % 2 == 0 else 52) * A)
            for x in (0, 0.75, 2, 2.5): hit(t + x, K['kick'], (108 if x in (0, 2) else 86) * A)
            for x in (1, 3): hit(t + x, K['snare'], 108 * A)
            hit(t + 3.75, K['snare'], 58 * A)
        elif style in ('dance', 'dancebig'):
            for x in range(4): hit(t + x, K['kick'], 112 * A)
            for x in (1, 3): hit(t + x, K['snare'], 98 * A); hit(t + x, K['clap'], 92 * A)
            for x in range(4): hit(t + x + .5, K['oh'], 84 * A, 0.4); hit(t + x + .75, K['ph'], 58 * A)
            if style == 'dancebig':
                for i in range(16):
                    if i % 2: hit(t + i * .25, K['hh'], 54 * A)
                hit(t, K['ride'], 70 * A)
        elif style == 'halftime':
            for i in range(8): hit(t + i * .5, K['hh'], (80 if i % 2 == 0 else 56) * A)
            hit(t, K['kick'], 104 * A); hit(t + 1.75, K['kick'], 80 * A); hit(t + 2, K['snare'], 104 * A)
        elif style == 'ballad':
            for i in range(8): hit(t + i * .5, K['hh'], (60 if i % 2 == 0 else 42) * A)
            hit(t, K['kick'], 82 * A); hit(t + 2, K['kick'], 70 * A); hit(t + 3, K['side'], 74 * A)
            hit(t + 1, K['side'], 62 * A)
        elif style == 'rock':
            for i in range(8): hit(t + i * .5, K['ride'] if b % 8 >= 4 else K['hh'], (92 if i % 2 == 0 else 70) * A)
            for x in (0, 1.5, 2.5): hit(t + x, K['kick'], (110 if x == 0 else 94) * A)
            for x in (1, 3): hit(t + x, K['snare'], 112 * A)
        elif style == 'rockbig':
            for i in range(8): hit(t + i * .5, K['ride'], (96 if i % 2 == 0 else 76) * A)
            for x in (0, 1.5, 2, 2.5): hit(t + x, K['kick'], (116 if x == 0 else 96) * A)
            for x in (1, 3): hit(t + x, K['snare'], 118 * A)
        elif style == 'light':
            for i in range(8): hit(t + i * .5, K['hh'], (70 if i % 2 == 0 else 48) * A)
            hit(t, K['kick'], 92 * A); hit(t + 2, K['kick'], 84 * A)
            for x in (1, 3): hit(t + x, K['side'], 80 * A)

def fill(b, kind, style):
    t = B(b); A = 0.55 + 0.45 * dyn(t)
    if kind == 'snare':
        for x in (0, 1.5): hit(t + x, K['kick'], 100 * A)
        for i in range(4): hit(t + i * .5, K['hh'], 70 * A)
        for i in range(8): hit(t + 2 + i * .25, K['snare'], (60 + i * 6) * A)
    elif kind == 'toms':
        hit(t, K['kick'], 108 * A); hit(t + 1, K['snare'], 110 * A)
        for i in range(4): hit(t + i * .5, K['hh'], 72 * A)
        seqt = [K['snare'], K['snare'], K['t1'], K['t1'], K['t2'], K['t2'], K['t4'], K['t4'],
                K['t5'], K['t5'], K['t6'], K['t6']]
        for i, nt in enumerate(seqt): hit(t + 1 + i * .25, nt, (78 + i * 3) * A)
        for x in (1, 2, 3): hit(t + x, K['kick'], 96 * A)
    elif kind == 'build':     # 16th snare crescendo over whole bar
        for i in range(16): hit(t + i * .25, K['snare'], (46 + i * 4) * A)
        for x in range(4): hit(t + x, K['kick'], 96 * A)
    elif kind == 'build32':
        for i in range(32): hit(t + i * .125, K['snare'], (60 + i * 2) * A)
        for x in range(4): hit(t + x, K['kick'], 100 * A)
    elif kind == 'stops':     # four unison hits (Virus src bar 57)
        for x in range(4):
            hit(t + x, K['kick'], 118 * A); hit(t + x, K['snare'], 112 * A); hit(t + x, K['china'], 104 * A, 0.5)
    elif kind == 'dancefill':
        for x in range(4): hit(t + x, K['kick'], 110 * A)
        for x in (1, 3): hit(t + x, K['clap'], 92 * A)
        for i in range(8): hit(t + 2 + i * .25, K['snare'], (64 + i * 6) * A)

def aux_shaker(b0, b1, base):
    for b in range(b0, b1 + 1):
        t = B(b); A = 0.55 + 0.45 * dyn(t)
        for i in range(16):
            hit(t + i * .25, 70, (base + (14 if i % 4 == 2 else 0) - (8 if i % 2 else 0)) * A, 0.1, '40 RHY Aux Percussion')

def aux_tamb(b0, b1, base):
    for b in range(b0, b1 + 1):
        t = B(b); A = 0.55 + 0.45 * dyn(t)
        for i in range(8):
            hit(t + i * .5, 54, (base + (16 if i % 2 else 0)) * A, 0.1, '40 RHY Aux Percussion')

def strum(chords, track, base, pattern=((0, .5), (1, .5), (1.5, .5), (2.5, .5), (3, .5), (3.5, .5)), lo=52, hi=72):
    """Guitar-style strum from (start, dur, pcs) -- real voicing: root-5th-octave-third stack."""
    out = []
    for (s, d, pcs) in chords:
        root = pcs[0]
        r = 40 + (root - 4) % 12          # lowest root from E2
        stack = [r, r + 7, r + 12] + [r + 12 + ((pc - root) % 12) for pc in pcs[1:3]]
        stack = sorted(set(p for p in stack if 40 <= p <= 79))
        bar0 = s
        for (o, dd) in pattern:
            if o < d - 1e-6:
                for k, p in enumerate(stack):
                    out.append(N(bar0 + o + k * 0.012, min(dd, d - o) * 0.9, p, 80 - (0 if o % 1 == 0 else 10)))
    add(track, out, base)

# =============================================================== T1 29-36 Gm -> Am
def trans_T1():
    rows = [('Gm', 'i Gm', 'G2', ['Bb3', 'D4', 'G4', 'Bb4']),
            ('Gm/Bb', 'i6 Gm', 'Bb2', ['G3', 'D4', 'G4', 'Bb4']),
            ('C7/Bb', 'V4/2 of F', 'Bb2', ['G3', 'E4', 'G4', 'C5']),
            ('F/A', 'I6 F = VI6 Am', 'A2', ['F3', 'F4', 'A4', 'C5']),
            ('Dm/A', 'iv6/4 Am', 'A2', ['F3', 'F4', 'A4', 'D5']),
            ('Bø7/D', 'iiø6/5 Am', 'D3', ['A3', 'F4', 'B4', 'D5']),
            ('E7(b9)', 'V7(b9) Am', 'E2', ['G#3', 'F4', 'B4', 'D5']),
            ('E7', 'V7 Am', 'E2', ['G#3', 'E4', 'B4', 'D5'])]
    v = explicit_voices(29, rows, section='T1')
    lead = (seq(29, 'Bb4:2 A4:0.5 Bb4:0.5 D5:1') + seq(30, 'D5:2 C5:1 Bb4:1') + seq(31, 'C5:1.5 Bb4:0.5 E5:2') +
            seq(32, 'F5:2 E5:1 C5:1') + seq(33, 'D5:2 F5:1 A5:1') + seq(34, 'A5:1.5 F5:0.5 D5:1 B4:1') +
            seq(35, 'F5:2 E5:1 D5:1') + seq(36, 'E5:4.5'))
    RED['lead'] += lead
    add('Violin I', lead, 90); add('Oboe 1', in_bars(lead, 29, 32), 80); add('Flute 1', in_bars(lead, 33, 36), 80, octave=1)
    # cellos: Volna rhythmic cell (from Volna 29) on chord roots/fifths
    cell = []
    for i, r in enumerate(rows):
        bp = P(r[2]) + (12 if P(r[2]) < P('C3') else 0)
        for h in (0, 2):
            for o, d in ((0.25, .25), (0.5, .5), (1.0, .5), (1.5, .25), (1.75, .25)):
                cell.append(N(B(29 + i) + h + o, d, bp, 84, 'Volna cell (src 29 RH)'))
    add('Cello', cell, 82, legato=0.9)
    # violas: chromatic tenor line D-Eb-E-F (Rachmaninoff inner chromaticism)
    add('Viola', seq(29, 'D4:4') + seq(30, 'D4:2 Eb4:2') + seq(31, 'E4:4') + seq(32, 'F4:4') + seq(33, 'F4:4') +
        seq(34, 'F4:4') + seq(35, 'F4:4') + seq(36, 'E4:4'), 72)
    # horns open the F area (31-34), then dominant
    add('Horn 1', v['h3'][2:8], 70); add('Horn 2', v['h2'][3:8], 66); add('Horn 3', v['h1'][3:8], 62)
    add('Violin II', v['h4'][:], 64, octave=0)
    add('Clarinet 1', v['h3'][0:3], 58); add('Clarinet 2', v['h2'][0:3], 56)
    add('Contrabass', v['bass'], 70); add('Bassoon 2', v['bass'][4:], 62); add('Bassoon 1', v['h1'][4:], 60)
    # piano: sequence of the Volna intro figure (8th broken chords) on each harmony
    pno = []
    for i, r in enumerate(rows):
        ups = [P(x) for x in r[3]]; bp = P(r[2])
        pat = [ups[3] + 12, ups[1] + 12, ups[2] + 12, ups[1] + 12, ups[3] + 12, ups[2] + 12, ups[1] + 12, ups[2] + 12]
        for k, p in enumerate(pat):
            pno.append(N(B(29 + i) + k * .5, .5, p, 76 if k % 2 == 0 else 62, 'T1 piano'))
        pno += [N(B(29 + i), 2, bp, 74), N(B(29 + i) + 2, 2, bp + 7 if bp + 7 <= P('G3') else bp - 5, 64)]
    add('Concert Piano', pno, 72)
    # bass guitar: roots, then 8th pulse (dance prep)
    eb = []
    for i, r in enumerate(rows):
        bp = P(r[2]) - (12 if P(r[2]) >= P('C3') else 0)
        if i < 4:
            eb.append(N(B(29 + i), 3.5, bp, 80))
        else:
            eb += [N(B(29 + i) + k * .5, .45, bp + (12 if k % 2 else 0), 84 if k % 2 == 0 else 70) for k in range(8)]
    add('Electric Bass', eb, 80)
    syn = voice_chords([(B(29 + i), 4, [P(r[2]) % 12] + [P(x) % 12 for x in r[3]]) for i, r in enumerate(rows)], 55, 74, 3)
    for s in syn: add('Synth Pad', merge_ties(s), 48)
    drums_style(29, 32, 'light'); drums_style(33, 35, 'poprock'); fill(36, 'build', '')
    PARTS[tk('Timpani')] += [N(B(29), 1, P('G2'), 70), N(B(35), 1, P('E3'), 84)] + roll(B(36), 4, P('E3'), 50, 104)
    PARTS[tk('Orchestral Percussion')] += roll(B(36), 4, 51, 40, 104)

# =============================================================== B: Virus 37-68
VIRUS_CH = ['Am', 'F', 'C', 'G']
def section_B():
    # ---- 37-52 = Virus 29-44: chorus harmony Am-F-C-G (from String1), lead = track 8 'Grand' line
    lead = take(VI_LEAD, 29, 44, 37)
    pad = take(VI_PAD, 29, 44, 37)
    saw = take(VI_SAW, 29, 44, 37)
    bass = take(VI_BASS, 29, 44, 37)
    QUOTE_LEAD['B 37-52 (Virus 29-44, track 8 line)'] += lead
    QUOTE_BASS['B 37-52 (Virus 29-44, track 6)'] += bass
    RED['lead'] += lead; RED['bass'] += bass
    chords = [(B(b), 4, {'Am': [9, 0, 4], 'F': [5, 9, 0], 'C': [0, 4, 7], 'G': [7, 11, 2]}[VIRUS_CH[(b - 37) % 4]]) for b in range(37, 53)]
    for b in range(37, 53):
        HARM.append((b, 1, VIRUS_CH[(b - 37) % 4], ['i', 'VI', 'III', 'VII'][(b - 37) % 4] + ' Am', 'Virus quote (String1/Bass1)'))
    red_voices(chords, 52, 76, 4, 'Virus 29-44')
    add('Synth Lead', in_bars(lead, 37, 44), 92); add('Violin I', in_bars(lead, 37, 44), 88)
    add('Violin I', in_bars(lead, 45, 52), 100, octave=1); add('Violin II', in_bars(lead, 45, 52), 96)
    add('Flute 1', in_bars(lead, 45, 52), 86, octave=1); add('Trumpet 1', in_bars(lead, 45, 52), 88)
    add('Synth Pad', pad, 62)
    add('Viola', [n for n in pad if n.p < 72], 66); add('Violin II', in_bars([n for n in pad if n.p >= 72], 37, 44), 64)
    add('Horn 1', in_bars([n for n in pad if n.p >= 72], 45, 52), 72, octave=-1)
    add('Horn 2', in_bars([n for n in pad if 69 <= n.p < 72], 45, 52), 70, octave=-1)
    add('Horn 3', in_bars([n for n in pad if n.p < 69], 45, 52), 68, octave=-1)
    add('Pop Keys', saw, 70, legato=0.8)
    add('Electric Bass', bass, 92)
    roots = [N(B(b), 2, {'Am': P('A1'), 'F': P('F1'), 'C': P('C2'), 'G': P('G1')}[VIRUS_CH[(b - 37) % 4]], 84) for b in range(37, 53)]
    add('Contrabass', roots, 72); add('Cello', roots, 70, octave=1)
    add('Tuba', in_bars(roots, 45, 52), 66); add('Bass Trombone', in_bars(roots, 45, 52), 64, octave=1)
    strum(chords, 'Acoustic Guitar', 62)
    add('Clarinet 1', in_bars(saw, 45, 52), 58, legato=0.6)
    drums_style(37, 52, 'dance', fills={44: 'dancefill', 52: 'toms'}, crash={37, 45})
    aux_shaker(37, 52, 52)
    PARTS[tk('Orchestral Percussion')] += [N(B(37), 2, 49, 100), N(B(45), 2, 49, 104)]
    PARTS[tk('Timpani')] += [N(B(b), .5, timp_pitch(chords[b - 37][2][0]), vel_of(90, N(B(b), 1, 0))) for b in range(45, 53)]
    # ---- 53-68 = Virus 45-60: hook over A pedal; source structure: breakdown, snare build, 4 stop-hits, groove
    hook = take(VI_SAW, 45, 60, 53)
    pedal = take(VI_PAD, 45, 60, 53)
    b2 = take(VI_BASS, 45, 60, 53) + take(VI_BASS2, 45, 60, 53)
    QUOTE_LEAD['B 53-68 (Virus 45-60, track 5 hook)'] += hook
    QUOTE_BASS['B 53-68 (Virus 45-60, tracks 3/6; source has no bass 45-57)'] += b2
    RED['lead'] += hook; RED['bass'] += b2
    for b in range(53, 69):
        HARM.append((b, 1, 'Am (A pedal)', 'i Am', 'Virus hook: source harmony = A pedal + hook'))
    red_voices([(B(53), 32, [9, 0, 4]), (B(61), 32, [9, 0, 4])], 52, 76, 4, 'Virus 45-60')
    add('Synth Lead', in_bars(hook, 53, 64), 88, legato=0.9)
    add('Oboe 1', in_bars(hook, 57, 64), 78); add('Clarinet 1', in_bars(hook, 57, 64), 74)
    add('Violin I', in_bars(hook, 61, 68), 98, octave=1); add('Violin II', in_bars(hook, 61, 68), 94)
    add('Trumpet 1', in_bars(hook, 66, 68), 96); add('Synth Lead', in_bars(hook, 66, 68), 94)
    add('Flute 1', in_bars(hook, 66, 68), 88, octave=1); add('Piccolo', in_bars(hook, 66, 68), 80, octave=1)
    add('Synth Pad', pedal, 56)
    add('Violin I', [n for n in in_bars(pedal, 53, 60)], 56)  # A6 pedal of the source string track
    add('Harp', in_bars(hook, 53, 56), 64, octave=-1)
    # contrabass/cello A pedal (supports the source pedal); line cliché in horns (decoration over pedal)
    add('Contrabass', [N(B(53), 16, P('A1'), 60), N(B(61), 16, P('A1'), 76)], 64)
    add('Cello', [N(B(53), 16, P('A2'), 58)], 58)
    add('Cello', [N(B(61) + i * .5, .45, P('A2'), 80) for i in range(32)], 76)  # active 8ths (second phrase)
    cl = seq(61, 'A3:8') + seq(63, 'G#3:8') + seq(65, 'G3:4') + seq(66, 'F#3:4') + seq(67, 'F3:4') + seq(68, 'E3:4')
    add('Horn 1', cl, 78, octave=1); add('Horn 2', cl, 74); add('Viola', cl, 72, octave=1)
    for i, r in enumerate(cl):
        HARM.append((bar_of(r.s), 1, ['Am', 'Am(maj7)/G#', 'Am7/G', 'D/F#', 'Dm/F', 'E'][i], 'line cliché over A pedal (decoration)', 'Virus hook 61-68'))
    add('Electric Bass', b2, 90)
    add('Pop Keys', [N(B(b) + x, .3, p, 70) for b in range(57, 65) for x in (0.5, 1.5, 2.5, 3.5) for p in (P('A4'), P('C5'), P('E5'))], 60)
    # strings tremolo build 57-64
    add('Viola', [N(B(57) + i * .25, .23, P('E4') if i < 64 else P('A4'), 60 + i // 3) for i in range(128) if i % 1 == 0][:0], 60)
    trem = []
    for b in range(57, 65):
        for i in range(16):
            trem.append(N(B(b) + i * .25, .23, P('E4') + (b - 57) // 2 * 1 * 0, 50 + (b - 57) * 6, 'tremolo build'))
    add('Viola', in_bars(trem, 57, 60), 66)
    # 65: four tutti stop-hits on A minor (source bar 57)
    for x in range(4):
        t = B(65) + x
        for trk, ps in (('Trumpet 1', ['E5']), ('Trumpet 2', ['C5']), ('Trumpet 3', ['A4']), ('Trombone 1', ['E4']),
                        ('Trombone 2', ['C4']), ('Bass Trombone', ['A2']), ('Tuba', ['A1']), ('Horn 1', ['A4']),
                        ('Horn 2', ['E4']), ('Violin I', ['A5', 'E6']), ('Violin II', ['C5', 'A5']), ('Viola', ['E4', 'C5']),
                        ('Cello', ['A2', 'E3']), ('Contrabass', ['A1']), ('Electric Bass', ['A1']), ('Concert Piano', ['A1', 'A2', 'E4', 'A4', 'C5', 'E5'])):
            add(trk, [N(t, .45, P(p), 110 if x == 0 else 100) for p in ps], 100)
    add('Synth Lead', in_bars(hook, 65, 65), 96)
    hit(B(53), K['crash'], 110, 1.0); hit(B(53), K['kick'], 110)  # source bar 45: kick + crash, then silence
    for b in range(57, 64): fill(b, 'build', '')
    fill(64, 'build32', ''); fill(65, 'stops', '')
    drums_style(66, 68, 'dancebig', crash={66}, fills={68: 'toms'})
    aux_shaker(66, 68, 56)
    PARTS[tk('Orchestral Percussion')] += roll(B(61), 16, 38, 30, 110, step=0.25) + [N(B(66), 2, 49, 112)] + [N(B(65) + x, .5, 35, 116) for x in range(4)]
    PARTS[tk('Timpani')] += [N(B(65) + x, .5, P('A2'), 112) for x in range(4)] + [N(B(66), 1, P('A2'), 100)]

# =============================================================== T2 69-76 Am -> Cm
def trans_T2():
    rows = [('Am', 'i Am', 'A2', ['A3', 'C4', 'E4', 'A4']),
            ('Am/C', 'i6 Am', 'C3', ['A3', 'C4', 'E4', 'A4']),
            ('Dm/F', 'iv6 Am', 'F2', ['A3', 'D4', 'F4', 'A4']),
            ('Dø7/F', 'iiø6/5 Cm (pivot via iv Am)', 'F2', ['Ab3', 'D4', 'F4', 'C5']),
            ('G7/D', 'V4/3 Cm', 'D3', ['G3', 'D4', 'F4', 'B4']),
            ('Cm/Eb', 'i6 Cm', 'Eb3', ['G3', 'C4', 'Eb4', 'C5']),
            ('Dø7/F', 'iiø6/5 Cm', 'F3', ['Ab3', 'C4', 'D4', 'Ab4']),
            ('G7(b9)', 'V7(b9) Cm', 'G2', ['Ab3', 'B3', 'F4', 'D5'])]
    v = explicit_voices(69, rows, section='T2')
    # hook cell (A E E C B C) sequenced; answers in flutes/oboes
    syn = (seq(69, 'r:0.75 A4:0.75 E5:0.5 E5:0.5 C5:0.5 B4:0.5 C5:0.5') + seq(70, 'A4:1') +
           seq(71, 'D5:0.75 r:0.75 A5:0.5 A5:0.5 F5:0.5 E5:0.5 F5:0.5') + seq(72, 'D5:1') +
           seq(73, 'D5:1 r:0.5 F5:0.5 F5:0.5 D5:0.5 B4:0.5 D5:0.5') + seq(74, 'C5:1') +
           seq(75, 'D5:1') + seq(76, 'F5:1 D5:0.5'))
    ans = (seq(70, 'r:1.5 C6:0.5 C6:0.5 A5:0.5 G#5:0.5 A5:0.5') + seq(72, 'r:1.5 Ab5:0.5 Ab5:0.5 F5:0.5 D5:0.5 F5:0.5') +
           seq(74, 'r:1.5 G5:0.5 G5:0.5 Eb5:0.5 D5:0.5 Eb5:0.5') + seq(75, 'r:1.5 Ab5:0.5 Ab5:0.5 F5:0.5 D5:0.5 F5:0.5'))
    RED['lead'] += syn + ans
    add('Synth Lead', syn, 90); add('Violin I', syn, 84)
    add('Flute 1', ans, 84); add('Oboe 1', ans, 80); add('Flute 2', shift(ans, -12), 70)
    for i, k in enumerate(['Viola', 'Violin II']):
        add(k, v['h' + str(i + 2)], 66)
    add('Horn 1', v['h4'][3:], 70, octave=-1); add('Horn 2', v['h3'][3:], 68); add('Horn 3', v['h2'][3:], 66); add('Horn 4', v['h1'][3:], 64)
    add('Clarinet 1', v['h3'][:3], 60); add('Clarinet 2', v['h2'][:3], 58)
    add('Cello', v['h1'], 70); add('Contrabass', v['bass'], 74)
    add('Trombone 1', v['h2'][5:], 70); add('Trombone 2', v['h1'][5:], 68)
    eb = []
    for i, r in enumerate(rows):
        bp = P(r[2]) - (12 if P(r[2]) >= P('C3') else 0)
        eb += [N(B(69 + i) + k * .5 + .5 * 0, .45, bp + (12 if k % 2 else 0), 90 if k % 2 == 0 else 74) for k in range(8)]
    add('Electric Bass', eb, 88)
    ch = [(B(69 + i), 4, [P(r[2]) % 12] + [P(x) % 12 for x in r[3]]) for i, r in enumerate(rows)]
    pk = []
    for (s, d, pcs) in ch:
        vv = sorted({60 + (pc - 0) % 12 for pc in pcs[1:]})
        for x in (0.5, 1.5, 2.5, 3.5):
            pk += [N(s + x, .3, p, 72) for p in vv]
    add('Pop Keys', pk, 62)
    for s in voice_chords(ch, 55, 74, 3): add('Synth Pad', merge_ties(s), 54)
    drums_style(69, 75, 'dance', crash={69, 73}); fill(76, 'dancefill', '')
    aux_shaker(69, 76, 50)
    PARTS[tk('Timpani')] += [N(B(73), 1, P('D3'), 80)] + roll(B(76), 4, P('G2'), 50, 104)

# =============================================================== C: Solnyshko 77-108
SOL_CH = ['Cm', 'Ab', 'Bb', 'G', 'Ab', 'Fm', 'Bb', 'G']
SOL_FN = ['i', 'VI', 'VII', 'V', 'VI', 'iv', 'VII', 'V']
def section_C():
    lead = take(SO_LEAD, 37, 53, 76)   # includes src 37 pickup B4 (beat 1.5) -> global 76 beat 2.5
    lead = [n for n in lead if n.s >= B(76, 2.5) - 1e-6]
    QUOTE_LEAD['C 77-92 (Solnyshko 38-53, track 1 Words, pickup from 37)'] += lead
    bass = take(SO_BASS, 38, 69, 77)
    QUOTE_BASS['C 77-108 (Solnyshko 38-69, track 4)'] += bass
    RED['lead'] += lead; RED['bass'] += bass
    names = [SOL_CH[(b - 77) % 8] for b in range(77, 109)]
    chords = table_chords(77, names)
    for i, b in enumerate(range(77, 109)):
        HARM[-32 + i] = (b, 1, names[i], SOL_FN[(b - 77) % 8] + ' Cm', 'Solnyshko (roots tr.4/9; thirds from tr.3/8, F-chord third Ab assumed)')
    red_voices(chords, 52, 76, 4, 'Solnyshko 38-69')
    pad = voice_chords(chords, 53, 72, 4)
    # chorus: bright violins / trumpet / synth
    add('Violin I', in_bars(lead, 76, 84), 96); add('Violin II', in_bars(lead, 76, 84), 88, octave=-1)
    add('Synth Lead', in_bars(lead, 76, 84), 88)
    add('Violin I', in_bars(lead, 85, 92), 104, octave=1); add('Violin II', in_bars(lead, 85, 92), 98)
    add('Trumpet 1', in_bars(lead, 85, 92), 96); add('Flute 1', in_bars(lead, 85, 92), 84, octave=1)
    add('Electric Bass', bass, 94)
    roots = [N(B(b), 4, {'Cm': P('C2'), 'Ab': P('Ab1'), 'Bb': P('Bb1'), 'G': P('G1'), 'Fm': P('F1')}[nm], 80) for b, nm in zip(range(77, 109), names)]
    add('Contrabass', roots, 74); add('Cello', [n.copy(d=2) for n in roots] + [n.copy(s=n.s + 2, d=2, p=n.p + 7) for n in roots], 72, octave=1)
    for i, k in enumerate(['Horn 4', 'Horn 3', 'Horn 2', 'Horn 1']):
        add(k, merge_ties(in_bars(pad[i], 77, 92)), 66)
    add('Viola', merge_ties(in_bars(pad[1], 77, 92)), 64)
    for vv in pad[:3]: add('Synth Pad', merge_ties(vv), 56)
    strum(chords[:16], 'Acoustic Guitar', 64)
    add('Pop Keys', take(SO_ORG, 38, 69, 77), 58)
    add('Pop Keys', in_bars(take(SO_RIFF, 38, 53, 77), 84, 92), 62)
    # instrumental reprise 93-108: riff (track 3) lead, octave 16ths (tracks 8/12), stabs (track 10)
    riff = take(SO_RIFF, 54, 69, 93); octs = take(SO_OCT, 54, 69, 93); stab = take(SO_STAB, 54, 69, 93)
    QUOTE_LEAD['C 93-108 (Solnyshko 54-69, track 3 riff)'] += riff
    RED['lead'] += riff
    add('Synth Lead', riff, 86, legato=1.2); add('Flute 1', in_bars(riff, 93, 100), 80, octave=1)
    add('Oboe 1', in_bars(riff, 93, 100), 76)
    add('Violin I', in_bars(riff, 101, 108), 98, octave=1); add('Piccolo', in_bars(riff, 101, 108), 80, octave=1)
    add('Flute 1', in_bars(riff, 101, 108), 86, octave=1); add('Clarinet 1', in_bars(riff, 101, 108), 76)
    add('Violin II', octs, 80, legato=0.9); add('Viola', in_bars(octs, 101, 108), 76, legato=0.9)
    # brass stabs on the 3-3-2 rhythm of track 10, voiced chord tones
    for b, nm in zip(range(93, 109), names[16:]):
        cv = pad_at(pad, B(b))
        ons = sorted({round(n.s - B(b), 3) for n in stab if bar_of(n.s) == b})
        for o in ons:
            for k, p in zip(['Trombone 2', 'Trombone 1', 'Trumpet 3', 'Trumpet 2'], cv):
                add(k, [N(B(b) + o, .22, p + (12 if k.startswith('Trumpet') and p < 60 else 0), 96)], 84)
        add('Trumpet 1', [N(B(b) + o, .22, max(cv) + 12 if max(cv) + 12 <= 79 else max(cv), 100) for o in ons], 88)
    add('Horn 1', merge_ties(in_bars(pad[3], 93, 108)), 76); add('Horn 2', merge_ties(in_bars(pad[2], 93, 108)), 74)
    add('Horn 3', merge_ties(in_bars(pad[1], 93, 108)), 72); add('Horn 4', merge_ties(in_bars(pad[0], 93, 108)), 70)
    add('Tuba', in_bars(roots, 101, 108), 74); add('Bass Trombone', in_bars(roots, 101, 108), 72, octave=1)
    add('Synth Pad', take(SO_PAD5, 54, 69, 93), 60)
    add('Pop Keys', take(SO_OCT12, 54, 69, 93), 56, legato=0.8)
    add('Electric Guitar', [N(n.s, .2, p, 80) for n in stab for p in (n.p, n.p + 7) if 40 <= n.p <= 76], 62)
    drums_style(77, 108, 'dance', fills={84: 'dancefill', 92: 'toms', 100: 'dancefill', 108: 'toms'}, crash={77, 85, 93, 101})
    drums_style(93, 107, 'dancebig', fills={100: 'dancefill'}, crash={93, 101})
    aux_tamb(85, 108, 58)
    PARTS[tk('Timpani')] += [N(B(b), .5, timp_pitch({'Cm': 0, 'Ab': 8, 'Bb': 10, 'G': 7, 'Fm': 5}[nm]), vel_of(92, N(B(b), 1, 0))) for b, nm in zip(range(101, 109), names[24:])]
    PARTS[tk('Orchestral Percussion')] += [N(B(93), 2, 49, 106), N(B(101), 2, 49, 112)]
    PARTS[tk('Tubular Bells')] += [N(B(101), 2, P('C5'), 90), N(B(105), 2, P('C5'), 92)]

def pad_at(pad, t):
    out = []
    for v in pad:
        for n in v:
            if n.s <= t + 1e-6 < n.e:
                out.append(n.p)
    return sorted(out)

# =============================================================== T3 109-116 Cm -> Fm
def trans_T3():
    rows = [('Cm', 'i Cm = v Fm', 'C3', ['G3', 'C4', 'Eb4', 'C5']),
            ('Cm/Eb', 'i6 Cm', 'Eb3', ['G3', 'C4', 'Eb4', 'C5']),
            ('Ab/Eb', 'VI6/4 Cm = III6/4 Fm', 'Eb3', ['Ab3', 'C4', 'Eb4', 'C5']),
            ('Db/F', 'VI6 Fm', 'F2', ['F3', 'Ab3', 'Db4', 'Db5']),
            ('Bbm/F', 'iv6/4 Fm', 'F2', ['F3', 'Db4', 'F4', 'Bb4']),
            ('Gø7/F', 'iiø4/2 Fm', 'F2', ['G3', 'Db4', 'F4', 'Bb4']),
            ('C7/E', 'V6/5 Fm', 'E2', ['G3', 'C4', 'G4', 'Bb4']),
            ('C7(b9)', 'V7(b9) Fm', 'C3', ['Bb3', 'Db4', 'E4', 'C5'])]
    v = explicit_voices(109, rows, section='T3')
    riff = (seq(109, 'C5:0.25 C5:0.5 C5:0.25 C5:0.5 C5:0.25 D5:0.5 Eb5:0.25 Eb5:0.5 Eb5:0.25 Eb5:0.75') +
            seq(110, 'Eb5:0.75 Eb5:0.75 D5:0.75 C5:1.75'))
    cant = (seq(111, 'Eb5:2 C5:1 Ab4:1') + seq(112, 'F5:2 Eb5:1 Db5:1') + seq(113, 'Db5:3 C5:0.5 Db5:0.5') +
            seq(114, 'Bb4:1.5 Ab4:0.5 G4:2'))
    clar = seq(115, 'G4:0.25 F4:0.25 G4:1 C5:1 Bb4:1.5') + seq(116, 'Db5:0.25 C5:0.25 Db5:1 Bb4:1 G4:1.5')
    RED['lead'] += riff + cant + clar
    add('Synth Lead', riff, 84); add('Flute 1', riff, 76, octave=1)
    add('Violin I', cant, 84); add('Viola', cant, 74, octave=-1)
    add('Clarinet 1', clar, 70)
    add('Violin II', v['h4'][:5], 64); add('Viola', v['h3'][:2], 60); add('Cello', v['h1'], 64)
    add('Contrabass', v['bass'], 66)
    add('Horn 1', v['h3'][2:6], 60); add('Horn 2', v['h2'][2:6], 58)
    add('Violin II', v['h3'][5:], 48); add('Viola', v['h2'][5:], 46)
    add('Bassoon 1', v['h1'][6:], 48); add('Bass Clarinet', v['bass'][6:], 46)
    # dance -> halftime -> free: bass guitar dance 8ths 109-110, halftime 111-112, out after
    eb = []
    for i, r in enumerate(rows[:4]):
        bp = P(r[2]) - (12 if P(r[2]) >= P('C3') else 0)
        if i < 2:
            eb += [N(B(109 + i) + k * .5, .45, bp + (12 if k % 2 else 0), 84) for k in range(8)]
        else:
            eb += [N(B(109 + i), 1.5, bp, 80), N(B(109 + i) + 1.75, 2, bp, 70)]
    add('Electric Bass', eb, 82)
    harp = []
    for i, r in enumerate(rows[3:], start=3):
        ps = sorted({P(r[2])} | {P(x) for x in r[3]})
        ar = ps + [p + 12 for p in ps[1:]]
        for k in range(8):
            harp.append(N(B(109 + i) + k * .5, .9, ar[k % len(ar)], 64))
    add('Harp', harp, 60)
    pno = [N(B(109 + i), 4, P(r[2]) - 12 if P(r[2]) >= 40 else P(r[2]), 60) for i, r in enumerate(rows[4:], start=4)]
    pno += [N(B(109 + i) + o, 2, P(x), 52) for i, r in enumerate(rows[4:], start=4) for o in (0, 2) for x in r[3][1:]]
    add('Concert Piano', pno, 52)
    drums_style(109, 110, 'dance'); drums_style(111, 112, 'halftime')
    PARTS[tk('Orchestral Percussion')] += roll(B(113), 8, 51, 30, 70, step=0.25) + [N(B(115), 4, 52, 46)]
    hit(B(113), K['t5'], 70); hit(B(113, 3), K['t6'], 64); hit(B(114), K['t5'], 60); hit(B(114, 3), K['t6'], 54)
    PARTS[tk('Timpani')] += roll(B(115), 3, P('C3'), 30, 56) + roll(B(116), 3.5, P('C3'), 40, 64)
    for s in voice_chords([(B(109 + i), 4, [P(r[2]) % 12] + [P(x) % 12 for x in r[3]]) for i, r in enumerate(rows[:3])], 55, 74, 3):
        add('Synth Pad', merge_ties(s), 50)

# =============================================================== D: Zima 117-142
ZI_TABLE = (['Fm7', 'Fm7', 'Dbmaj7', 'Dbmaj7', 'Eb', 'Eb', 'Fm', 'Fm'] * 2 +
            ['Fm7', 'Fm7', 'Db/Ab', 'Db/Ab', 'Db', 'Db', 'C5', 'C5', 'Fm7', 'Fm7', 'Db/Ab', 'Db/Ab', 'Db', 'Db', 'Fm/C', 'Fm/C'] +
            ['Db', 'Eb', 'C5', 'Fm', 'Db', 'Eb', 'C5', 'Fm', 'Db', 'Eb', 'C7no3', 'Fm', 'Db', 'Eb', 'C5', 'Fm', 'Dbadd9', 'Dbadd9', 'Ebsus', 'Eb'])
ZI_FN = {'Fm7': 'i7', 'Fm': 'i', 'Dbmaj7': 'VImaj7', 'Db': 'VI', 'Db/Ab': 'VI6/4', 'Dbadd9': 'VIadd9', 'Eb': 'VII', 'Ebsus': 'VII(sus4)',
         'C5': 'V (no 3rd in source)', 'C7no3': 'V7 (no 3rd)', 'Fm/C': 'i6/4'}
def section_D():
    rh = take(ZI_RH, 13, 38, 117); lh = take(ZI_LH, 13, 38, 117)
    QUOTE_LEAD['D 117-142 (Zima 13-38, track 1 upper hand)'] += rh
    bass = low_line(lh); lhup = minus(lh, bass)
    QUOTE_BASS['D 117-142 (Zima 13-38, track 2 lower)'] += bass
    RED['lead'] += rh; RED['bass'] += bass
    chords = table_chords(117, ZI_TABLE, per_bar=2)
    for k in range(len(chords)):
        b, bt, nm, _, _ = HARM[-len(chords) + k]
        HARM[-len(chords) + k] = (b, bt, nm, ZI_FN[nm] + ' Fm', 'Zima (LH bass + inner + melody)')
    red_voices(chords, 52, 74, 4, 'Zima 13-38')
    pad = voice_chords(chords, 53, 72, 4)
    # 117-124: cello cantilena, low strings, soft piano
    add('Cello', sustain_line(in_bars(rh, 117, 124)), 80, legato=1.0)
    add('Contrabass', sustain_line(in_bars(bass, 117, 142)), 56)
    add('Concert Piano', in_bars(lh, 117, 142), 54)
    arp = []
    for (s, d, pcs) in chords:
        vv = sorted({60 + pc for pc in pcs})
        pat = [vv[0], vv[1 % len(vv)], vv[2 % len(vv)], vv[1 % len(vv)]]
        for k in range(int(d / .5)):
            arp.append(N(s + k * .5, .5, pat[k % 4] + (12 if k % 4 == 2 else 0), 60 if k % 2 == 0 else 50))
    add('Concert Piano', arp, 46)
    add('Viola', sustain_line(in_bars(lhup, 117, 124)), 52)
    add('Violin II', merge_ties(in_bars(pad[3], 117, 124)), 44, octave=1 if True else 0)
    add('Harp', [N(c[0], 1.5, 48 + c[2][0], 56) for c in chords if (c[0] - B(117)) % 4 == 0][:8], 52)
    # 125-132: violins take melody 8va; inner voices animate (cello = moving LH, violas 8ths)
    add('Violin I', sustain_line(in_bars(rh, 125, 132)), 84, octave=1)
    add('Cello', in_bars(lh, 125, 132), 70)
    vla = []
    for (s, d, pcs) in [c for c in chords if B(125) <= c[0] < B(133)]:
        vv = sorted({55 + (pc - 7) % 12 for pc in pcs})
        for k in range(int(d / .5)):
            vla.append(N(s + k * .5, .5, vv[k % len(vv)], 60))
    add('Viola', vla, 58, legato=0.95)
    add('Horn 1', merge_ties(in_bars(pad[2], 125, 132)), 54); add('Horn 2', merge_ties(in_bars(pad[1], 125, 132)), 52)
    add('Clarinet 1', merge_ties(in_bars(pad[3], 129, 132)), 50)
    add('Electric Bass', [n.copy(d=min(n.d, 1.5)) for n in in_bars(bass, 129, 142)], 64)
    # 133-142: contrasting phrase, gradual string thickening
    add('Violin I', sustain_line(in_bars(rh, 133, 142)), 92, octave=1)
    add('Viola', sustain_line(in_bars(rh, 133, 136)), 78)
    add('Violin II', sustain_line(in_bars(rh, 137, 142)), 86)
    add('Cello', sustain_line(in_bars(rh, 137, 142)), 84, octave=-1)
    add('Cello', in_bars(bass, 133, 136), 72)
    add('Oboe 1', sustain_line(in_bars(rh, 139, 142)), 72)
    for i, k in enumerate(['Horn 4', 'Horn 3', 'Horn 2', 'Horn 1']):
        add(k, merge_ties(in_bars(pad[i], 133, 142)), 64)
    add('Bassoon 1', merge_ties(in_bars(pad[0], 133, 142)), 56); add('Clarinet 2', merge_ties(in_bars(pad[1], 137, 142)), 56)
    add('Flute 2', merge_ties(in_bars(pad[3], 139, 142)), 58, octave=1)
    for vv in pad[:3]: add('Synth Pad', merge_ties(in_bars(vv, 125, 142)), 40)
    add('Harp', [N(B(141) + k * .25, .5, p, 60 + k) for k, p in enumerate([P('Db3'), P('Ab3'), P('Db4'), P('F4'), P('Ab4'), P('Db5'), P('Eb5'), P('F5'),
                                                                           P('Ab5'), P('Db6'), P('Eb6'), P('F6'), P('Ab6'), P('Db7'), P('F6'), P('Db6')])], 66)
    drums_style(125, 132, 'ballad'); drums_style(133, 141, 'light'); fill(142, 'snare', '')
    PARTS[tk('Orchestral Percussion')] += roll(B(142), 4, 51, 30, 86) + [N(B(133), 2, 81, 60)]
    PARTS[tk('Timpani')] += [N(B(133), 1, P('F2'), 70), N(B(137), 1, P('F2'), 76)] + roll(B(142, 1), 3.5, P('Eb3'), 44, 84)

# =============================================================== T4 143-150 Fm -> Eb -> Abm -> Ebm
def trans_T4():
    rows = [('Eb', 'VII Fm = V Abm', 'Eb2', ['G3', 'Bb3', 'Eb4', 'G4']),
            ('Eb/G', 'V6 Abm', 'G2', ['Eb3', 'Bb3', 'Eb4', 'Bb4']),
            ('Abm', 'i Abm = iv Ebm', 'Ab1', ['Eb3', 'Cb4', 'Eb4', 'Ab4']),
            ('Abm/Cb', 'iv6 Ebm', 'Cb2', ['Eb3', 'Cb4', 'Eb4', 'Ab4']),
            ('Cb', 'VI Ebm', 'Cb2', ['Eb3', 'Cb4', 'Eb4', 'Gb4']),
            ('Fø7/Cb', 'iiø4/3 Ebm', 'Cb2', ['F3', 'Cb4', 'Eb4', 'Ab4']),
            ('Bb7/F', 'V4/3 Ebm', 'F2', ['F3', 'Bb3', 'D4', 'Ab4']),
            ('Bb7(b9)', 'V7(b9) Ebm', 'Bb1', ['F3', 'Cb4', 'D4', 'Ab4'])]
    v = explicit_voices(143, rows, section='T4')
    eh = (seq(143, 'G4:2 Ab4:1 Bb4:1') + seq(144, 'Eb5:2 Bb4:2') + seq(145, 'Cb5:2 Bb4:1 Ab4:1') +
          seq(146, 'Ab4:1.5 Bb4:0.5 Cb5:2') + seq(147, 'Eb5:2 Db5:1 Cb5:1') + seq(148, 'Cb5:1 Ab4:1 F4:2') +
          seq(149, 'F4:1 Ab4:1 D5:2') + seq(150, 'Cb5:2 Bb4:1 Ab4:1'))
    RED['lead'] += eh
    add('English Horn', in_bars(eh, 143, 146), 72); add('Clarinet 1', in_bars(eh, 147, 150), 76)
    add('Violin I', in_bars(eh, 147, 150), 82, octave=1)
    add('Cello', v['h1'], 66); add('Contrabass', v['bass'], 64); add('Bass Clarinet', v['bass'][:5], 54)
    add('Viola', v['h2'], 62); add('Violin II', v['h3'][2:], 64)
    add('Horn 1', v['h4'][2:], 64); add('Horn 2', v['h3'][3:], 62); add('Horn 3', v['h2'][4:], 62); add('Horn 4', v['h1'][4:], 60)
    add('Bassoon 1', v['h1'][:4], 54); add('Bassoon 2', v['bass'][4:], 60)
    add('Trombone 1', v['h2'][6:], 70); add('Trombone 2', v['h1'][6:], 68); add('Tuba', v['bass'][6:], 70)
    # b9 Cb resolves to Bb3 (5th of Ebm) on the Lepestok downbeat in the voices that carried it (viola / horn 3 / trombone 1)
    res = [N(B(151), 2, P('Bb3'), 66, 'T4 resolution Cb->Bb')]
    add('Viola', res, 62); add('Horn 3', res, 60); add('Trombone 1', res, 56)
    add('Concert Piano', [N(B(143 + i), 4, P(r[2]), 56) for i, r in enumerate(rows)] +
        [N(B(143 + i) + o, 2, P(x) + 12, 48) for i, r in enumerate(rows) for o in (0, 2) for x in r[3][1:]], 50)
    for s in voice_chords([(B(143 + i), 4, [P(r[2]) % 12] + [P(x) % 12 for x in r[3]]) for i, r in enumerate(rows)], 55, 74, 3):
        add('Synth Pad', merge_ties(s), 46)
    add('Electric Bass', [N(B(147 + i), 3.5, P(rows[4 + i][2]), 70) for i in range(4)], 66)
    drums_style(147, 148, 'light'); fill(149, 'build', ''); fill(150, 'toms', '')
    PARTS[tk('Timpani')] += roll(B(143), 4, P('Eb3'), 30, 60) + [N(B(145), 1, P('Ab2'), 64)] + roll(B(149), 8, P('Bb2'), 50, 108)
    PARTS[tk('Orchestral Percussion')] += roll(B(149), 8, 51, 36, 106, step=0.125)

# =============================================================== E: Lepestok 151-178
LEP_FN = {'Ebm': 'i', 'Ab': 'IV (Dorian, printed C natural)', 'Cb': 'VI', 'Bb(no3)': 'V (no 3rd)', 'Db': 'VII', 'Bbm': 'v'}
def section_E():
    bars1 = list(range(1, 9)); bars2 = list(range(25, 45))
    rh1, lh1 = lepestok(bars1, 151); rh2, lh2 = lepestok(bars2, 159)
    rh, lh = rh1 + rh2, lh1 + lh2
    top = top_line(rh); low_oct = minus(rh, top)
    bass = low_line(lh)
    QUOTE_LEAD['E 151-178 (Lepestok PDF 1-8, 25-44)'] += top
    QUOTE_BASS['E 151-178 (Lepestok PDF LH)'] += bass
    RED['lead'] += top; RED['bass'] += bass
    names = [LT.BARS[b][2] for b in bars1 + bars2]
    pmap = {'Ebm': 'Ebm', 'Ab': 'Ab', 'Cb': 'Cb', 'Bb(no3)': 'Bb5', 'Db': 'Db', 'Bbm': 'Bbm'}
    chords = table_chords(151, [pmap[x] for x in names])
    for k, b in enumerate(range(151, 179)):
        HARM[-28 + k] = (b, 1, names[k], LEP_FN[names[k]] + ' Ebm', 'Lepestok PDF ' + str((bars1 + bars2)[k]))
    red_voices(chords, 52, 74, 4, 'Lepestok PDF')
    pad = voice_chords(chords, 53, 72, 4)
    # 151-158 (PDF 1-8): hook in violins + clean guitar, then flute/violins (octave higher bars 5-7)
    add('Violin I', sustain_line(in_bars(top, 151, 154), until=B(155)), 84); add('Electric Guitar', in_bars(top, 151, 154), 70)
    add('Flute 1', in_bars(top, 155, 158), 80); add('Violin I', in_bars(top, 155, 158), 84)
    add('Concert Piano', in_bars(lh, 151, 158), 66)
    add('Harp', shift(in_bars(lh, 151, 158), 12), 58)
    add('Electric Bass', [N(B(b), 1.5, n, 82) for b in range(151, 159) for n in [low_line(window(lh, B(b), B(b + 1)))[0].p]] +
        [N(B(b) + 2, 1.5, low_line(window(lh, B(b), B(b + 1)))[0].p + 12, 72) for b in range(151, 159)], 78)
    add('Cello', [N(B(b), 4, low_line(window(lh, B(b), B(b + 1)))[0].p + 12, 70) for b in range(151, 159)], 60)
    add('Viola', merge_ties(in_bars(pad[1], 151, 158)), 52); add('Violin II', merge_ties(in_bars(pad[2], 151, 158)), 54)
    add('Horn 1', merge_ties(in_bars(pad[2], 155, 158)), 56); add('Horn 2', merge_ties(in_bars(pad[1], 155, 158)), 54)
    for vv in pad[:3]: add('Synth Pad', merge_ties(in_bars(vv, 151, 178)), 50)
    # bar 158 (PDF 8: RH rest) -> orchestral swell into the chorus
    add('Violin II', [N(B(158) + k * .5, .45, p, 60 + k * 5) for k, p in enumerate([P('Eb4'), P('Ab4'), P('C5'), P('Eb5'), P('Ab5'), P('C6'), P('Eb6'), P('Gb6')])], 70)
    drums_style(152, 157, 'light'); fill(158, 'snare', '')
    aux_shaker(152, 158, 44)
    # 159-174 (PDF 25-40): powerful pop-rock, melody in octaves (as printed)
    t2 = in_bars(top, 159, 174); l2 = in_bars(low_oct, 159, 174)
    add('Violin I', t2, 100); add('Violin II', l2, 94); add('Trumpet 1', t2, 94)
    add('Horn 1', l2, 90); add('Horn 2', l2, 88)
    add('Flute 1', in_bars(t2, 167, 174), 86, octave=1); add('Oboe 1', in_bars(t2, 167, 174), 84)
    add('Trumpet 2', in_bars(l2, 167, 174), 86); add('Clarinet 1', in_bars(l2, 167, 174), 78)
    add('Concert Piano', in_bars(lh, 159, 178), 80)
    lb = in_bars(lh, 159, 178)
    add('Cello', lb, 78, legato=0.95)
    add('Electric Bass', [n.copy(p=low_line(window(lh, B(bar_of(n.s)), B(bar_of(n.s) + 1)))[0].p) for n in lb if (n.s % 0.5) < 1e-6 and n.d >= 0.5] or [], 92, legato=0.9)
    add('Contrabass', [N(B(b), 4 if any(n.d >= .5 for n in window(lh, B(b), B(b) + 1)) else 1, low_line(window(lh, B(b), B(b + 1)))[0].p, 82) for b in range(159, 179)], 76)
    add('Tuba', [N(B(b), 3.5, low_line(window(lh, B(b), B(b + 1)))[0].p, 80) for b in range(163, 175)], 74)
    add('Trombone 1', merge_ties(in_bars(pad[3], 159, 174)), 76); add('Trombone 2', merge_ties(in_bars(pad[1], 159, 174)), 74)
    add('Horn 3', merge_ties(in_bars(pad[2], 159, 174)), 76); add('Horn 4', merge_ties(in_bars(pad[0], 159, 174)), 74)
    add('Viola', merge_ties(in_bars(pad[2], 159, 178)), 72)
    pc = []
    for (s, d, pcs) in chords[8:24]:
        r = 40 + (pcs[0] - 4) % 12
        for k in range(8):
            pc += [N(s + k * .5, .4, r, 80), N(s + k * .5, .4, r + 7, 76), N(s + k * .5, .4, r + 12, 72)]
    add('Electric Guitar', pc, 76)
    strum(chords[8:28], 'Acoustic Guitar', 62)
    drums_style(159, 174, 'rock', fills={166: 'snare', 174: 'toms'}, crash={159, 163, 167, 171})
    aux_tamb(159, 174, 60)
    PARTS[tk('Timpani')] += [N(B(b), .5, timp_pitch(chords[b - 151][2][0]), vel_of(96, N(B(b), 1, 0))) for b in range(159, 175, 2)]
    PARTS[tk('Orchestral Percussion')] += [N(B(159), 2, 49, 108), N(B(167), 2, 49, 112)]
    PARTS[tk('Tubular Bells')] += [N(B(159), 2, P('Eb5'), 84), N(B(167), 2, P('Eb5'), 88)]
    # 175-178 (PDF 41-44): closing phrase with triplets -> winds + strings
    t3_ = in_bars(top, 175, 178); l3 = in_bars(low_oct, 175, 178)
    add('Violin I', t3_, 92); add('Violin II', l3, 86); add('Flute 1', t3_, 80); add('Oboe 1', t3_, 78)
    add('Clarinet 1', l3, 74); add('Horn 1', l3, 70)
    add('Electric Bass', [N(B(b), 3, low_line(window(lh, B(b), B(b + 1)))[0].p, 84) for b in range(175, 179)], 80)
    add('Horn 3', merge_ties(in_bars(pad[1], 175, 178)), 64); add('Horn 4', merge_ties(in_bars(pad[0], 175, 178)), 62)
    drums_style(175, 177, 'poprock'); drums_style(178, 178, 'light')

# =============================================================== T5 179-186 Ebm -> Gm
def trans_T5():
    rows = [('Ebm', 'i Ebm (plagal: PDF 44 = Ab major, IV)', 'Eb2', ['Gb3', 'Bb3', 'Eb4', 'Bb4']),
            ('Ebm/Gb', 'i6 Ebm', 'Gb2', ['Eb3', 'Bb3', 'Eb4', 'Bb4']),
            ('Eb/G', 'I6 Eb = VI6... III6 Cm / VI Gm area', 'G2', ['Eb3', 'Bb3', 'Eb4', 'Bb4']),
            ('Cm/G', 'iv6/4 Gm', 'G2', ['Eb3', 'C4', 'Eb4', 'G4']),
            ('Cm/Eb', 'iv6 Gm', 'Eb2', ['G3', 'C4', 'Eb4', 'G4']),
            ('Aø7/C', 'iiø6/5 Gm', 'C3', ['G3', 'C4', 'Eb4', 'A4']),
            ('D7sus4', 'V7(sus4) Gm', 'D3', ['G3', 'C4', 'D4', 'A4']),
            ('D7(b9)', 'V7(b9) Gm', 'D3', ['F#3', 'A3', 'C4', 'Eb4'])]
    v = explicit_voices(179, rows, section='T5')
    lead = (seq(179, 'Bb4:3 Ab4:0.5 Gb4:0.5') + seq(180, 'Gb4:2 Bb4:2') + seq(181, 'Bb4:1 Eb5:1 G5:2') +
            seq(182, 'G5:2 Eb5:1 C5:1') + seq(183, 'Eb5:4') + seq(184, 'C5:2 A4:2') + seq(185, 'A4:2 C5:2') +
            seq(186, 'Eb5:1 D5:1 A4:2'))
    RED['lead'] += lead
    add('Horn 1', in_bars(lead, 179, 182), 80, octave=-1 if False else 0); add('Violin I', in_bars(lead, 181, 186), 92)
    add('Oboe 1', in_bars(lead, 183, 186), 82); add('Clarinet 1', in_bars(lead, 179, 182), 72)
    add('Cello', v['h1'], 70); add('Viola', v['h2'], 70); add('Violin II', v['h3'], 72)
    add('Contrabass', v['bass'], 74); add('Trombone 1', v['h2'][3:], 72); add('Trombone 2', v['h1'][3:], 70)
    add('Horn 2', v['h3'][2:], 70); add('Horn 3', v['h2'][2:], 68); add('Horn 4', v['h1'][2:], 66)
    add('Bassoon 1', v['h1'], 60); add('Bassoon 2', v['bass'], 62); add('Tuba', v['bass'][4:], 72)
    add('Trumpet 2', v['h4'][5:], 76); add('Trumpet 3', v['h3'][5:], 74)
    # Volna rhythmic cell anticipated 183-186 (rhythm/intonation only): violas + timpani on D/G
    cell = []
    for b in range(183, 187):
        for h in (0, 2):
            for o, d in ((0.25, .25), (0.5, .5), (1.0, .5), (1.5, .25), (1.75, .25)):
                cell.append(N(B(b) + h + o, d, P('D4'), 80 + (b - 183) * 6, 'Volna cell anticipation'))
    add('Viola', cell, 84); add('Electric Guitar', cell, 64, legato=0.5)
    PARTS[tk('Timpani')] += [N(n.s, n.d * .8, P('D3'), min(120, n.v)) for n in cell if bar_of(n.s) >= 185] + roll(B(179), 2, P('Eb3'), 40, 70)
    add('Electric Bass', [N(B(179 + i), 3.5, P(r[2]) - (12 if P(r[2]) >= P('C3') else 0), 76) for i, r in enumerate(rows[:6])] +
        [N(B(185) + k * .5, .45, P('D2'), 88) for k in range(16)], 82)
    pno = [N(B(179 + i), 4, P(r[2]) - 12 if P(r[2]) >= 40 else P(r[2]), 70) for i, r in enumerate(rows)]
    pno += [N(B(179 + i) + o, 1, P(x) + 12, 62) for i, r in enumerate(rows) for o in (0, 1, 2, 3) for x in r[3][1:]]
    add('Concert Piano', pno, 70)
    for s in voice_chords([(B(179 + i), 4, [P(r[2]) % 12] + [P(x) % 12 for x in r[3]]) for i, r in enumerate(rows)], 55, 74, 3):
        add('Synth Pad', merge_ties(s), 54)
    drums_style(179, 182, 'halftime')
    for b in range(183, 186):
        for n in [c for c in cell if bar_of(c.s) == b]:
            hit(n.s, K['snare'], 50 + (b - 183) * 12)
        hit(B(b), K['kick'], 96); hit(B(b, 3), K['kick'], 90)
        for i in range(8): hit(B(b) + i * .5, K['hh'], 70)
    fill(186, 'toms', '')
    PARTS[tk('Orchestral Percussion')] += roll(B(186), 4, 51, 40, 120, step=0.125)

# =============================================================== A' reprise 187-194 + coda 195-198
def section_reprise_coda():
    volna_B1(29, 36, 187, tutti=True)
    rows = [('Cm/Eb', 'iv6 Gm', 'Eb2', ['C4', 'G4', 'C5', 'G5']),
            ('Gm/D', 'cadential 6/4 (i6/4)', 'D2', ['D4', 'G4', 'Bb4', 'G5']),
            ('D7(b9)', 'V7(b9) Gm', 'D2', ['C4', 'F#4', 'A4', 'A5']),
            ('Gm', 'i Gm (final, no Picardy third)', 'G1', ['Bb3', 'G4', 'Bb4', 'G5'])]
    v = explicit_voices(195, rows, section='Coda')
    # extra fifth voice: C5 -> D5 -> Eb5 -> D5 (b9 resolution Eb -> D)
    v5 = [N(B(195), 4, P('C5'), 70), N(B(196), 4, P('D5'), 70), N(B(197), 4, P('Eb5'), 70), N(B(198), 2.5, P('D5'), 70)]
    for k in v:
        if v[k]:
            v[k][-1].d = 2.5   # final cutoff at 198 beat 3.5
    RED['lead'] += [n.copy() for n in v['h4']]
    HARM.append((196, 3, 'Gm/D -> D', '6/4 resolves inside V (Bb->A on beat 3 in strings)', 'Coda'))
    strings6_4 = [N(B(196), 2, P('Bb4'), 90), N(B(196, 3), 2, P('A4'), 90)]
    big = {'Trumpet 1': (v['h4'], 0), 'Trumpet 2': (v5, 0), 'Trumpet 3': (v['h3'], 0), 'Horn 1': (v5, -1), 'Horn 2': (v['h3'], -1),
           'Horn 3': (v['h2'], 0), 'Horn 4': (v['h1'], 0), 'Trombone 1': (v['h2'], -1), 'Trombone 2': (v['h1'], -1),
           'Bass Trombone': (v['bass'], 12 // 12), 'Tuba': (v['bass'], 0), 'Violin I': (v['h4'], 1), 'Violin II': (v5, 0),
           'Viola': (v['h3'], 0), 'Cello': (v['bass'], 1), 'Contrabass': (v['bass'], 0), 'Piccolo': (v['h4'], 1),
           'Flute 1': (v['h4'], 1), 'Flute 2': (v5, 1), 'Oboe 1': (v['h4'], 0), 'Oboe 2': (v5, 0), 'English Horn': (v['h3'], 0),
           'Clarinet 1': (v5, 0), 'Clarinet 2': (v['h2'], 0), 'Bass Clarinet': (v['bass'], 1), 'Bassoon 1': (v['h1'], -1),
           'Bassoon 2': (v['bass'], 0), 'Synth Pad': (v['h2'] + v['h3'] + v5, 0), 'Electric Bass': (v['bass'], 0),
           'Synth Lead': (v['h4'], 0)}
    for trk, (ns, o) in big.items():
        add(trk, ns, 108, octave=o if trk != 'Bass Trombone' else 0)
    add('Viola', strings6_4, 96)
    # Volna cell in violas/piano under 195 (rhythmic drive), bell texture, final ensemble onset
    cell = [N(B(195) + h + o, d, P('G4'), 96) for h in (0, 2) for o, d in ((0.25, .25), (0.5, .5), (1.0, .5), (1.5, .25), (1.75, .25))]
    add('Electric Guitar', cell, 80, legato=0.5)
    pno = []
    for i, r in enumerate(rows):
        dd = 4 if i < 3 else 2.5
        pno += [N(B(195 + i), dd, P(r[2]), 108), N(B(195 + i), dd, P(r[2]) + 12, 104)]
        pno += [N(B(195 + i), dd, P(x) + 12, 100) for x in r[3][1:]]
    add('Concert Piano', pno, 104)
    add('Harp', [N(B(198), 2.5, p, 100) for p in (P('G1'), P('D2'), P('G2'), P('Bb3'), P('D4'), P('G4'), P('Bb4'), P('D5'), P('G5'))], 96)
    PARTS[tk('Tubular Bells')] += [N(B(195), 2, P('Eb5'), 96), N(B(196), 2, P('D5'), 96), N(B(197), 2, P('D5'), 100), N(B(198), 2.5, P('G4'), 112), N(B(198), 2.5, P('D5'), 108)]
    PARTS[tk('Timpani')] += [N(B(195), 1, P('Eb3'), 110), N(B(196), 1, P('D3'), 110)] + roll(B(197), 4, P('D3'), 70, 124) + [N(B(198), 1, P('G2'), 127)]
    for b in (195, 196, 197):
        hit(B(b), K['crash'], 118, 1.0); hit(B(b), K['kick'], 118)
        for i in range(8): hit(B(b) + i * .5, K['ride'], 92)
        hit(B(b, 2), K['snare'], 112); hit(B(b, 4), K['snare'], 112)
    for i, nt in enumerate([K['snare']] * 4 + [K['t1']] * 2 + [K['t2']] * 2 + [K['t4']] * 4 + [K['t6']] * 4):
        hit(B(197) + i * .25, nt, 80 + i * 2.5)
    hit(B(198), K['crash'], 127, 2.4); hit(B(198), K['crash2'], 124, 2.4); hit(B(198), K['kick'], 127)
    PARTS[tk('Orchestral Percussion')] += [N(B(195), 2, 49, 112), N(B(198), 2.4, 49, 127), N(B(198), 2.4, 35, 127), N(B(198), 2.4, 52, 110)] + roll(B(197), 4, 51, 60, 124)
    PEDAL_RANGES.append((B(195), B(198, 3.5)))

PEDAL_RANGES = []

# =============================================================== conductor
FORM = load_json('plan/FORM_MAP.json'); TEMPO = load_json('plan/TEMPO_MAP.json')
MARKERS = [(1, 'A  Ya volna - Intro (Volna 1-8) misterioso, Gm'), (9, 'A  Volna 25-28 motivic pre-chorus'),
           (13, 'A  B1 appassionato (Volna 29-36)'), (21, 'A  B2 agitato (Volna 37-44)'), (28, 'Local peak'),
           (29, 'T1 Transition I  Gm -> Am'), (35, 'T1 V7(b9) of Am'), (37, 'B  Ty menya ne ishchi - chorus harmony (Virus 29-44), Am'),
           (52, 'Peak (dance)'), (53, 'B  Hook (Virus 45-60) over A pedal'), (65, 'Stop-hits (source bar 57)'),
           (69, 'T2 Transition II  Am -> Cm'), (76, 'T2 V7(b9) of Cm + Solnyshko pickup'), (77, 'C  Solnyshko - chorus (Solnyshko 38-53), Cm'),
           (93, 'C  Instrumental reprise (Solnyshko 54-69)'), (108, 'Peak (bright)'), (109, 'T3 Transition III  Cm -> Fm (dance->halftime->free)'),
           (116, 'T3 V7(b9) of Fm'), (117, 'D  Zima v serdtse - cantilena (Zima 13-20), Fm'), (125, 'D  Zima 21-28'),
           (133, 'D  Zima 29-38, Eb exit'), (142, 'Lyrical peak'), (143, 'T4 Transition IV  Fm -> Eb -> Abm -> Ebm'),
           (150, 'T4 V7(b9) of Ebm'), (151, 'E  Sedmoy lepestok - hook (PDF 1-8), Ebm'), (159, 'E  Chorus area (PDF 25-40)'),
           (174, 'Dramatic peak'), (175, 'E  Closing phrase (PDF 41-44)'), (179, 'T5 Return  Ebm -> Gm'), (186, 'T5 V7(b9) of Gm'),
           (187, "A' Reprise Ya volna (Volna 29-36), Gm - general climax"), (195, 'Coda  iv6 - i6/4 - V7(b9) - i, rit.'), (198, 'Final Gm')]
KEYS = [(1, 'Gm'), (37, 'Am'), (77, 'Cm'), (117, 'Fm'), (151, 'Ebm'), (187, 'Gm')]

def conductor_track():
    tr = mido.MidiTrack()
    ev = [(0, 0, mido.MetaMessage('track_name', name='00 Conductor', time=0)),
          (0, 1, mido.MetaMessage('time_signature', numerator=4, denominator=4, clocks_per_click=24, notated_32nd_notes_per_beat=8, time=0))]
    for e in TEMPO['events']:
        ev.append((e['tick_960'], 2, mido.MetaMessage('set_tempo', tempo=int(e['microseconds_per_quarter']), time=0)))
    for b, k in KEYS:
        ev.append((int(B(b) * PPQ), 3, mido.MetaMessage('key_signature', key=k, time=0)))
    for b, txt in MARKERS:
        ev.append((int(B(b) * PPQ), 4, mido.MetaMessage('marker', text=txt.encode('ascii','replace').decode(), time=0)))
    ev.sort(key=lambda x: (x[0], x[1]))
    last = 0
    for t, _, m in ev:
        m.time = t - last; last = t; tr.append(m)
    tr.append(mido.MetaMessage('end_of_track', time=int(B(199) * PPQ) - last))
    return tr

def tempo_seconds(tick_end):
    evs = sorted(TEMPO['events'], key=lambda e: e['tick_960'])
    sec = 0.0
    for i, e in enumerate(evs):
        t0 = e['tick_960']; t1 = evs[i + 1]['tick_960'] if i + 1 < len(evs) else tick_end
        if t0 >= tick_end: break
        sec += (min(t1, tick_end) - t0) / PPQ * e['microseconds_per_quarter'] / 1e6
    return sec

# =============================================================== export
def cleanup(notes, track):
    """Sort, clip to form end, resolve same-pitch overlaps inside one track (truncate earlier)."""
    end = B(198, 3.5) if track not in UNPITCHED else B(198, 3.6)
    out = []
    for n in sorted(notes, key=lambda n: (n.s, n.p)):
        if n.s >= end - 1e-6:
            continue
        if n.e > end:
            n = n.copy(d=end - n.s)
        out.append(n)
    byp = defaultdict(list)
    for n in out:
        byp[n.p].append(n)
    res = []
    for p, ns in byp.items():
        ns.sort(key=lambda n: n.s)
        merged = []
        for n in ns:
            if merged and n.s < merged[-1].e - 1e-6:
                prev = merged[-1]
                if abs(n.s - prev.s) < 1e-6:          # simultaneous doubling -> keep louder/longer
                    prev.v = max(prev.v, n.v); prev.d = max(prev.d, n.d); stat('overlap_merged'); continue
                prev.d = n.s - prev.s; stat('overlap_truncated')
            merged.append(n.copy())
        res += [m for m in merged if m.d > 0.02]
    return sorted(res, key=lambda n: (n.s, n.p))

def channel_map():
    chans = [c for c in range(16) if c != 9]
    m = {}; i = 0
    for name, *_ in TRACKS:
        if name == '33 RHY Drum Kit':
            m[name] = 9
        else:
            m[name] = chans[i % len(chans)]; i += 1
    return m

def cc_events(track, notes):
    """CC1 (dynamics) per bar and CC11 (expression) hairpins for sustaining instruments."""
    if track not in SUSTAIN or not notes:
        return []
    bars = sorted({bar_of(n.s) for n in notes} | {bar_of(n.e - 1e-3) for n in notes})
    ev = []
    for b in bars:
        ev.append((B(b) - 0.02 if b > 1 else 0, 1, int(max(10, min(127, 18 + 105 * dyn(B(b)))))))
    hair = {12, 28, 36, 52, 60, 64, 76, 142, 150, 158, 174, 186}
    first = True
    for b in bars:
        if first:
            ev.append((max(0, B(b) - 0.03), 11, 100)); first = False
        if b in hair:
            for k in range(4):
                ev.append((B(b) + k, 11, 84 + k * 12))
            ev.append((B(b + 1) - 0.01, 11, 100))
    return [(max(0, t), c, v) for t, c, v in ev]

def pedal_events(notes):
    if not notes:
        return []
    bars = sorted({bar_of(n.s) for n in notes})
    ev = []
    for b in bars:
        if b >= 195:
            continue
        ev.append((B(b), 64, 0)); ev.append((B(b) + 0.06, 64, 127))
        ev.append((B(b + 1) - 0.04, 64, 0))
    ev += [(B(195), 64, 0), (B(195) + 0.06, 64, 127), (B(198, 3.5), 64, 0)]
    return ev

def export(path):
    mf = mido.MidiFile(type=1, ticks_per_beat=PPQ)
    mf.tracks.append(conductor_track())
    cmap = channel_map()
    manifest = []
    endtick = int(B(199) * PPQ)
    for name, *_ in TRACKS:
        notes = cleanup(PARTS.get(name, []), name)
        ch = cmap[name]
        ev = []
        for n in notes:
            s = int(round(n.s * PPQ)); e = int(round(n.e * PPQ))
            if e <= s: e = s + 1
            ev.append((s, 2, mido.Message('note_on', channel=ch, note=n.p, velocity=max(1, min(127, n.v)))))
            ev.append((e, 0, mido.Message('note_off', channel=ch, note=n.p, velocity=0)))
        for t, c, v in cc_events(name, notes):
            ev.append((int(round(t * PPQ)), 1, mido.Message('control_change', channel=ch, control=c, value=v)))
        if name == '26 KEY Concert Piano':
            for t, c, v in pedal_events(notes):
                ev.append((int(round(t * PPQ)), 1 if v else 0, mido.Message('control_change', channel=ch, control=c, value=v)))
        ev.sort(key=lambda x: (x[0], x[1]))
        tr = mido.MidiTrack(); tr.append(mido.MetaMessage('track_name', name=name, time=0))
        last = 0
        for t, _, m in ev:
            m.time = t - last; last = t; tr.append(m)
        tr.append(mido.MetaMessage('end_of_track', time=max(0, endtick - last)))
        mf.tracks.append(tr)
        manifest.append(dict(track=name, channel_1based=ch + 1, notes=len(notes),
                             first_bar=bar_of(notes[0].s) if notes else None, last_bar=bar_of(notes[-1].s) if notes else None,
                             lo=nn(min(n.p for n in notes)) if notes and name not in UNPITCHED else None,
                             hi=nn(max(n.p for n in notes)) if notes and name not in UNPITCHED else None))
        PARTS[name] = notes
    mf.save(path)
    return manifest

def export_reduction(path):
    mf = mido.MidiFile(type=1, ticks_per_beat=PPQ)
    mf.tracks.append(conductor_track())
    for i, (k, nm) in enumerate([('lead', 'Lead'), ('h4', 'Harmony 4 (S)'), ('h3', 'Harmony 3 (A)'), ('h2', 'Harmony 2 (T)'),
                                 ('h1', 'Harmony 1 (Bar)'), ('bass', 'Bass')]):
        notes = cleanup(RED[k], 'red')
        ev = []
        for n in notes:
            ev.append((int(round(n.s * PPQ)), 1, mido.Message('note_on', channel=i, note=n.p, velocity=80)))
            ev.append((int(round(n.e * PPQ)), 0, mido.Message('note_off', channel=i, note=n.p, velocity=0)))
        ev.sort(key=lambda x: (x[0], x[1]))
        tr = mido.MidiTrack(); tr.append(mido.MetaMessage('track_name', name=nm, time=0)); last = 0
        for t, _, m in ev:
            m.time = t - last; last = t; tr.append(m)
        tr.append(mido.MetaMessage('end_of_track', time=0))
        mf.tracks.append(tr)
    mf.save(path)

def main():
    section_A(); trans_T1(); section_B(); trans_T2(); section_C(); trans_T3(); section_D(); trans_T4()
    section_E(); trans_T5(); section_reprise_coda()
    out = ROOT / 'output'; out.mkdir(exist_ok=True)
    inter = ROOT / 'intermediate'; inter.mkdir(exist_ok=True)
    LT.to_json(inter / 'lepestok_transcription.json'); LT.to_midi(inter / 'lepestok_transcription.mid')
    export_reduction(inter / 'reduction.mid')
    manifest = export(out / 'Medley_Orchestra_Logic.mid')
    state = dict(manifest=manifest, stats=STATS, log=LOG,
                 harm=[list(h) for h in sorted(HARM, key=lambda h: (h[0], h[1]))],
                 quote_lead={k: [(n.s, n.d, n.p, n.src) for n in v] for k, v in QUOTE_LEAD.items()},
                 quote_bass={k: [(n.s, n.d, n.p, n.src) for n in v] for k, v in QUOTE_BASS.items()},
                 pad_chords=[(s, d, list(p), sec) for s, d, p, sec in PAD_CHORDS],
                 reduction={k: [(n.s, n.d, n.p) for n in cleanup(v, 'red')] for k, v in RED.items()},
                 channel_map=channel_map(), seconds=tempo_seconds(int(B(199) * PPQ)))
    (inter / 'build_state.json').write_text(json.dumps(state, ensure_ascii=False, indent=0), encoding='utf-8')
    print(f"tracks {len(manifest)}; seconds by tempo map {state['seconds']:.3f}")
    for m in manifest:
        print(m)
    print(STATS)

if __name__ == '__main__':
    main()
