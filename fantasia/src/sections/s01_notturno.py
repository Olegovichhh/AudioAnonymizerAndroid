"""I. Ноктюрн «Ночь у окна» — e-moll, 4/4, Lento rubato ♩=56–60, 16 т."""
from model import DYN, PPQ, Note, P
from harmony import chord_timeline
from motifs import line, place, song, augment, transpose, M3, clip_bars
from texture import (tempo_set, tempo_ramp, voice, harmony_notes, bass_notes, sweep,
                     chord_pitches, lh_arp, pedal)

KEY = 'I'
MOTIFS = [
    ('M2', '1–8, 13–16', 'остинато «колыбель» вдвое медленнее (челеста + арфа)'),
    ('M1', '2–3, 11–12', 'валторна con sord.: D♯→E; т. 11–12 E♭(=D♯)→E над Cm6→Gmaj7/B'),
    ('M3', '9–12', 'фортепиано: хук припева в e-moll (те же звуки, «тёмный свет»)'),
]

CHORDS = ['Em(add9)', 'Em(add9)', 'Cmaj7#11/E', 'Cmaj7#11/E', 'Am9', 'F#ø7', 'B7sus4', 'B7b9',
          'Em9 Em/D', 'A7/C#', 'Cm6', 'Gmaj7/B', 'Bb13#11', 'Bb13#11', 'A7sus4', 'D7sus4 D7b9']


def build(sc):
    s = sc.sec(KEY)
    tl = chord_timeline(s, CHORDS)
    sc.chords += [(t, d, c.sym, KEY, b, bt) for t, d, c, b, bt in tl]

    # --- мелодия (оркестровые реплики) ---
    mel = []
    mel += place(s, 2, 3, line('D#4/1 | E4/4 | G4/1.5 F#4/.5 E4/2'), DYN['p'], 'M1 hn')
    mel += place(s, 6, 3, line('E6/.5 C6/.5 | B5/2'), DYN['pp'] + 5, 'fl')
    mel += place(s, 8, 2, line('C5/1 B4/1'), DYN['pp'] + 5, 'cl')
    mel += place(s, 11, 0, line('Eb4/4 | E4/2 D4/2'), DYN['p'], 'M1 hn')
    mel += place(s, 13, 0, line('F4/2 G4/2 | Ab4/3 G4/1'), DYN['pp'] + 5, 'cl')
    mel += place(s, 15, 0, line('E5/2 D5/2 | C5/2 Eb5/1 D5/1'), DYN['p'], 'fl')
    sc.add('Melody', mel)

    # --- подголосок: M2 остинато (т. 1–8 буквально, 13–16 адаптировано) ---
    ost = augment(song(9, 10), 2)            # C B A B C B A B | C B A B C B A A — 4 такта
    cnt = place(s, 1, 0, ost, DYN['pp'], 'M2') + place(s, 5, 0, ost, DYN['pp'], 'M2')
    cnt += place(s, 13, 0, line('r/1 E5/1 D5/1 C5/1 | D5/1 E5/.5 D5/1 C5/.5 D5/1'), DYN['pp'], 'M2 lyd')
    cnt += place(s, 15, 0, line('r/1 E5/1 D5/1 B4/1 | D5/1 E5/.5 D5/1 C5/.5 C5/1'), DYN['pp'] + 5, 'M2')
    sc.add('Counter', cnt)

    # --- фортепиано ---
    pno = []
    rec = line('r/1 E5/.5 G5/.5 B5/1.5 A5/.25 G5/.25 | E5/1.5 C5/.5 A4/1 r/1 | F#4/1 B4/1 E5/2 |'
               ' D#5/.5 C5/.5 A4/.5 F#4/.5 D#4/1')
    pno += place(s, 5, 0, rec, DYN['p'], 'mel')
    for bar, chord in ((5, 'A2+E3+G3+B3'), (6, 'F#2+C3+E3+A3'), (7, 'B1+F#2+A2+E3'), (8, 'B1+A2+D#3+F#3')):
        pno += place(s, bar, 0, line(chord + '/4'), DYN['pp'], 'lh', contour=False)
    m3 = clip_bars(song(25, 28))                        # хук в тех же звуках над e-moll
    pno += place(s, 9, 0, m3, DYN['mp'], 'mel M3')
    for t, d, c, b, bt in tl:
        if 9 <= b <= 12:
            pno += lh_arp(s, t, d, c, DYN['pp'], lo=40, hi=64)
    # т. 13–16: арпеджио B♭13♯11 (намёк на «полёт»), A7sus4, D7 — accel.
    bb = chord_pitches(tl[10][2], 58, 90, tens=True)
    pno += [Note(s.t(13, 0), 8 * PPQ, P('Bb1'), DYN['p'], 'lh'), Note(s.t(13, 0), 8 * PPQ, P('F2'), DYN['p'] - 5, 'lh')]
    pno += sweep(s, 13, 0, 4, bb, 4, 'up', DYN['pp'], DYN['p'])
    pno += sweep(s, 14, 0, 4, bb, 4, 'down', DYN['p'], DYN['pp'])
    a7 = chord_pitches(tl[12][2], 57, 84, tens=True)
    pno += [Note(s.t(15, 0), 4 * PPQ, P('A1'), DYN['p'], 'lh')]
    pno += sweep(s, 15, 0, 4, a7, 4, 'updown', DYN['p'], DYN['mp'])
    d7 = chord_pitches(tl[13][2], 54, 81, tens=False)
    d7b9 = chord_pitches(tl[14][2], 54, 81, tens=False)
    pno += [Note(s.t(16, 0), 4 * PPQ, P('D2'), DYN['mp'], 'lh')]
    pno += sweep(s, 16, 0, 2, d7, 4, 'up', DYN['p'], DYN['mp'])
    pno += sweep(s, 16, 2, 2, d7b9, 4, 'down', DYN['mp'], DYN['p'])
    sc.add('Piano Solo', pno)
    sc.add_cc('Piano Solo', pedal([x for x in tl if x[3] >= 5]))

    # --- гармония и бас ---
    voiced = voice(tl, nv=4, lo=48, hi=67, center=58, mel=[n for n in mel + pno if 'mel' in n.tag or n.tag in ('fl', 'cl', 'M1 hn')])
    sc.add('Harmony', harmony_notes(voiced, DYN['pp']))
    bass = [Note(s.t(1, 0), 16 * PPQ, P('E1'), DYN['pp'], 'pedal')]
    bass += bass_notes([x for x in tl if x[3] >= 5], s, DYN['pp'] + 5, 'sustain', lo=30, hi=45, mel=sc.parts.get('Melody', []))
    sc.add('Bass', bass)

    # --- темп: rubato, rit. на 4-й доле каждого 2-го такта (−8 %), т. 15–16 accel. к 92 ---
    for bar in range(1, 15):
        base = 56 if bar <= 4 else (58 if bar <= 8 else (60 if bar <= 12 else 58))
        tempo_set(sc, s, bar, 0, base)
        tempo_set(sc, s, bar, 2, base + 1.5)          # лёгкое дыхание внутри такта
        if bar % 2 == 0:
            tempo_set(sc, s, bar, 3, round(base * 0.92, 2))
    tempo_ramp(sc, s, 15, 0, 17, 0, 60, 92, step=0.5)
