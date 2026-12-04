"""Каденция фортепиано — senza misura (10 т. по 4/4), F♯=G♭ → A♭7 → D♭."""
from model import DYN, PPQ, Note, P
from harmony import chord_timeline
from motifs import line, place
from texture import tempo_set, tempo_ramp, chord_pitches, sweep, pedal

KEY = 'CAD'
MOTIFS = [
    ('Луна (предвестие)', '3–4', 'голова темы «Луна» с лидийским G♮ над D♭'),
    ('M1', '5–6', 'бас D → E♭ (= D♯→E энгармонически), D-увеличенное трезвучие — память о «полёте»'),
]
CHORDS = ['Gbmaj7#11', 'Gbmaj7#11', 'Dbmaj9#11', 'Dbmaj9#11', 'Daug/D', 'Ebm9', 'Gbmaj7#11', 'Ebm11',
          'Ab7sus4', 'Ab7b9']


def build(sc):
    s = sc.sec(KEY)
    tl = chord_timeline(s, CHORDS)
    sc.chords += [(t, d, c.sym, KEY, b, bt) for t, d, c, b, bt in tl]
    C = [x[2] for x in tl]
    pno = []
    lh = lambda bar, spec, v=DYN['mp']: place(s, bar, 0, line(spec), v, 'lh', contour=False)
    # 1–2: G♭maj7♯11 — широкие волны
    pno += lh(1, 'Gb1+Db2/4') + lh(2, 'Gb1+Db2+Bb2/4', DYN['p'])
    pno += sweep(s, 1, 0, 4, chord_pitches(C[0], 58, 96, tens=True), 6, 'updown', DYN['p'], DYN['mf'])
    pno += sweep(s, 2, 0, 2, chord_pitches(C[1], 60, 98, tens=True), 8, 'down', DYN['mf'], DYN['p'])
    pno += place(s, 2, 2, line('Bb4+Db5+F5+C6/2'), DYN['p'], 'pno', contour=False)
    # 3–4: предвестие «Луны» (лидийский G♮)
    pno += place(s, 3, 0, line('Ab4/1 F5/1.5 Eb5/.5 Db5/1 | Db5/1.5 Ab4/.5 G4/.5 Ab4/.5 Bb4/.5 Db5/.5'), DYN['mp'], 'mel luna')
    for bar in (3, 4):
        pno += sweep(s, bar, 0, 4, [P('Db2'), P('Ab2'), P('Eb3'), P('F3'), P('G3'), P('C4')], 2, 'updown', DYN['p'], DYN['p'])
    # 5–6: M1 в басу D → E♭; правая рука — увеличенное трезвучие вверх
    pno += lh(5, 'D1+D2/1 D1+D2/1 D1+D2/2', DYN['mf'])
    pno += sweep(s, 5, 0, 4, chord_pitches(C[4], 62, 94), 4, 'up', DYN['mp'], DYN['f'])
    pno += lh(6, 'Eb1+Eb2/4', DYN['f'])
    pno += sweep(s, 6, 0, 3, chord_pitches(C[5], 63, 96, tens=True), 6, 'down', DYN['f'], DYN['mp'])
    pno += place(s, 6, 3, line('Gb4+Bb4+Db5+F5/1'), DYN['mp'], 'pno', contour=False)
    # 7–8: каскады G♭maj7♯11, E♭m11
    pno += lh(7, 'Gb1+Gb2/4', DYN['mf'])
    pno += sweep(s, 7, 0, 2, chord_pitches(C[6], 54, 100, tens=True), 8, 'up', DYN['mp'], DYN['f'])
    pno += sweep(s, 7, 2, 2, chord_pitches(C[6], 54, 100, tens=True), 8, 'down', DYN['f'], DYN['mp'])
    pno += lh(8, 'Eb1+Bb1+Gb2/4', DYN['mp'])
    pno += sweep(s, 8, 0, 4, chord_pitches(C[7], 58, 92, tens=True), 6, 'updown', DYN['mp'], DYN['p'])
    # 9–10: A♭7sus4 → A♭7♭9 (ферматы через темп)
    pno += lh(9, 'Ab1+Ab2/4', DYN['p'])
    pno += place(s, 9, 0, line('Gb5/.5 Eb5/.5 Db5/.5 Ab4/.5 Gb4/.5 Eb4/.5 Db4/.5 Ab3/.5'), DYN['p'], 'pno')
    pno += lh(10, 'Ab1+Eb2/4', DYN['p'])
    pno += place(s, 10, 0, line('Eb5/.5 C5/.5 A4/.5 Gb4/.5 | Eb4+A4+C5+Gb5/2'), DYN['p'], 'pno')
    sc.add('Piano Solo', pno)
    sc.add_cc('Piano Solo', pedal(tl))

    # оркестр: т. 1 — затухающее тремоло струнных на G♭maj7 (продолжение связки)
    sc.add('Harmony', [Note(s.t(1, 0), 2 * PPQ, p, DYN['pp'] - 6, 'trem') for p in (P('Bb3'), P('Db4'), P('F4'), P('Gb4'))])
    sc.add('Bass', [Note(s.t(1, 0), 2 * PPQ, P('Gb1'), DYN['pp'] - 6, 'trem')])

    # темп: свободное rubato
    plan = [(1, 66), (2, 64), (3, 58), (4, 60), (5, 70), (6, 74), (7, 72), (8, 66)]
    for bar, bpm in plan:
        tempo_set(sc, s, bar, 0, bpm)
        tempo_set(sc, s, bar, 2, bpm + (3 if bar in (5, 7) else -2))
        tempo_set(sc, s, bar, 3.5, bpm * 0.9)
    tempo_ramp(sc, s, 9, 0, 10, 0, 60, 50)
    tempo_ramp(sc, s, 10, 0, 10, 2, 48, 42)
    tempo_set(sc, s, 10, 2, 40)                              # фермата
