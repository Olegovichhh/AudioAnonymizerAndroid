"""Фаза 4–5: раскладка партицеллы по инструментам ЭСО (PLAN §5, правила Фазы 4)."""
import copy
from collections import defaultdict
from model import Note, PPQ, DYN, P
from harmony import Chord
from instruments import INSTR, BY_NAME
from texture import chord_pitches, lh_arp


class Orchestra:
    def __init__(self, sc):
        self.sc = sc
        self.tracks = {i.name: [] for i in INSTR}
        self.ccs = {i.name: [] for i in INSTR}

    def add(self, name, notes, tag=None, shift=0, vel=None, dvel=0, fit=True):
        ins = BY_NAME[name]
        for n in notes:
            m = Note(n.start, n.dur, n.pitch + shift, n.vel if vel is None else vel, n.tag if tag is None else tag)
            m.vel = max(1, min(127, m.vel + dvel))
            if fit and ins.family != 'kit':
                while m.pitch < ins.lo:
                    m.pitch += 12
                while m.pitch > ins.hi:
                    m.pitch -= 12
            self.tracks[name].append(m)

    def cc(self, name, items):
        self.ccs[name].extend(items)

    # ---------- выборки из партицеллы ----------
    def sel(self, part, sec, b0, b1, tags=None, exclude=None):
        t0, t1 = sec.t(b0), sec.t(b1 + 1)
        res = []
        for n in self.sc.parts.get(part, []):
            if t0 <= n.start < t1:
                if tags and not any(t in n.tag for t in tags):
                    continue
                if exclude and any(t in n.tag for t in exclude):
                    continue
                res.append(n)
        return res

    def chords(self, sec, b0, b1):
        """Аккорды гармонии из партицеллы: [(start, dur, [pitches по возрастанию], Chord)]."""
        t0, t1 = sec.t(b0), sec.t(b1 + 1)
        by = defaultdict(list)
        for n in self.sc.parts.get('Harmony', []):
            if t0 <= n.start < t1:
                by[(n.start, n.dur)].append(n.pitch)
        res = []
        for (s, d), ps in sorted(by.items()):
            res.append((s, d, sorted(ps), self.chord_at(s)))
        return res

    def chord_at(self, tick):
        cur = None
        for t, d, sym, *_ in self.sc.chords:
            if t <= tick < t + d:
                cur = sym
        return Chord(cur) if cur else None

    def symbols(self, sec, b0, b1):
        t0, t1 = sec.t(b0), sec.t(b1 + 1)
        return [(t, d, Chord(sym)) for t, d, sym, *_ in self.sc.chords if t0 <= t < t1]


def voices(chords, idx, vel, tag='', legato=15, shift=0):
    """Взять голоса idx (0 = нижний) из аккордов гармонии."""
    out = []
    for s, d, ps, ch in chords:
        for i in idx:
            if -len(ps) <= i < len(ps):
                out.append(Note(s, d + legato, ps[i] + shift, vel, tag))
    return out


def pulse(chords, idx, vel, step=PPQ // 2, length=0.8, tag='pulse'):
    out = []
    for s, d, ps, ch in chords:
        t = s
        k = 0
        while t < s + d:
            for i in idx:
                if -len(ps) <= i < len(ps):
                    out.append(Note(t, int(step * length), ps[i], vel - (0 if k % 2 == 0 else 6), tag))
            t += step
            k += 1
    return out


def sax_pads(orc, sec, b0, b1, mel, vel):
    """Саксофоны: close voicing, 5 голосов (A1 A2 T1 T2 + Bari = верх октавой ниже), под мелодией."""
    alto, ten, bari = [], [], []
    for t, d, ch in orc.symbols(sec, b0, b1):
        ins = [n.pitch for n in mel if n.start < t + d and n.start + n.dur > t]
        top_lim = (min(ins) - 2) if ins else 66
        top_lim = min(top_lim, 68)
        pcs = ch.upper(4)
        best = None
        for top in range(top_lim, top_lim - 12, -1):
            if top % 12 not in pcs:
                continue
            v = [top]
            rest = [p for p in pcs]
            rest.remove(top % 12)
            for pc in sorted(rest, key=lambda pc: (top - pc) % 12):
                v.append(top - ((top - pc) % 12 or 12))
            v = sorted(set(v))
            if len(v) == 4 and v[0] >= 50:
                best = v
                break
        if not best:
            continue
        for p in best[2:]:
            alto.append(Note(t, d + 12, p, vel, 'pad'))
        for p in best[:2]:
            ten.append(Note(t, d + 12, p, vel - 3, 'pad'))
        bari.append(Note(t, d + 12, best[-1] - 12, vel - 4, 'pad'))
    orc.add('Alto Sax 1-2', alto)
    orc.add('Tenor Sax 1-2', ten)
    orc.add('Baritone Sax', bari)


def guitar_arp(orc, sec, b0, b1, vel):
    out = []
    for t, d, ch in orc.symbols(sec, b0, b1):
        out += lh_arp(sec, t, d, ch, vel, lo=40, hi=71, step=0.5, tag='gtr')
    for n in out:
        n.dur = min(n.dur, PPQ)
    orc.add('Guitar (nylon)', out)


def timp_roll(sec, bar, beat, beats, pitch, v0, v1, per_beat=6):
    n = int(beats * per_beat)
    return [Note(sec.t(bar, beat + i / per_beat), int(PPQ / per_beat) + 5, pitch,
                 int(v0 + (v1 - v0) * (i / max(1, n - 1)) + (2 if i % 2 else 0)), 'roll') for i in range(n)]


# GM drum map
KICK, STICK, SNARE, HHC, HHP, HHO, RIDE, CRASH, TOM_L, TOM_M, TOM_H, SUSCYM = 36, 37, 38, 42, 44, 46, 51, 49, 45, 47, 50, 49


def brush_groove(sec, b0, b1, level='verse'):
    """Pop-ballad half-time щётками: бочка 1 (+2½), «щётка» на 3, хай-хэт восьмыми, педаль на 2 и 4."""
    out = []
    v = {'intro': 0.7, 'verse': 0.85, 'pre': 1.0, 'chorus': 1.15}[level]
    for bar in range(b0, b1 + 1):
        T = lambda beat: sec.t(bar, beat)
        out.append(Note(T(0), 120, KICK, int(52 * v), 'kit'))
        if level != 'intro':
            out.append(Note(T(2.5), 120, KICK, int(36 * v), 'kit'))
            out.append(Note(T(2), 120, SNARE, int(44 * v), 'kit'))
        for i in range(8):
            inst = RIDE if level == 'chorus' else HHC
            out.append(Note(T(i * 0.5), 60, inst, int((30 if i % 2 == 0 else 22) * v), 'kit'))
        for beat in (1, 3):
            out.append(Note(T(beat), 60, HHP, int(26 * v), 'kit'))
    return out


def brush_fill(sec, bar, beat0=2.0, beats=2.0, v0=30, v1=55):
    out = []
    n = int(beats * 4)
    toms = [SNARE, SNARE, TOM_H, TOM_H, TOM_M, TOM_M, TOM_L, TOM_L]
    for i in range(n):
        out.append(Note(sec.t(bar, beat0 + i / 4), 100, toms[min(len(toms) - 1, i * len(toms) // n)],
                        int(v0 + (v1 - v0) * i / max(1, n - 1)), 'fill'))
    return out


# =====================================================================
#  I. Ноктюрн
# =====================================================================
def orch_I(orc):
    sc = orc.sc
    s = sc.sec('I')
    # фортепиано — партия солиста
    orc.add('Piano Solo', orc.sel('Piano Solo', s, 1, 16))
    orc.cc('Piano Solo', [c for c in sc.ccs.get('Piano Solo', []) if s.start_tick <= c[0] < s.end_tick])
    # M2-остинато: челеста (2-я октава, +12) и арфа (в исходной высоте)
    ost = orc.sel('Counter', s, 1, 16, tags=['M2'])
    orc.add('Celesta', ost, shift=12, dvel=2)
    orc.add('Harp', [n for n in ost if n.start < s.t(5) or n.start >= s.t(13)], dvel=-2)   # арфа молчит под речитативом
    # M1: валторна con sord. (соло)
    orc.add('Horns 1-4', orc.sel('Melody', s, 1, 16, tags=['M1 hn']), tag='lead hn')
    # реплики деревянных
    orc.add('Flutes 1-2', orc.sel('Melody', s, 1, 16, tags=['fl']), tag='lead fl')
    orc.add('Clarinets 1-2', orc.sel('Melody', s, 1, 16, tags=['cl']), tag='lead cl')
    # струнные con sord., divisi, pp: альты — верхние голоса, виолончели — нижние
    ch = orc.chords(s, 1, 16)
    orc.add('Violas', voices(ch, [2, 3], DYN['pp']))
    orc.add('Cellos', voices(ch, [0, 1], DYN['pp']))
    orc.add('Contrabasses', orc.sel('Bass', s, 1, 16))
    # II скрипки — «ореол» верхнего голоса октавой выше с т. 5; I скрипки divisi высоко в т. 13–16 (намёк на полёт)
    orc.add('Violins II', voices([c for c in ch if c[0] >= s.t(5)], [3], DYN['pp'] - 6, shift=12))
    hi = []
    for t, d, c in orc.symbols(s, 13, 16):
        hi += [Note(t, d + 15, p, DYN['pp'] - 4, 'div') for p in chord_pitches(c, 78, 91, tens=True)[-2:]]
    orc.add('Violins I', hi)
    # валторны 3–4 — «клей» в т. 13–16
    orc.add('Horns 1-4', voices([c for c in ch if c[0] >= s.t(13)], [1, 2], DYN['pp'] - 2, tag='glue'))
    # литавры: тремоло pp на E — т. 1 и т. 7–8
    orc.add('Timpani', timp_roll(s, 1, 0, 4, P('E2'), 34, 24) + timp_roll(s, 7, 0, 8, P('E2'), 24, 38))
    # подвесная тарелка (мягкие палочки) — тремоло на accel. т. 15–16 к разделу II
    orc.add('Percussion', [Note(s.t(15, 0) + i * PPQ // 4, 80, SUSCYM, 18 + i, 'roll') for i in range(32)])


# =====================================================================
#  II. Воспоминание
# =====================================================================
def orch_II(orc):
    sc = orc.sc
    s = sc.sec('II')
    orc.add('Piano Solo', orc.sel('Piano Solo', s, 1, 28))
    orc.cc('Piano Solo', [c for c in sc.ccs.get('Piano Solo', []) if s.start_tick <= c[0] < s.end_tick])
    ch = orc.chords(s, 1, 28)
    rng = lambda b0, b1: [c for c in ch if s.t(b0) <= c[0] < s.t(b1 + 1)]

    # --- ритм-группа ---
    orc.add('Bass Guitar', orc.sel('Bass', s, 1, 28), dvel=-4)
    guitar_arp(orc, s, 1, 26, DYN['p'])
    kit = brush_groove(s, 1, 2, 'intro') + brush_groove(s, 3, 10, 'verse') + brush_groove(s, 11, 18, 'pre') \
        + brush_groove(s, 19, 26, 'chorus')
    kit += brush_fill(s, 18, 2, 2, 28, 50) + brush_fill(s, 26, 3, 1, 30, 46)
    kit += brush_groove(s, 27, 27, 'intro') + brush_fill(s, 28, 0, 3, 34, 20)     # связка: fill + rit.
    orc.add('Drum Kit', kit)

    # --- связка т. 1–2: струнные p ---
    orc.add('Violas', voices(rng(1, 2), [2, 3], DYN['p'] - 5))
    orc.add('Cellos', voices(rng(1, 2), [0, 1], DYN['p'] - 5))

    # --- куплет т. 3–10: мелодия у фортепиано; струнные «отвечают» ---
    orc.add('Violas', orc.sel('Counter', s, 3, 10, tags=['str']), tag='answer')
    orc.add('Violins II', voices(rng(3, 10), [2, 3], DYN['pp']), fit=True)
    orc.add('Cellos', voices(rng(3, 10), [0, 1], DYN['pp']))

    # --- предприпев т. 11–18: I скрипки + альт-сакс 1 в унисон ---
    pre = orc.sel('Melody', s, 11, 18, tags=['pre'])
    orc.add('Violins I', pre, tag='lead')
    orc.add('Alto Sax 1-2', pre, tag='lead', dvel=-6)
    orc.add('Violins II', voices(rng(11, 14), [3], DYN['p']) + pulse(rng(15, 18), [3], DYN['mp'] - 4))
    orc.add('Violas', voices(rng(11, 14), [1, 2], DYN['p']) + pulse(rng(15, 18), [1, 2], DYN['mp'] - 6))
    orc.add('Cellos', voices(rng(11, 18), [0], DYN['p']))
    orc.add('Clarinets 1-2', voices(rng(15, 18), [2, 3], DYN['p'], tag='pad'))
    orc.add('Flutes 1-2', orc.sel('Counter', s, 14, 14, tags=['fill']), tag='fill')
    f18 = orc.sel('Counter', s, 18, 18, tags=['fill'])
    orc.add('Flutes 1-2', f18, tag='fill', shift=12, dvel=-8)
    orc.add('Oboes 1-2', f18, tag='fill')

    # --- припев т. 19–26: валторны (унисон 1–2) + виолончели; M5 у I скрипок; саксофоны — пэд ---
    cho = orc.sel('Melody', s, 19, 26, tags=['chorus'])
    orc.add('Horns 1-4', cho, tag='lead hn')
    orc.add('Cellos', cho, tag='lead vc', dvel=-4)
    m5 = orc.sel('Counter', s, 19, 26, tags=['M5'])
    orc.add('Violins I', m5, tag='M5')
    orc.add('Flutes 1-2', [n for n in m5 if n.start >= s.t(23)], shift=12, dvel=-10, tag='M5')
    sax_pads(orc, s, 19, 26, cho, DYN['p'] + 4)
    orc.add('Violins II', voices(rng(19, 26), [3], DYN['p']))
    orc.add('Violas', voices(rng(19, 26), [1, 2], DYN['p']))
    orc.add('Contrabasses', orc.sel('Bass', s, 19, 26), dvel=-8)
    orc.add('Harp', [Note(s.t(18, 3) + i * PPQ // 8, 200, p, 40 + i * 2, 'gliss')
                     for i, p in enumerate(chord_pitches(orc.chord_at(s.t(19)), 55, 86))][:16])

    # --- связка т. 27–28: эхо хука у фортепиано, струнные держат, B♭maj7 — арфа ---
    orc.add('Violins I', orc.sel('Counter', s, 27, 28, tags=['str']))
    orc.add('Violins II', voices(rng(27, 28), [3], DYN['pp']))
    orc.add('Violas', voices(rng(27, 28), [1, 2], DYN['pp']))
    orc.add('Cellos', voices(rng(27, 28), [0], DYN['pp']))
    orc.add('Contrabasses', orc.sel('Bass', s, 27, 28), dvel=-10)
    bb = chord_pitches(orc.chord_at(s.t(28, 3)), 46, 89)
    orc.add('Harp', [Note(s.t(28, 3) + i * PPQ // len(bb), 300, p, 38 + i, 'gliss') for i, p in enumerate(bb)])
    orc.add('Celesta', [Note(s.t(28, 3), PPQ, p, 30, 'bell') for p in chord_pitches(orc.chord_at(s.t(28, 3)), 74, 86)[:3]])


SECTIONS = {'I': orch_I, 'II': orch_II}
