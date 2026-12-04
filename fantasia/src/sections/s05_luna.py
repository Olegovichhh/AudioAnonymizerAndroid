"""IV. «Сиреневая луна» — D♭-dur, 4/4, Andante ♩=63, 32 т.
Вступление 4 + тема 16 (a–a'–b–a'') + второе проведение 8 (a''+кода) + переход 4."""
from model import DYN, PPQ, Note, P
from harmony import chord_timeline
from motifs import line, place, luna_theme, transpose, shift, M3
from texture import tempo_set, tempo_ramp, voice, harmony_notes, bass_notes, chord_pitches, pedal, sweep

KEY = 'IV'
MOTIFS = [
    ('Луна', '5–28', 'новая тема: a (5–8), a\' (9–12, Amaj7♯11), b (13–16), a\'\' (17–20), 2-е проведение (21–28)'),
    ('M3', '13–16, 29–32', 'b темы — ритмо-интонационный контур хука в D♭; переход — стретта фрагментов хука'),
    ('M1', '11–12', 'D♯ и G♯ «спрятаны» в Amaj7♯11; D♯ мелодии = E♭ следующего такта'),
]
CHORDS = (['Dbmaj9', 'Gbmaj7#11/Db', 'Dbmaj9', 'Ab13sus4'] +
          ['Dbmaj9', 'Bbm9', 'Eb9', 'Ab13 Ab7b9'] +                       # a
          ['Dbmaj9', 'Bbm9', 'Amaj7#11', 'Ab13sus4'] +                    # a'
          ['Bbm9', 'Gbmaj7#11', 'Ebm11', 'Ab13sus4'] +                    # b
          ['Dbmaj9/F', 'Gbmaj7 Gbm6', 'Db/Ab Eb9/G', 'Dbmaj9'] +          # a''
          ['Dbmaj9/F', 'Gbmaj7 Gbm6', 'Db/Ab Eb9/G', 'Dbmaj9'] +          # 2-е проведение a''
          ['Gbmaj9', 'Fm7 Bbm9', 'Ebm11 Ab7b9', 'Dbmaj9'] +               # кода темы
          ['Dbmaj9', 'Bbm9', 'Gbmaj7#11', 'Eb7sus4 Eb7b9'])               # переход


def m3frag(pitches):
    """Фрагмент хука: ритм M3 (репетиция ×3, шестнадцатая, взлёт)."""
    rh = [(0, .5), (.5, .5), (1, .5), (1.5, .25), (1.75, .5), (2.25, .5), (2.75, 1.0)]
    return [(o, d, P(p)) for (o, d), p in zip(rh, pitches.split())]


def build(sc):
    s = sc.sec(KEY)
    tl = chord_timeline(s, CHORDS)
    sc.chords += [(t, d, c.sym, KEY, b, bt) for t, d, c, b, bt in tl]
    L = luna_theme()

    mel = []
    mel += place(s, 4, 3, line('Ab4/1'), DYN['p'], 'luna pickup')
    mel += place(s, 5, 0, L['a'], DYN['p'], 'luna a fl+cl')
    mel += place(s, 9, 0, transpose(L['a1'], -12), DYN['mp'], 'luna a1 vc')          # виолончели
    mel += place(s, 13, 0, L['b'], DYN['mp'], 'luna b hn M3')                          # валторна соло
    mel += place(s, 16, 3, line('Ab4/1'), DYN['mp'], 'luna pickup')
    a2_first = L['a2'][:-1] + [(13.0, 2.0, P('Db5'))]
    mel += place(s, 17, 0, a2_first, DYN['mp'], 'luna a2')
    mel += place(s, 20, 3, line('Ab4/1'), DYN['mp'], 'luna pickup')
    a2_oct = [(o, d, (p, p + 12)) for o, d, p in L['a2']]                           # I+II скрипки в октаву
    mel += place(s, 21, 0, a2_oct, DYN['mf'] + 4, 'luna a2 vln oct')
    coda = line('Bb5/2 Ab5/1 Bb5/1 | Ab5/2 Db6/2 | Gb5/1 F5/1 Eb5/1 C5/1 | Db5/4')
    mel += place(s, 25, 0, [(o, d, (p, p + 12)) for o, d, p in coda], DYN['mf'], 'luna coda vln oct')
    # переход: стретта хука (фагот → кларнет → труба con sord.)
    mel += place(s, 29, 0, m3frag('F3 F3 F3 Db3 F3 Ab3 Ab3'), DYN['mp'], 'M3 bsn')
    mel += place(s, 29, 2, m3frag('Ab4 Ab4 Ab4 F4 Ab4 Db5 Db5'), DYN['mp'] + 3, 'M3 cl')
    mel += place(s, 30, 0, m3frag('Db5 Db5 Db5 Bb4 Db5 F5 F5'), DYN['mf'], 'M3 tpt')
    mel += place(s, 30, 2, m3frag('Bb3 Bb3 Bb3 F3 Bb3 Db4 Db4'), DYN['mf'], 'M3 bsn')
    mel += place(s, 31, 0, m3frag('Bb4 Bb4 Bb4 Gb4 Bb4 Db5 Db5'), DYN['mf'] + 3, 'M3 cl')
    mel += place(s, 31, 2, m3frag('Db5 Db5 Db5 Bb4 Db5 F5 F5'), DYN['f'], 'M3 tpt')
    mel += place(s, 32, 0, m3frag('Bb4 Bb4 Bb4 Ab4 Bb4 Db5 Fb5'), DYN['f'] + 4, 'M3 tpt')
    mel += place(s, 32, 0, m3frag('Ab3 Ab3 Ab3 Eb3 Ab3 G3 Bb3'), DYN['f'], 'M3 bsn')
    sc.add('Melody', mel)

    cnt = []
    cnt += place(s, 1, 1, line('Ab6/1 Eb6/1 F6/1 | r/1 Db7/1 Ab6/2 | r/1 Ab6/1 Eb6/1 F6/1 | r/1 Gb6/1 Eb6/2'), DYN['pp'], 'cel')
    cnt += place(s, 6, 2, line('Db6/.5 Ab5/.5 F5/1'), DYN['pp'], 'cel echo')
    cnt += place(s, 8, 1, line('C6/.5 Ab5/.5 Eb5/1'), DYN['pp'], 'cel echo')
    cnt += place(s, 9, 0, line('Ab5/4 | F5/2 Eb5/2 | E5/2 C#5/2 | Db5/4'), DYN['p'], 'fl')
    cnt += place(s, 13, 0, line('Ab5/4 | Bb5/2 C6/2 | Bb5/2 Gb5/2 | F5/2 Eb5/2'), DYN['pp'] + 5, 'vln')
    cnt += place(s, 17, 0, line('Ab4/2 Ab4/2 | Gb4/2 Gb4/2 | F4/2 G4/2 | Ab4/4'), DYN['p'], 'cl')
    cnt += place(s, 21, 0, line('Ab4/2 Db5/2 | Db5/4 | Ab4/2 Bb4/2 | Ab4/4 | Db5/4 | C5/2 Db5/2 | Bb4/2 Ab4/1 C5/1 | Ab4/4'),
                 DYN['mp'], 'ob')
    sc.add('Counter', cnt)

    # --- фортепиано: тацет в 1-м проведении до a''; в a'' — мягкие триоли; 2-е проведение — филигрань ---
    pno = []
    for t, d, c, b, bt in tl:
        if 17 <= b <= 20:
            pno += sweep(s, b, bt, d / PPQ, chord_pitches(c, 56, 79, tens=True), 3, 'updown', DYN['pp'], DYN['p'])
        if 21 <= b <= 28:
            per = 8 if b % 2 else 6                      # 32-е и секстоли по всей клавиатуре
            pno += sweep(s, b, bt, d / PPQ, chord_pitches(c, 41, 100, tens=True), per, 'updown', DYN['p'], DYN['mp'])
        if 29 <= b <= 32:
            for beat in (0, 1, 2, 3):
                tt = s.t(b, beat)
                if t <= tt < t + d:
                    top = chord_pitches(c, 60, 84)[-4:]
                    low = min(p for p in range(31, 43) if p % 12 == c.bass)
                    v = DYN['mp'] + (b - 29) * 6 + beat * 2
                    pno += [Note(tt, int(0.85 * PPQ), p, v, 'pno') for p in top + [low, low + 12]]
    sc.add('Piano Solo', pno)
    sc.add_cc('Piano Solo', pedal([x for x in tl if x[3] >= 17]))

    # --- гармония и бас ---
    harm = []
    intro = voice(tl[:4], nv=4, lo=73, hi=90, center=80)                       # флажолеты I скрипок
    harm += harmony_notes(intro, DYN['pp'])
    body = voice(tl[4:], nv=4, lo=51, hi=72, center=61, mel=mel)
    for x in body:
        b = s.bar_of(x[0])[0]
        v = DYN['pp'] + 6 if b <= 20 else (DYN['mp'] if b <= 28 else DYN['mf'] + (b - 29) * 5)
        harm += harmony_notes([x], v)
    sc.add('Harmony', harm)
    bass = [Note(s.t(1, 0), 16 * PPQ, P('Db2'), DYN['pp'], 'pedal')]
    bass += bass_notes(tl[4:], s, DYN['p'], 'sustain', lo=32, hi=50, mel=sc.parts.get('Melody', []))
    for n in bass:
        if s.bar_of(n.start)[0] >= 21:
            n.vel = DYN['mp']
    sc.add('Bass', bass)

    # --- темп: Andante 63, лёгкое rubato на вершине a'' (+6–8 %) ---
    tempo_set(sc, s, 1, 0, 63)
    for bar in (8, 12, 16):
        tempo_set(sc, s, bar, 2, 60)
        tempo_set(sc, s, bar + 1, 0, 63)
    for bar in (18, 22):                               # вершина a'' (B♭5 / B♭6) — растяжение
        tempo_set(sc, s, bar, 0, 59)
        tempo_set(sc, s, bar, 2, 61)
        tempo_set(sc, s, bar + 1, 0, 63)
    tempo_ramp(sc, s, 28, 0, 29, 0, 63, 60)
    tempo_ramp(sc, s, 29, 0, 33, 0, 64, 74)            # переход: crescendo, poco stringendo
