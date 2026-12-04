"""Фактурные помощники: бас, гармония, арпеджио, пассажи, педаль, темп."""
from model import Note, PPQ, DYN
from harmony import voice_timeline, bass_pitch


def tempo_set(sc, sec, bar, beat, bpm):
    sc.tempo.append((sec.t(bar, beat), float(bpm)))


def tempo_ramp(sc, sec, bar0, beat0, bar1, beat1, bpm0, bpm1, step=0.5):
    """Плавное изменение темпа шагами по step четвертей (по умолчанию 1/8)."""
    t0, t1 = sec.t(bar0, beat0), sec.t(bar1, beat1)
    n = max(1, int(round((t1 - t0) / (step * PPQ))))
    for i in range(n):
        sc.tempo.append((t0 + int(i * (t1 - t0) / n), bpm0 + (bpm1 - bpm0) * i / max(1, n - 1)))


def chord_pitches(ch, lo, hi, tens=False):
    pcs = ch.allowed() if tens else ch.pcs()
    return [p for p in range(lo, hi + 1) if p % 12 in pcs]


def harmony_notes(voiced, vel, pattern='sustain', sec=None, legato=15, tag='harm'):
    out = []
    for (tick, dur, ch, v) in voiced:
        if not v:
            continue
        if pattern == 'sustain':
            for p in v:
                out.append(Note(tick, dur + legato, p, vel, tag))
        elif pattern == 'waltz':          # «па-па»: доли 2 и 3
            bar, beat = sec.bar_of(tick)
            end = tick + dur
            for b in (1.0, 2.0):
                t = sec.t(bar, b)
                if tick <= t < end:
                    for p in v:
                        out.append(Note(t, int(0.55 * PPQ), p, vel - (4 if b == 2.0 else 0), tag))
        elif pattern == 'pulse':          # пульсация четвертями
            t = tick
            while t < tick + dur:
                for p in v:
                    out.append(Note(t, int(0.8 * PPQ), p, vel, tag))
                t += PPQ
        elif pattern == 'stab':
            for p in v:
                out.append(Note(tick, int(0.9 * PPQ), p, vel, tag))
    return out


def unison_voicing(ch, lo, hi):
    return [p for p in range(lo, hi + 1) if p % 12 == ch.root]


def voice(timeline, nv=4, lo=50, hi=72, center=None, mel=None, gap=2):
    voiced = voice_timeline([x for x in timeline if x[2].qual != 'unison'], nv, lo, hi, center, mel, gap)
    res, it = [], iter(voiced)
    vmap = {(x[0], x[2].sym): x for x in voiced}
    for x in timeline:
        if x[2].qual == 'unison':
            res.append((x[0], x[1], x[2], unison_voicing(x[2], lo, hi)))
        else:
            res.append(vmap[(x[0], x[2].sym)])
    return res


def _mel_top(mel, t):
    ps = [n.pitch for n in mel if n.start <= t < n.start + n.dur]
    return max(ps) if ps else None


def bass_notes(timeline, sec, vel, pattern='sustain', lo=28, hi=50, start_pref=None, tag='bass', mel=None):
    """mel — ноты мелодии: октава баса выбирается так, чтобы не было параллельных 5/8 с мелодией."""
    out, prev = [], None
    tl = list(timeline)
    for i, (tick, dur, ch, bar, beat) in enumerate(tl):
        p = bass_pitch(ch, lo, hi, prev, start_pref)
        if mel and prev is not None:
            m0, m1 = _mel_top(mel, tick - 1), _mel_top(mel, tick)
            if m0 is not None and m1 is not None and m0 != m1:
                def par(q):
                    return (q - prev) * (m1 - m0) > 0 and (m0 - prev) % 12 == (m1 - q) % 12 and (m1 - q) % 12 in (0, 7)
                if par(p):
                    alts = [q for q in range(lo - 7, hi + 8) if q % 12 == ch.bass and not par(q)]
                    if alts:
                        p = min(alts, key=lambda q: abs(q - prev))
        nxt = None
        if i + 1 < len(tl):
            nxt = bass_pitch(tl[i + 1][2], lo, hi, p)
        if pattern == 'sustain':
            out.append(Note(tick, dur + 10, p, vel, tag))
        elif pattern == 'ballad':
            if dur >= 2 * PPQ and nxt is not None and nxt != p:
                main = dur - PPQ // 2
                out.append(Note(tick, main, p, vel, tag))
                # подход восьмой: хроматически/диатонически к следующему басу
                step = 1 if nxt > p else -1
                appr = nxt - step if abs(nxt - p) > 2 else (p + 7 if p + 7 <= hi else p - 5)
                out.append(Note(tick + main, PPQ // 2, appr, vel - 8, tag))
            else:
                out.append(Note(tick, dur, p, vel, tag))
        elif pattern == 'waltz':
            if beat == 0:
                out.append(Note(tick, int(0.9 * PPQ), p, vel, tag))
        elif pattern == 'halves':
            t = tick
            while t < tick + dur:
                d = min(2 * PPQ, tick + dur - t)
                out.append(Note(t, d, p, vel, tag))
                t += 2 * PPQ
        prev = p
    return out


def seq_pitches(pitches, n, direction='up'):
    """Индексы по списку высот: up / down / updown (отражение у краёв)."""
    L = len(pitches)
    if L == 0:
        return []
    res = []
    if direction in ('up', 'down'):
        for i in range(n):
            k = i % L
            res.append(pitches[k] if direction == 'up' else pitches[L - 1 - k])
        return res
    i, d = 0, 1
    for _ in range(n):
        res.append(pitches[i])
        if L == 1:
            continue
        if not (0 <= i + d < L):
            d = -d
        i += d
    return res


def sweep(sec, bar, beat, beats, pitches, per_beat, direction='up', vel=60, vel_end=None, tag='pno', dur_factor=1.0):
    n = int(round(beats * per_beat))
    ps = seq_pitches(sorted(pitches), n, direction)
    out = []
    vel_end = vel if vel_end is None else vel_end
    for i, p in enumerate(ps):
        t = sec.t(bar, beat + i / per_beat)
        v = int(vel + (vel_end - vel) * i / max(1, n - 1))
        out.append(Note(t, int(PPQ / per_beat * dur_factor) + 5, p, v, tag))
    return out


def lh_arp(sec, tick, dur, ch, vel, lo=36, hi=64, step=0.5, tag='pno'):
    """Левая рука: бас + аккордовые звуки вверх-вниз восьмыми."""
    b = min(p for p in range(lo, lo + 12) if p % 12 == ch.bass)
    ups = [p for p in chord_pitches(ch, b + 7, hi, tens=False) if p % 12 != ch.bass or p > b + 11][:4]
    seq = [b] + ups
    if len(seq) > 2:
        seq = seq + seq[-2:0:-1]
    out, t, i = [], tick, 0
    while t < tick + dur:
        p = seq[i % len(seq)]
        out.append(Note(t, int(step * PPQ * 1.6), p, vel - (0 if i == 0 else 8), tag))
        t += int(step * PPQ)
        i += 1
    return out


def pedal(timeline, lag=40, release_at=None):
    """CC64: «запаздывающая» педаль — снять на смене гармонии, взять через lag тиков."""
    ev = []
    for (tick, dur, *_rest) in timeline:
        ev.append((max(0, tick), 64, 0))
        ev.append((tick + lag, 64, 127))
    if release_at is not None:
        ev.append((release_at, 64, 0))
    return ev


def avoid_m2(notes, mel, keep_tags=('mel',)):
    """Убрать из аккомпанемента звуки, дающие малую секунду с мелодией в момент своего начала."""
    out = []
    for n in notes:
        if any(k in n.tag for k in keep_tags):
            out.append(n); continue
        bad = any(m.start <= n.start + 30 < m.start + m.dur and abs(m.pitch - n.pitch) == 1 for m in mel)
        if not bad:
            out.append(n)
    return out
