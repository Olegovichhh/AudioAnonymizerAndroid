"""Фаза 2. Тематическая библиотека: ячейки M1–M5 (из source.mid), трансформации, новые темы.
Мотив = список (offset, dur, pitch) в четвертях; pitch может быть int или кортежем (аккорд)."""
import json, os
from model import P, PPQ, Note, DYN

HERE = os.path.dirname(os.path.abspath(__file__))
_MEL = json.load(open(os.path.join(HERE, '..', 'analysis', 'melody.json')))['notes']
_CNT = json.load(open(os.path.join(HERE, '..', 'analysis', 'counterline.json')))['notes']


# ---------- DSL ----------
def line(text):
    """'F5/1.5 Eb5/.5 Db5 C5 | r/2 C4+E4+G4/2' -> [(off, dur, pitch|tuple)]. Длительность по умолчанию = предыдущая."""
    out, off, dur = [], 0.0, 1.0
    for tok in text.replace('|', ' ').split():
        if '/' in tok:
            p, d = tok.split('/')
            dur = float(d)
        else:
            p = tok
        if p != 'r':
            ps = tuple(P(x) for x in p.split('+'))
            out.append((off, dur, ps[0] if len(ps) == 1 else ps))
        off += dur
    return out


def clip_bars(m, beats=4.0):
    """Укоротить ноты, переходящие через тактовую черту (для смены гармонии на сильной доле)."""
    import math
    res = []
    for o, d, p in m:
        bar_end = (math.floor(o / beats + 1e-9) + 1) * beats
        res.append((o, min(d, bar_end - o), p))
    return res


def length(m):
    return max(o + d for o, d, _ in m) if m else 0.0


# ---------- извлечение из песни ----------
def song(bar0, bar1, transpose=0, src=_MEL):
    """Ноты песни в тактах bar0..bar1 (нумерация без отсчёта), offset от начала bar0, в четвертях."""
    res = []
    for n in src:
        if bar0 <= n['bar'] <= bar1:
            off = (n['bar'] - bar0) * 4 + n['pos16'] / 4
            res.append((off, n['dur16'] / 4, n['pitch'] + transpose))
    return res


VERSE = song(9, 16)          # куплет, 8 т. (G)
PRECHORUS = song(17, 24)     # предприпев, 8 т.
CHORUS = song(25, 32)        # припев, 8 т. (4 т. × 2)

# ячейки
M1 = [(0, 1, P('D#4')), (1, 3, P('E4'))]                       # «Зов»: D#->E (бас припева G-D-D#-E)
M2 = song(9, 9)[:4]                                           # «Колыбель»: C5 B4 A4 B4
M3 = song(25, 26)                                             # «Хук»: репетиция×3 + взлёт + ответ
M4 = song(17, 17)                                             # «Порыв»: E F# E C .. G
M5 = [(0, 4, P('G4')), (4, 4, P('F#4')), (8, 4, P('D#4')), (12, 4, P('E4'))]  # «Нить» (T6, т. 25–28)


def counter_source():
    return [(n['bar'], n['pos16'], n['name']) for n in _CNT if 25 <= n['bar'] <= 29]


# ---------- трансформации ----------
def transpose(m, k):
    return [(o, d, (tuple(x + k for x in p) if isinstance(p, tuple) else p + k)) for o, d, p in m]


MAJOR = [0, 2, 4, 5, 7, 9, 11]
MINOR = [0, 2, 3, 5, 7, 8, 10]
LYDIAN = [0, 2, 4, 6, 7, 9, 11]
DORIAN = [0, 2, 3, 5, 7, 9, 10]


def _deg(p, tonic, scale):
    rel = p - tonic
    octv, pc = divmod(rel, 12)
    best = min(range(7), key=lambda i: abs(scale[i] - pc))
    return octv * 7 + best, pc - scale[best]


def _pitch(deg, tonic, scale, alt=0):
    octv, i = divmod(deg, 7)
    return tonic + octv * 12 + scale[i] + alt


def diatonic_transpose(m, steps, tonic, scale=MAJOR):
    return [(o, d, _pitch(_deg(p, tonic, scale)[0] + steps, tonic, scale, _deg(p, tonic, scale)[1])) for o, d, p in m]


def mode_change(m, tonic_from, scale_from, tonic_to, scale_to):
    """Ладовое переосмысление: ступени сохраняются, лад и тоника меняются (мажор<->минор<->лидийский)."""
    res = []
    for o, d, p in m:
        deg, alt = _deg(p, tonic_from, scale_from)
        res.append((o, d, _pitch(deg, tonic_to, scale_to, alt)))
    return res


def invert(m, axis):
    return [(o, d, 2 * axis - p) for o, d, p in m]


def augment(m, f):
    return [(o * f, d * f, p) for o, d, p in m]


def retime(m, rhythm):
    """Переметризация: новые (offset, dur) по порядку нот (например 4/4 -> 3/4)."""
    return [(o2, d2, p) for (o2, d2), (_, _, p) in zip(rhythm, m)]


def sequence(m, reps, interval, period=None, tonic=None, scale=None):
    """Секвенция: reps повторов со сдвигом interval (полутоны или ступени при заданном ладе)."""
    period = period or length(m)
    res = []
    for r in range(reps):
        seg = diatonic_transpose(m, interval * r, tonic, scale) if scale else transpose(m, interval * r)
        res += [(o + r * period, d, p) for o, d, p in seg]
    return res


def shift(m, k):
    return [(o + k, d, p) for o, d, p in m]


# ---------- новые темы ----------
def waltz_theme():
    """Раздел III, тема вальса в B♭ (16 т., 3/4): a–a'–b–a''. Голова = M4, переинтонированный в 3/4:
    ступени 6–7–6–4 (G–A–G–E♭; 7–6 — группетто-шестнадцатые внутри восьмой) и скачок к 1' (B♭) на сильную долю т. 2.
    Ритм ♩. ♪ ♩ | 𝅗𝅥 ♩ | 𝅗𝅥. Диапазон E♭4–F6 = 26 полутонов (> дуодецимы)."""
    a = line('G4/1.5 A4/.25 G4/.25 Eb4/1 | Bb4/2 A4/1 | G4/3 | F4/1 Eb4/1 D4/1')
    a1 = line('G4/1.5 A4/.25 G4/.25 Eb4/1 | D5/2 Ab4/1 | G4/1 Bb4/1 Eb5/1 | D5/2 Eb5/1')
    b = line('D5/1 F5/1 A5/1 | C6/2 Bb5/1 | G5/1 Bb5/1 D6/1 | F6/2 Eb6/1')
    a2 = line('D6/1.5 Eb6/.25 D6/.25 Bb5/1 | F6/2 B5/1 | C6/1 G5/1 Gb5/1 | E5/2 C#5/1')
    return a + shift(a1, 12) + shift(b, 24) + shift(a2, 36)


def luna_theme():
    """Раздел IV, тема «Луна» в D♭ (16 т.): a–a'–b–a''. Возвращает dict частей (offset от начала такта части),
    'pickup' — затакт A♭4 на 4-й доле предыдущего такта. Лидийский G♮ (т. 3 a), медиант Amaj7♯11 в a' (D♯, G♯ = M1),
    b — контур хука M3 в D♭ (ступени песни), a'' — вершина B♭5 (во 2-м проведении B♭6 у I скрипок)."""
    a = line('F5/1.5 Eb5/.5 Db5/1 C5/1 | Db5/2 Ab4/2 | G4/1 Ab4/1 Bb4/1 Db5/1 | C5/3')
    a1 = line('F5/1.5 Eb5/.5 Db5/1 C5/1 | Db5/2 Ab4/2 | G#4/1 A4/1 B4/1 D#5/1 | Eb5/3')
    # b: ритм хука припева, ступени 3 3 3 1 3 5 5 | 2 2 2 7 2 3 4 | 2 2 4 4 4 3 2 | 1 (как у песни) в D♭
    b = mode_change(song(25, 28), P('G4'), MAJOR, P('Db4'), MAJOR)
    a2 = line('F5/1.5 Eb5/.5 Db5/1 Ab5/1 | Bb5/2 A5/1 Gb5/1 | F5/1 Ab5/1 Bb5/1 G5/1 | Eb5/1 Db5/3')
    return {'pickup': P('Ab4'), 'a': a, 'a1': a1, 'b': b, 'a2': a2}


# ---------- размещение ----------
def place(sec, bar, beat, m, vel=60, tag='', contour=True, legato=0):
    """Мотив -> ноты в тиках раздела. Velocity: базовая ±8 по контуру мелодии."""
    if not m:
        return []
    ps = [p if not isinstance(p, tuple) else max(p) for _, _, p in m]
    mean = sum(ps) / len(ps)
    out = []
    for o, d, p in m:
        start = sec.t(bar, beat + o)
        dur = int(round(d * PPQ)) + legato
        top = p if not isinstance(p, tuple) else max(p)
        v = vel + (max(-8, min(8, round((top - mean) * 1.2))) if contour else 0)
        for q in (p if isinstance(p, tuple) else (p,)):
            out.append(Note(start, max(30, dur), q, max(1, min(127, v)), tag))
    return out
