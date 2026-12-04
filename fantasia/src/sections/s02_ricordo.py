"""II. «Воспоминание» — G-dur, 4/4, Moderato ♩=92, 28 т.
Связка 2 + куплет 8 + предприпев 8 + припев 8 + связка 2."""
from model import DYN, PPQ, Note, P
from harmony import chord_timeline
from motifs import line, place, song, VERSE, PRECHORUS, CHORUS, shift, transpose
from texture import tempo_set, tempo_ramp, voice, harmony_notes, bass_notes, chord_pitches, lh_arp, pedal, sweep, avoid_m2

KEY = 'II'
MOTIFS = [
    ('M2', '1–2, 3–10', 'связка: эхо M2 у фортепиано; куплет — мелодия куплета (вращение вокруг III ст.)'),
    ('M4', '11–18', 'предприпев: «порыв» у I скрипок + альт-сакс, crescendo'),
    ('M3', '19–26, 27', 'припев целиком (камерно: валторны + виолончели); эхо хука в связке'),
    ('M5', '19–26', 'контрголос «нить» G–F♯–D♯–E над припевом'),
]

CHORDS = (['Gmaj9', 'Em9 D9sus4'] +
          ['Gmaj9 F#ø7', 'Em9 D9sus4', 'Cmaj9 Am9', 'Bm7 D13sus4', 'Gmaj9 B7b9', 'Em9:2 Dm9:1 G13:1',
           'Cmaj9 Cm6', 'Am11 D7sus4b9'] +
          ['Em9 Cmaj7#11', 'Am9:2 B7sus4:1 B7b9:1', 'Em9:1 Em7/D:1 Cmaj7#11:2', 'D9 D7b9'] * 2 +
          ['Gmaj9', 'D/F# D7/F#', 'B7b9/D#', 'Em9 Cmaj7#11', 'Em9', 'F#ø7', 'F7#11', 'Em9:2 Cmaj7#11:1 B7sus4:1'] +
          ['Gmaj9', 'Gmaj9:3 Bbmaj7:1'])


def build(sc):
    s = sc.sec(KEY)
    tl = chord_timeline(s, CHORDS)
    sc.chords += [(t, d, c.sym, KEY, b, bt) for t, d, c, b, bt in tl]
    by_bar = lambda b0, b1: [x for x in tl if b0 <= x[3] <= b1]

    # --- мелодия ---
    mel = []
    pre = PRECHORUS
    mel += place(s, 11, 0, [x for x in pre if x[0] < 16], DYN['mp'], 'M4 pre1')
    mel += place(s, 15, 0, [(o - 16, d, p) for o, d, p in pre if o >= 16], DYN['mf'], 'M4 pre2')
    mel += place(s, 19, 0, CHORUS, DYN['mf'], 'M3 chorus')
    # crescendo «порыва»: усилить к вершинам
    for n in mel:
        if 'pre' in n.tag:
            bar, beat = s.bar_of(n.start)
            n.vel = min(127, n.vel + int((beat / 4) * 8) + (6 if bar in (13, 17) else 0))
    sc.add('Melody', mel)

    # --- подголосок ---
    cnt = []
    cnt += place(s, 3, 0, line('F#4/2 E4/2 | D4/2 C4/2 | B3/2 C4/2 | D4/2 C4/2 | F#4/4 | G4/2 F4/2 | E4/2 Eb4/2 | D4/2 C4/2'),
                 DYN['p'], 'str')
    cnt += place(s, 14, 0, line('F#4/1 A4/1 C5/1.5 Eb5/.5'), DYN['mp'], 'fill')
    cnt += place(s, 18, 0, line('A4/1 C5/1 Eb5/1.5 F#5/.5'), DYN['mf'], 'fill')
    cnt += place(s, 19, 0, line('G5/4 | F#5/4 | D#5/4 | E5/2 D5/2 | G5/4 | F#5/4 | Eb5/4 | E5/4'), DYN['mp'], 'M5')
    cnt += place(s, 27, 0, line('D5/4 | D5/4'), DYN['p'], 'str')
    sc.add('Counter', cnt)

    # --- фортепиано ---
    pno = []
    pno += place(s, 1, 0, line('r/.5 C6/.5 B5/.5 A5/.5 B5/2 | r/.5 C6/.5 B5/.5 A5/.5 A5/2'), DYN['p'], 'mel M2')
    pno += place(s, 3, 0, VERSE, DYN['mp'], 'mel verse')
    for t, d, c, b, bt in by_bar(1, 10):
        pno += lh_arp(s, t, d, c, DYN['p'], lo=38, hi=62)
    # предприпев: проход 1 — аккорды четвертями; проход 2 — арпеджио шестнадцатыми
    for t, d, c, b, bt in by_bar(11, 14):
        ins = [n.pitch for n in mel if n.start < t + d and n.start + n.dur > t]
        top = min(71, (min(ins) - 3) if ins else 71)
        pcs = [p for p in chord_pitches(c, 50, top, tens=False)][-4:]
        tt = t
        while tt < t + d:
            for p in pcs:
                pno.append(Note(tt, int(0.7 * PPQ), p, DYN['p'] + 3, 'pno'))
            tt += PPQ
        pno.append(Note(t, d, min(p for p in range(31, 43) if p % 12 == c.bass), DYN['mp'], 'lh'))
    for t, d, c, b, bt in by_bar(15, 18):
        ps = chord_pitches(c, 50, 72, tens=False)
        pno += sweep(s, b, bt, d / PPQ, ps, 4, 'updown', DYN['mp'] - 4, DYN['mp'] + 4)
        pno.append(Note(t, d, min(p for p in range(31, 43) if p % 12 == c.bass), DYN['mp'], 'lh'))
    # припев: фигурации над мелодией валторн
    for t, d, c, b, bt in by_bar(19, 26):
        ps = chord_pitches(c, 74, 91, tens=True)
        pno += sweep(s, b, bt, d / PPQ, ps, 4, 'updown', DYN['p'], DYN['mp'])
        pno += lh_arp(s, t, d, c, DYN['p'] - 5, lo=36, hi=55, step=1.0)
    # связка: эхо хука, затем G -> B♭maj7
    pno += place(s, 27, 0, line('r/1 B5/.5 B5/.5 B5/.5 G5/.25 B5/.75 D6/1 | D6/3'), DYN['p'], 'mel M3')
    pno += place(s, 27, 0, line('G2+D3+F#3+A3+B3/4 | G2+D3+F#3+A3/3'), DYN['pp'], 'lh', contour=False)
    pno += place(s, 28, 3, line('Bb2+F3+A3+D4/1'), DYN['p'], 'lh', contour=False)
    pno = avoid_m2(pno, mel)
    sc.add('Piano Solo', pno)
    sc.add_cc('Piano Solo', pedal(tl))

    # --- гармония и бас ---
    mel_all = mel + [n for n in pno if 'mel' in n.tag]
    voiced = voice(tl, nv=4, lo=48, hi=69, center=59, mel=mel_all)
    harm = []
    for x in voiced:
        b = s.bar_of(x[0])[0]
        vel = DYN['p'] if b <= 10 else (DYN['mp'] if b <= 18 else DYN['mp'] + 3)
        harm += harmony_notes([x], vel)
    sc.add('Harmony', harm)
    sc.add('Bass', bass_notes(tl, s, DYN['mp'], 'ballad', lo=31, hi=50, start_pref=43, mel=sc.parts.get('Melody', [])))

    # --- темп ---
    tempo_set(sc, s, 1, 0, 92)
    tempo_set(sc, s, 26, 0, 90)
    tempo_ramp(sc, s, 27, 0, 29, 0, 88, 74, step=0.5)       # rit. в связке
