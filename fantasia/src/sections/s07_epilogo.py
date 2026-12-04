"""VI. Эпилог «Тоненькая нить» — G → e, 4/4, Adagio ♩=54, 14 т."""
from model import DYN, PPQ, Note, P
from harmony import chord_timeline
from motifs import line, place, song, augment
from texture import tempo_set, tempo_ramp, voice, harmony_notes, bass_notes, chord_pitches, pedal, lh_arp, sweep

KEY = 'VI'
MOTIFS = [
    ('M2', '1–4', 'колыбель у фортепиано, вдвое медленнее'),
    ('M5', '5–10', 'соло скрипки: G–F♯–D♯(E♭)–E долгими нотами в высоком регистре'),
    ('M3', '11–12', 'хук начат и оборван на F♯'),
    ('M1', '13–14', 'фортепиано: D♯→E в среднем регистре'),
]
CHORDS = ['Em9', 'Cmaj7#11', 'Am9', 'B7sus4 B7b9', 'Gmaj7/D', 'C#ø7', 'Cm6', 'Gmaj9/B', 'Bb13#11', 'Am9 D7sus4',
          'Em9', 'Cmaj7#11', 'Am9/E', 'Em(add9)']


def build(sc):
    s = sc.sec(KEY)
    tl = chord_timeline(s, CHORDS)
    sc.chords += [(t, d, c.sym, KEY, b, bt) for t, d, c, b, bt in tl]

    mel = []
    mel += place(s, 5, 0, line('G6/4 | F#6/4 | Eb6/4 | E6/4 | E6/2 D6/2 | C6/2 B5/2'), DYN['pp'] + 8, 'M5 vln solo')
    hook = [x for x in song(25, 26, 12) if x[0] < 6.5] + [(6.5, 1.5, P('F#5'))]       # обрыв на F♯
    mel += place(s, 11, 0, hook, DYN['pp'] + 6, 'M3 vln solo cut')
    mel += place(s, 14, 0, line('F#6/4'), DYN['ppp'], 'vln harm F#')
    sc.add('Melody', mel)

    cnt = place(s, 6, 2, line('E6/2'), DYN['ppp'], 'hp harm') + place(s, 8, 2, line('B5/2'), DYN['ppp'], 'hp harm')
    cnt += place(s, 14, 1, line('B6/3'), DYN['ppp'], 'cel B')
    sc.add('Counter', cnt)

    pno = []
    pno += place(s, 1, 0, augment(song(9, 10), 2), DYN['pp'] + 6, 'mel M2')
    for t, d, c, b, bt in tl:
        if b <= 4:
            pno += lh_arp(s, t, d, c, DYN['pp'], lo=40, hi=62, step=1.0)
        if b == 9:
            pno += sweep(s, 9, 0, 4, chord_pitches(c, 46, 79, tens=True), 2, 'up', DYN['ppp'], DYN['pp'])
        if b in (11, 12):
            pno += [Note(t, d, p, DYN['ppp'], 'pno') for p in chord_pitches(c, 43, 64)[:4]]
    pno += place(s, 13, 3, line('D#4/1 | E4/4'), DYN['pp'], 'mel M1')
    pno += place(s, 14, 0, line('E2+B2+G3/4'), DYN['ppp'], 'pno', contour=False)
    sc.add('Piano Solo', pno)
    sc.add_cc('Piano Solo', pedal([x for x in tl if x[3] <= 4 or x[3] >= 9], release_at=s.end_tick - 10))

    voiced = voice(tl, nv=4, lo=50, hi=69, center=59, mel=mel)
    harm = harmony_notes(voiced[:-1], DYN['ppp'] + 4)
    harm += [Note(s.t(14, 0), 4 * PPQ, p, DYN['ppp'], 'final') for p in (P('E3'), P('B3'), P('G4'), P('F#5'))]
    sc.add('Harmony', harm)
    bass = bass_notes(tl, s, DYN['pp'], 'sustain', lo=28, hi=45, start_pref=40, mel=sc.parts.get('Melody', []))
    bass[-1].pitch = P('E1')
    sc.add('Bass', bass)

    tempo_set(sc, s, 1, 0, 54)
    for bar in (2, 4, 6, 8):
        tempo_set(sc, s, bar, 3, 50)
        tempo_set(sc, s, bar + 1, 0, 54)
    tempo_ramp(sc, s, 11, 0, 14, 0, 52, 40, step=0.5)
    tempo_set(sc, s, 14, 0, 36)                        # последняя фермата ≈ 6,7 с
