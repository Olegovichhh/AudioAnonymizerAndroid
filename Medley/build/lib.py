#!/usr/bin/env python3
"""Core helpers: note names, global time, parts, voicing, source loading."""
import itertools, json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'build'))
from extract import extract  # noqa: E402

PPQ = 960
LOG = []          # build log lines (fed into QA report)
STATS = {}        # counters for QA


def log(msg):
    LOG.append(msg)


def stat(key, n=1):
    STATS[key] = STATS.get(key, 0) + n


# ---------------------------------------------------------------- pitch names
_STEP = {'C': 0, 'D': 2, 'E': 4, 'F': 5, 'G': 7, 'A': 9, 'B': 11}
_RE = re.compile(r'^([A-G])(bb|b|#|x|n)?(-?\d)$')
NAMES = ['C', 'C#', 'D', 'Eb', 'E', 'F', 'F#', 'G', 'Ab', 'A', 'Bb', 'B']


def P(name):
    """'Gb4' -> 66, 'Cb2' -> 35 (Cb belongs to the lower B), C4 = 60."""
    m = _RE.match(name)
    if not m:
        raise ValueError(name)
    st, acc, octv = m.groups()
    a = {'bb': -2, 'b': -1, '#': 1, 'x': 2, 'n': 0, None: 0}[acc]
    return 12 * (int(octv) + 1) + _STEP[st] + a


def nn(p):
    return f"{NAMES[p % 12]}{p // 12 - 1}"


def B(bar, beat=1.0):
    """Global beat (quarter notes from 0) for 1-based bar and 1-based beat."""
    return (bar - 1) * 4 + (beat - 1)


def bar_of(t):
    return int(t // 4) + 1


# ---------------------------------------------------------------- notes
class N:
    __slots__ = ('s', 'd', 'p', 'v', 'src')

    def __init__(self, s, d, p, v=80, src=''):
        self.s, self.d, self.p, self.v, self.src = float(s), float(d), int(p), int(v), src

    def copy(self, **kw):
        n = N(self.s, self.d, self.p, self.v, self.src)
        for k, v in kw.items():
            setattr(n, k, v)
        return n

    @property
    def e(self):
        return self.s + self.d

    def __repr__(self):
        return f"N({self.s:.3f},{self.d:.3f},{nn(self.p)},{self.v})"


def seq(bar, text, vel=80, beat=1.0, src='composed'):
    """Monophonic/chordal sequence: 'G4:1 r:0.5 [D4,G4]:0.5 A4:2' starting at bar/beat."""
    out = []
    t = B(bar, beat)
    for tok in text.split():
        name, dur = tok.rsplit(':', 1)
        dur = eval(dur)  # allows 1/3
        if name != 'r':
            names = name.strip('[]').split(',')
            for nmx in names:
                v = vel
                if nmx.endswith('!'):
                    nmx = nmx[:-1]
                    v = min(127, vel + 12)
                out.append(N(t, dur, P(nmx), v, src))
        t += dur
    return out


def shift(notes, semis=0, beats=0.0):
    return [n.copy(p=n.p + semis, s=n.s + beats) for n in notes]


def window(notes, t0, t1, clip=True):
    out = []
    for n in notes:
        if t0 - 1e-6 <= n.s < t1 - 1e-6:
            m = n.copy()
            if clip and m.e > t1:
                m.d = t1 - m.s
            out.append(m)
    return out


# ---------------------------------------------------------------- sources
SOURCES = {
    'volna': 'sources/volna.mid', 'virus': 'sources/virus.mid',
    'solnyshko': 'sources/solnyshko.mid', 'zima': 'sources/zima.mid',
}
_cache = {}


def src_notes(sid, tracks):
    if sid not in _cache:
        ppq, notes, stats = extract(ROOT / SOURCES[sid])
        _cache[sid] = (ppq, notes, stats)
    ppq, notes, _ = _cache[sid]
    out = []
    for n in notes:
        if n['track'] in tracks:
            beat = n['on'] / ppq
            bar = int(beat // 4) + 1
            out.append(N(beat, (n['off'] - n['on']) / ppq, n['pitch'], n['vel'],
                         f"{sid}:t{n['track']}:b{bar}:{beat - (bar - 1) * 4 + 1:.3f}"))
    return out


def dedup(notes, tol=0.035, key='dup'):
    """Remove stacked duplicates (same pitch, onset within tol). Keeps the longest."""
    notes = sorted(notes, key=lambda n: (n.p, n.s))
    out = []
    for n in notes:
        if out and out[-1].p == n.p and abs(out[-1].s - n.s) <= tol:
            stat(key)
            if n.d > out[-1].d:
                out[-1].d = n.d
            continue
        out.append(n)
    return sorted(out, key=lambda n: (n.s, n.p))


def quant(notes, grid=0.25, tol=0.13, key='quant'):
    """Snap onsets/ends that are within tol of the grid (recorded real-time jitter)."""
    out = []
    for n in notes:
        q = round(n.s / grid) * grid
        m = n.copy()
        if abs(q - n.s) <= tol:
            if abs(q - n.s) > 1e-6:
                stat(key)
                STATS[key + '_maxdev'] = max(STATS.get(key + '_maxdev', 0), abs(q - n.s))
            m.s = q
        else:
            stat(key + '_kept_offgrid')
        e = round(n.e / grid) * grid
        if abs(e - n.e) <= tol:
            m.d = max(grid / 2, e - m.s)
        else:
            m.d = max(grid / 2, n.e - m.s)
        out.append(m)
    return out


def take(notes, sb0, sb1, gb0, semis=0):
    """Map inclusive source bars sb0..sb1 to global bar gb0 (onset-based, clipped)."""
    t0, t1 = (sb0 - 1) * 4, sb1 * 4
    off = (gb0 - 1) * 4 - t0
    return [n.copy(s=n.s + off, p=n.p + semis) for n in window(notes, t0, t1)]


# ---------------------------------------------------------------- voicing
def voice_chords(chords, lo, hi, nvoices=4, prev=None, need_bass_pc=False):
    """chords: list of (start, dur, pcs[list, priority order]).
    Returns list of voices (lists of N) using minimal-motion voice leading."""
    voices = [[] for _ in range(nvoices)]
    cur = prev
    for (s, d, pcs) in chords:
        pcs = list(dict.fromkeys(pcs))
        req = pcs[:min(len(pcs), nvoices)]
        cand_p = [p for p in range(lo, hi + 1) if p % 12 in pcs]
        best = None
        for combo in itertools.combinations(cand_p, nvoices):
            cov = {p % 12 for p in combo}
            if not set(req) <= cov:
                continue
            # spacing: adjacent upper voices within an octave
            if any(combo[i + 1] - combo[i] > 12 for i in range(1, nvoices - 1)):
                continue
            cost = 0.0
            if cur:
                cost += sum(abs(a - b) for a, b in zip(combo, cur))
                for i in range(nvoices):
                    for j in range(i + 1, nvoices):
                        a0, a1 = cur[j] - cur[i], combo[j] - combo[i]
                        if a0 % 12 in (0, 7) and a0 % 12 == a1 % 12 and cur[i] != combo[i]:
                            cost += 30  # parallel 5th/8ve
            else:
                cost += abs(sum(combo) / nvoices - (lo + hi) / 2)
            cost += 0.5 * (nvoices - len(cov))
            if best is None or cost < best[0]:
                best = (cost, combo)
        if best is None:
            continue
        cur = best[1]
        for i, p in enumerate(cur):
            voices[i].append(N(s, d, p, 70, 'voiced'))
    return voices


def merge_ties(notes, gap=1e-3):
    """Merge consecutive same-pitch notes that touch (for sustained pads)."""
    notes = sorted(notes, key=lambda n: (n.p, n.s))
    out = []
    for n in notes:
        if out and out[-1].p == n.p and abs(out[-1].e - n.s) < gap:
            out[-1].d += n.d
        else:
            out.append(n.copy())
    return sorted(out, key=lambda n: (n.s, n.p))


def load_json(rel):
    return json.loads((ROOT / rel).read_text(encoding='utf-8-sig'))
