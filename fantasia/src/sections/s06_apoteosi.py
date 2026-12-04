"""V. Апофеоз и обрыв — A♭ → A, 4/4. Нагнетание 8 + припев A♭ 8 + сдвиг 1 + припев A 8 + обрыв 1 + G.P. 1."""
from model import DYN, PPQ, Note, P
from harmony import chord_timeline
from motifs import line, place, CHORUS, transpose
from texture import tempo_set, tempo_ramp, voice, harmony_notes, bass_notes, chord_pitches, pedal

KEY = 'V'
MOTIFS = [
    ('M4', '1–8', 'секвенция «порыва» (валторны) + канон у тромбонов на такт позже, октавой ниже'),
    ('M3', '9–16, 18–25', 'припев целиком в A♭ и в A (октавы струнных + трубы)'),
    ('M5', '9–16, 18–25', '«нить» у валторн контрапунктом'),
    ('M1', '17, 26', 'E♭ = D♯ → E (сдвиг A♭→A), обрыв на B7♭9/D♯'),
]
CHORDS = (['Abmaj9/Eb', 'Abmaj9/Eb', 'Bbm9/Eb', 'Bbm9/Eb', 'Fm9/Eb', 'Dbmaj7#11/Eb', 'Eb7sus4', 'Eb7b9'] +
          ['Abmaj9', 'Eb/G Eb7/G', 'C7b9/E', 'Fm9 Dbmaj7#11', 'Fm9', 'Gø7', 'Gb7#11', 'Fm9:2 Dbmaj7#11:1 Eb7sus4:1'] +
          ['Ebunison:2 E7sus4:1 E7b9:1'] +
          ['Amaj9', 'E/G# E7/G#', 'C#7b9/E#', 'F#m9 Dmaj7#11', 'F#m9', 'G#ø7', 'G7#11', 'F#m9'] +
          ['B7b9/D#:1'])
BREAK_BAR, GP_BAR = 26, 27


def build(sc):
    s = sc.sec(KEY)
    tl = chord_timeline(s, CHORDS)
    sc.chords += [(t, d, c.sym, KEY, b, bt) for t, d, c, b, bt in tl]

    mel = []
    m4 = line('F4/1.5 G4/.5 F4/1 Db4/1 | Ab4/4 | G4/1.5 Ab4/.5 G4/1 Eb4/1 | Bb4/4 | Ab4/1.5 Bb4/.5 Ab4/1 F4/1 | C5/4 |'
              ' Bb4/1.5 C5/.5 Bb4/1 Ab4/1 | Eb5/2')
    mel += place(s, 1, 0, m4, DYN['mf'], 'M4 hn')
    for n in mel:
        n.vel = min(115, n.vel + (s.bar_of(n.start)[0] - 1) * 3)
    oct_ = lambda m: [(o, d, (p, p + 12)) for o, d, p in m]
    mel += place(s, 9, 0, oct_(transpose(CHORUS, 1)), DYN['ff'], 'M3 chorus Ab')
    mel += place(s, 17, 0, line('Eb4+Eb5/2 E4+E5/2'), DYN['fff'], 'M1 shift', contour=False)
    mel += place(s, 18, 0, oct_(transpose(CHORUS, 2)), DYN['fff'] - 4, 'M3 chorus A')
    mel += place(s, BREAK_BAR, 0, line('A4+A5/1'), DYN['fff'] + 4, 'break', contour=False)
    sc.add('Melody', mel)

    cnt = []
    cnt += place(s, 2, 0, line('F3/1.5 G3/.5 F3/1 Db3/1 | Ab3/4 | G3/1.5 Ab3/.5 G3/1 Eb3/1 | Bb3/4 |'
                               ' Ab3/1.5 Bb3/.5 Ab3/1 F3/1 | C4/4 | Bb3/1.5 C4/.5 Bb3/1 G3/1'), DYN['mf'], 'M4 tbn canon')
    cnt += place(s, 9, 0, line('Ab3/4 | G3/4 | E3/4 | F3/2 Eb3/2 | Ab3/4 | G3/4 | Fb3/4 | F3/4'), DYN['f'], 'M5 hn')
    cnt += place(s, 18, 0, line('A3/4 | G#3/4 | E#3/4 | F#3/2 E3/2 | A3/4 | G#3/4 | G3/4 | F#3/4'), DYN['ff'], 'M5 hn')
    sc.add('Counter', cnt)

    # --- фортепиано ---
    pno = []
    for t, d, c, b, bt in tl:
        if b <= 8:                                   # октавы восьмыми вверх по аккорду, crescendo
            ps = chord_pitches(c, 44, 80)
            k = 0
            for i in range(8):
                tt = t + i * PPQ // 2
                if tt >= t + d:
                    break
                p = ps[(i + b) % len(ps)]
                v = DYN['mf'] + b * 3
                pno += [Note(tt, PPQ // 2, p, v, 'oct'), Note(tt, PPQ // 2, p + 12, v - 4, 'oct')]
        elif b == 17:
            pno += [Note(t, d, p, DYN['fff'], 'pno') for p in ((P('Eb1'), P('Eb2'), P('Eb3'), P('Eb4')) if c.qual == 'unison'
                                                            else chord_pitches(c, 40, 76)[-6:] + [P('E1'), P('E2')])]
        elif b == BREAK_BAR:
            pno += [Note(t, PPQ, p, DYN['fff'] + 4, 'sffz') for p in (P('D#1'), P('D#2')) + tuple(chord_pitches(c, 47, 84, tens=True))]
        elif 9 <= b <= 25:                           # аккорды «à la Рахманинов» на сильных долях
            for beat in (0, 2):
                tt = s.t(b, beat)
                if t <= tt < t + d:
                    rh = chord_pitches(c, 62, 86, tens=True)[-5:]
                    low = min(p for p in range(28, 40) if p % 12 == c.bass)
                    v = DYN['ff'] if b < 17 else DYN['fff'] - 6
                    pno += [Note(tt, 2 * PPQ - 20, p, v - 6, 'pno') for p in rh]
                    pno += [Note(tt, 2 * PPQ - 20, p, v, 'pno') for p in (low, low + 12)]
                    pno += [Note(tt, 2 * PPQ - 20, p, v - 10, 'pno') for p in chord_pitches(c, low + 13, low + 25)[:2]]
    sc.add('Piano Solo', pno)
    ped = pedal([x for x in tl if x[3] < BREAK_BAR]) + [(s.t(BREAK_BAR, 0), 64, 0), (s.t(BREAK_BAR, 0) + 30, 64, 127),
                                                       (s.t(BREAK_BAR, 1), 64, 0)]
    sc.add_cc('Piano Solo', ped)

    # --- гармония, бас ---
    voiced = voice(tl, nv=5, lo=46, hi=70, center=58, mel=mel, gap=1)
    harm = []
    for x in voiced:
        b = s.bar_of(x[0])[0]
        v = DYN['mf'] + b * 3 if b <= 8 else (DYN['ff'] - 8 if b < 17 else DYN['fff'] - 10)
        if b == BREAK_BAR:
            harm += [Note(x[0], PPQ, p, DYN['fff'], 'sffz') for p in x[3]]
        else:
            harm += harmony_notes([x], min(120, v))
    sc.add('Harmony', harm)
    bass = [Note(s.t(1, 0), 32 * PPQ, P('Eb1'), DYN['mf'], 'pedal Eb')]
    bass += bass_notes([x for x in tl if 9 <= x[3] <= 25], s, DYN['ff'], 'ballad', lo=28, hi=48, start_pref=32, mel=sc.parts.get('Melody', []))
    bass += [Note(s.t(BREAK_BAR, 0), PPQ, P('D#1'), DYN['fff'], 'sffz'), Note(s.t(BREAK_BAR, 0), PPQ, P('D#2'), DYN['fff'], 'sffz')]
    sc.add('Bass', bass)

    # --- темп ---
    tempo_ramp(sc, s, 1, 0, 9, 0, 76, 84, step=1.0)
    tempo_set(sc, s, 9, 0, 84)
    tempo_set(sc, s, 17, 0, 82)
    tempo_set(sc, s, 18, 0, 80)                        # Largamente
    tempo_ramp(sc, s, 24, 0, 25, 0, 80, 72, step=0.5)  # rit. в т. 7 припева
    tempo_ramp(sc, s, 25, 0, 26, 0, 72, 66, step=0.5)
    tempo_set(sc, s, BREAK_BAR, 0, 66)
    tempo_set(sc, s, GP_BAR, 0, 60)                    # генеральная пауза
    tempo_set(sc, s, GP_BAR, 3, 30)                    # фермата на G.P.
