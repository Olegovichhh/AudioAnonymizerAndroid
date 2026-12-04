"""III. «Полёт» — летящий вальс 3/4, B♭ → D → F♯ (увеличенное трезвучие), 56 т. (16+16+16+8)."""
from model import DYN, PPQ, Note, P
from harmony import chord_timeline, Chord
from motifs import line, place, waltz_theme, transpose, shift
from texture import tempo_set, tempo_ramp, voice, harmony_notes, bass_notes, chord_pitches, pedal, sweep

KEY = 'III'
MOTIFS = [
    ('M4', '1–48', 'голова темы вальса = «порыв» M4 в 3/4 (ступени 6–7–6–4 → 1\'), секвенции b'),
    ('M2', '1–48', 'группетто «колыбель» у челесты/флейты на долгих нотах темы'),
]

BB = ['Bbmaj9', 'Gm9', 'Ebmaj7#11', 'Cm9 F13sus4', 'Bbmaj9', 'Dm7 G7b9', 'Cm9', 'F7sus4 F7b9',
      'Bbmaj9', 'Bb7/Ab', 'Ebmaj7/G', 'Ebm6/Gb', 'Bb/F', 'G7b9', 'Cm9 F7b9', 'A7sus4 A7']
NOTE_NAMES = ['C', 'Db', 'D', 'Eb', 'E', 'F', 'F#', 'G', 'Ab', 'A', 'Bb', 'B']
SHARP_NAMES = ['C', 'C#', 'D', 'D#', 'E', 'E#', 'F#', 'G', 'G#', 'A', 'A#', 'B']


def tr_sym(sym, k, sharp=False):
    """Транспонировать обозначение аккорда на k полутонов."""
    import re
    names = SHARP_NAMES if sharp else NOTE_NAMES
    def rp(m):
        from model import pc_of
        return names[(pc_of(m.group(0)) + k) % 12]
    head, *slash = sym.split('/')
    m = re.match(r'^([A-G][#b]?)(.*)$', head)
    out = rp(re.match(r'[A-G][#b]?', m.group(1))) + m.group(2)
    if slash:
        out += '/' + rp(re.match(r'[A-G][#b]?', slash[0]))
    return out


def block(k, sharp):
    return [' '.join(tr_sym(c, k, sharp) for c in bar.split()) for bar in BB]


FS = block(8, True)
FS[15] = 'C#7sus4 C#7'                      # конец блока F♯ — на доминанту F♯, а не на F
LINK = ['F#maj9', 'F#maj9', 'D#m11', 'D#m11', 'Bmaj7#11', 'Bmaj7#11', 'Gbmaj7', 'Gbmaj7']
CHORDS = BB + block(4, True) + FS + LINK


def gruppetto(s, mel, tl, vel):
    """M2 в вальсе: оборот-группетто (верхний сосед – опора – нижний – опора) восьмыми на долях 2–3,
    когда мелодия держит долгую ноту; опора — звук аккорда не ниже мелодии + 7."""
    out = []
    for n in mel:
        if n.dur >= 2 * PPQ - 10:
            bar, beat = s.bar_of(n.start)
            if beat != 0:
                continue
            ch = [c for t, d, c, b, bt in tl if t <= n.start < t + d][0]
            ps = chord_pitches(ch, n.pitch + 7, 96)
            if not ps:
                continue
            piv = ps[0]
            al = sorted(chord_pitches(ch, piv - 5, piv + 5, tens=True))
            up = min([p for p in al if p > piv], default=piv + 2)
            dn = max([p for p in al if p < piv], default=piv - 2)
            for i, p in enumerate((up, piv, dn, piv)):
                out.append(Note(s.t(bar, 1 + i * 0.5), int(0.5 * PPQ), p, vel, 'M2 grp'))
    return out


def build(sc):
    s = sc.sec(KEY)
    tl = chord_timeline(s, CHORDS)
    sc.chords += [(t, d, c.sym, KEY, b, bt) for t, d, c, b, bt in tl]
    th = waltz_theme()

    # --- мелодия: B♭ — у фортепиано; D — I скрипки (в октаву); F♯ — tutti деревянные/струнные ---
    mel = []
    mel += place(s, 17, 0, transpose(th, 4), DYN['mp'], 'waltz D')
    thF = [x for x in transpose(th, 8) if x[0] < 45] + shift(line('G#5/2 E#5/1'), 45)
    mel += place(s, 33, 0, thF, DYN['f'], 'waltz F#')
    mel += place(s, 49, 0, line('D#5/1.5 E#5/.25 D#5/.25 B4/1 | F#5/3 | D#5/1.5 E#5/.25 D#5/.25 B4/1 | F#5/3'),
                 DYN['p'], 'M4 link')
    for n in mel:                                         # crescendo в блоке F♯
        if 'F#' in n.tag:
            n.vel = min(120, n.vel + int((s.bar_of(n.start)[0] - 33) * 0.8))
    sc.add('Melody', mel)

    # --- фортепиано ---
    pno = []
    th_p = place(s, 1, 0, transpose(th, 12), DYN['mp'], 'mel waltz Bb')
    for n in th_p:                                        # b и a'' — октавами
        if s.bar_of(n.start)[0] >= 9:
            pno.append(Note(n.start, n.dur, n.pitch - 12, n.vel - 6, 'pno oct'))
    pno += th_p
    for t, d, c, b, bt in tl:
        if b <= 16 and bt == 0:
            pno += [Note(t, int(2.5 * PPQ), p, DYN['p'], 'lh') for p in chord_pitches(c, 45, 60)[:3]]
        if 17 <= b <= 32:
            ps = chord_pitches(c, 64, 96, tens=True)
            if b % 4 == 0 and bt == 0:                    # конец фразы — пассаж шестнадцатыми
                pno += sweep(s, b, 0, 3, ps, 4, 'up', DYN['mp'] - 5, DYN['mf'])
            else:
                pno += sweep(s, b, bt, d / PPQ, ps, 2, 'updown' if b % 2 else 'down', DYN['mp'] - 6, DYN['mp'])
            if bt == 0:
                pno.append(Note(t, int(2.8 * PPQ), min(p for p in range(36, 48) if p % 12 == c.bass), DYN['mp'], 'lh'))
        if 33 <= b <= 48 and bt == 0:
            low = min(p for p in range(31, 43) if p % 12 == c.bass)
            pno += [Note(t, int(0.9 * PPQ), low, DYN['f'], 'lh'), Note(t, int(0.9 * PPQ), low + 12, DYN['f'] - 6, 'lh')]
        if 33 <= b <= 48:
            for beat in (1, 2):
                tt = s.t(b, beat)
                if t <= tt < t + d:
                    pno += [Note(tt, int(0.5 * PPQ), p, DYN['mf'] - 4, 'lh') for p in chord_pitches(c, 52, 66)[:3]]
        if 49 <= b <= 52 and bt == 0:
            pno += sweep(s, b, 0, 3, chord_pitches(c, 55, 88, tens=True), 2, 'down', DYN['p'], DYN['pp'])
        if 53 <= b <= 56 and bt == 0 and b % 2 == 1:
            pno += [Note(t, 6 * PPQ, p, DYN['pp'], 'pno') for p in chord_pitches(c, 76, 90)[:3]]
    for n in place(s, 33, 0, thF, DYN['f'], 'pno oct'):    # блок F♯ — фортепиано удваивает тему октавами
        pno += [Note(n.start, n.dur, n.pitch, n.vel - 4, 'pno oct'), Note(n.start, n.dur, n.pitch - 12, n.vel - 8, 'pno oct')]
    sc.add('Piano Solo', pno)
    sc.add_cc('Piano Solo', pedal(tl))

    # --- подголосок: группетто ---
    sc.add('Counter', gruppetto(s, th_p + mel, tl, DYN['p']))

    # --- гармония «па-па» и бас «ум» ---
    melodic = [n for n in mel if 'link' not in n.tag] + [n for n in th_p]
    waltz_tl = [x for x in tl if x[3] <= 48]
    voiced = voice(waltz_tl, nv=3, lo=50, hi=67, center=58,
                   mel=melodic, gap=1)
    harm = []
    for x in voiced:
        b = s.bar_of(x[0])[0]
        harm += harmony_notes([x], DYN['p'] if b <= 32 else DYN['mf'], 'waltz', s)
    link_v = voice([x for x in tl if x[3] > 48], nv=4, lo=55, hi=76, center=64)
    harm += harmony_notes(link_v, DYN['pp'], 'sustain')        # тремоло струнных pp
    sc.add('Harmony', harm)
    bass = bass_notes(waltz_tl, s, DYN['mp'], 'waltz', lo=31, hi=50, start_pref=34, mel=sc.parts.get('Melody', []))
    bass += bass_notes([x for x in tl if x[3] > 48], s, DYN['pp'], 'sustain', lo=30, hi=45, mel=sc.parts.get('Melody', []))
    sc.add('Bass', bass)

    # --- темп (♩. = такт; в MIDI четверть = 3 × ♩.) ---
    for bar in range(1, 33):
        bpm = 56 if bar % 4 else 54.5                        # лёгкое дыхание на концах фраз
        tempo_set(sc, s, bar, 0, bpm * 3)
    tempo_ramp(sc, s, 33, 0, 49, 0, 58 * 3, 66 * 3, step=1.0)  # accel. poco a poco
    tempo_ramp(sc, s, 49, 0, 57, 0, 60 * 3, 46 * 3, step=1.0)  # разрежение, замирание
