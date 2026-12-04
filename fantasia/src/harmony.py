"""Аккорды: разбор джазовых обозначений, допустимые звуки, голосоведение."""
import itertools, re
from model import pc_of, Note, PPQ

# качество -> (звуки аккорда в полутонах от основного тона, допустимые натяжения (pc от основного))
QUAL = {
    '':        ([0, 4, 7],              [2, 9]),
    '5':       ([0, 7],                 [2]),
    'unison':  ([0],                    []),
    'add9':    ([0, 4, 7, 14],          [9]),
    '6':       ([0, 4, 7, 9],           [2]),
    'maj7':    ([0, 4, 7, 11],          [2, 9, 6]),
    'maj9':    ([0, 4, 7, 11, 14],      [9, 6]),
    'maj7#11': ([0, 4, 11, 14, 18],     [7, 9]),
    'maj9#11': ([0, 4, 11, 14, 18],     [7, 9]),
    'm':       ([0, 3, 7],              [2, 5, 10]),
    'madd9':   ([0, 3, 7, 14],          [5, 10]),
    'm6':      ([0, 3, 7, 9],           [2, 5]),
    'm7':      ([0, 3, 7, 10],          [2, 5]),
    'm9':      ([0, 3, 7, 10, 14],      [5, 9]),
    'm11':     ([0, 3, 10, 14, 17],     [7, 9]),
    'm7b5':    ([0, 3, 6, 10],          [2, 5, 8]),
    '7':       ([0, 4, 7, 10],          [2, 9, 6]),
    '9':       ([0, 4, 7, 10, 14],      [9, 6]),
    '13':      ([0, 4, 10, 14, 21],     [7, 6]),
    '13#11':   ([0, 4, 10, 14, 18, 21], [7]),
    '7b9':     ([0, 4, 7, 10, 13],      [3, 8, 6, 9]),
    '7#11':    ([0, 4, 7, 10, 18],      [2, 9]),
    '7sus4':   ([0, 5, 7, 10],          [2, 9]),
    '9sus4':   ([0, 5, 10, 14],         [7, 9]),
    '13sus4':  ([0, 5, 10, 14, 21],     [7]),
    '7sus4b9': ([0, 5, 10, 13],         [7, 8]),
    'dim7':    ([0, 3, 6, 9],           [2, 5, 8, 11]),
    'aug':     ([0, 4, 8],              [2, 10]),
}
ALIAS = {'ø7': 'm7b5', 'ø': 'm7b5', 'M7': 'maj7', 'm(add9)': 'madd9', '(add9)': 'add9',
         '7sus4(b9)': '7sus4b9', '+': 'aug', 'm7(b5)': 'm7b5'}


class Chord:
    __slots__ = ('sym', 'root', 'qual', 'bass', 'tones', 'tens')

    def __init__(self, sym):
        self.sym = sym
        s = sym.replace('♭', 'b').replace('♯', '#')
        m = re.match(r'^([A-G][#b]?)(.*?)(?:/([A-G][#b]?))?$', s)
        if not m:
            raise ValueError(sym)
        root, q, bass = m.groups()
        q = ALIAS.get(q, q)
        if q not in QUAL:
            raise ValueError(f'quality {q!r} in {sym}')
        self.root = pc_of(root)
        self.qual = q
        self.bass = pc_of(bass) if bass else self.root
        self.tones, tens = QUAL[q]
        self.tens = tens

    def pcs(self):
        return {(self.root + i) % 12 for i in self.tones}

    def allowed(self):
        return self.pcs() | {(self.root + i) % 12 for i in self.tens} | {self.bass}

    def upper(self, nv):
        """Классы высот для верхних голосов (без баса)."""
        iv = [i for i in self.tones if i % 12 != 0]
        if self.qual in ('', '5', 'm', 'aug', 'unison'):
            iv = [i for i in self.tones]
        # убрать квинту при избытке
        while len(iv) > nv and 7 in iv:
            iv.remove(7)
        while len(iv) > nv:
            iv.pop(len(iv) - 2 if len(iv) > 2 else 0)
        pcs = [(self.root + i) % 12 for i in iv]
        if self.bass != self.root and self.bass in pcs and len(set(pcs)) > 2:   # не удваивать бас обращения
            pcs.remove(self.bass)
        k = 0
        base = [self.root] + [p for p in pcs if p != self.root]
        while len(pcs) < nv:
            pcs.append(base[k % len(base)])
            k += 1
        return pcs

    def __repr__(self):
        return self.sym


def chord_timeline(sec, bars_spec, start_bar=1):
    """bars_spec: список строк по тактам. В строке аккорды через пробел; можно 'Em9:1' (длит. в четвертях).
    Без длительностей такт делится поровну (в 3/4 два аккорда = 2+1). Возвращает [(tick, dur, Chord, bar, beat)]."""
    out = []
    for i, spec in enumerate(bars_spec):
        bar = start_bar + i
        toks = spec.split()
        if not toks:
            continue
        durs, syms = [], []
        for tk in toks:
            if ':' in tk:
                s, d = tk.split(':')
                syms.append(s); durs.append(float(d))
            else:
                syms.append(tk); durs.append(None)
        free = [j for j, d in enumerate(durs) if d is None]
        rest = sec.beats - sum(d for d in durs if d is not None)
        if free:
            if sec.beats == 3 and len(free) == 2 and rest == 3:
                vals = [2.0, 1.0]
            else:
                vals = [rest / len(free)] * len(free)
            for j, v in zip(free, vals):
                durs[j] = v
        beat = 0.0
        for s, d in zip(syms, durs):
            out.append((sec.t(bar, beat), int(round(d * PPQ)), Chord(s), bar, beat))
            beat += d
    return out


def _parallel_perfect(a1, a2, b1, b2):
    """Параллельные квинты/октавы между голосами a и b при переходе 1->2."""
    i1, i2 = abs(a1 - b1) % 12, abs(a2 - b2) % 12
    if i1 == i2 and i1 in (0, 7) and a1 != a2 and (a2 - a1) * (b2 - b1) > 0:
        return True
    return False


def voice(chord, nv, lo, hi, prev=None, ceiling=None, center=None, mel=None):
    pcs = chord.upper(nv)
    cands = []
    for pc in pcs:
        cands.append([p for p in range(lo, hi + 1) if p % 12 == pc])
    best, bcost = None, 1e9
    for combo in itertools.product(*cands):
        v = sorted(combo)
        if len(set(v)) < len(v):
            continue
        gaps = [v[i + 1] - v[i] for i in range(len(v) - 1)]
        if any(g > 9 for g in gaps[1:]) or (gaps and gaps[0] > 12):
            continue
        cost = 0.0
        top = v[-1]
        if ceiling is not None and top > ceiling:
            cost += 40 + 4 * (top - ceiling)
        if prev and len(prev) == len(v):
            cost += sum(abs(a - b) for a, b in zip(prev, v))
            for i in range(len(v)):
                for j in range(i + 1, len(v)):
                    if _parallel_perfect(prev[i], v[i], prev[j], v[j]):
                        cost += 12
        if center is not None:
            cost += 0.3 * abs(sum(v) / len(v) - center)
        if mel is not None:
            for p in v:
                if 0 < (mel - p) % 12 in (1,) and abs(mel - p) < 13:
                    cost += 6
                if (p - mel) % 12 == 1 and abs(mel - p) < 13:
                    cost += 6
        # тесное расположение мелких интервалов в низу — плохо
        if v[0] < 52 and gaps and gaps[0] < 3:
            cost += 8
        for i, g in enumerate(gaps):                 # малые секунды между соседними голосами
            if g == 1:
                cost += 10 if v[i] < 60 else 3
        b9 = (chord.root + 1) % 12
        if 13 in chord.tones:                        # ♭9 не ниже ~G3
            cost += sum(10 for p in v if p % 12 == b9 and p < 55)
        if cost < bcost:
            best, bcost = v, cost
    return best


def voice_timeline(timeline, nv=4, lo=50, hi=72, center=None, mel_notes=None, gap=2):
    """Голосоведение по всей цепочке. mel_notes — ноты мелодии (для потолка и малых секунд)."""
    res = []
    prev = None
    for (tick, dur, ch, bar, beat) in timeline:
        ceiling, mel = None, None
        if mel_notes:
            ins = [n.pitch for n in mel_notes if n.start < tick + dur and n.start + n.dur > tick]
            if ins:
                ceiling = min(ins) - gap
            at = [n.pitch for n in mel_notes if n.start <= tick < n.start + n.dur]
            mel = at[0] if at else None
        v = voice(ch, nv, lo, hi, prev, ceiling, center, mel)
        if v is None:
            v = voice(ch, nv, lo - 5, hi + 5, prev, ceiling, center, mel)
        res.append((tick, dur, ch, v))
        prev = v
    return res


def bass_pitch(ch, lo, hi, prev=None, pref=None):
    cands = [p for p in range(lo, hi + 1) if p % 12 == ch.bass]
    if prev is None:
        target = pref if pref else (lo + hi) // 2
        return min(cands, key=lambda p: abs(p - target))
    return min(cands, key=lambda p: (abs(p - prev), -p))
