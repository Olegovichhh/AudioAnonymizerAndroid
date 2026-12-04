"""Выразительность (PLAN §5.4): CC11-кривые фраз, гуманизация, дыхание, legato."""
import math, random
from model import PPQ, Note

NO_HUMANIZE = ('sffz', 'tutti', 'break', 'final')


def phrases(notes, gap=PPQ // 2):
    """Группировка нот трека во фразы: тишина ≥ gap — граница."""
    ns = sorted(notes, key=lambda n: n.start)
    res, cur, end = [], [], -1
    for n in ns:
        if cur and n.start - end >= gap:
            res.append(cur); cur = []
        cur.append(n)
        end = max(end, n.start + n.dur) if cur[:-1] else n.start + n.dur
    if cur:
        res.append(cur)
    return res


def cc11_curve(notes, step=PPQ // 4, depth=14):
    """Швеллер на каждую фразу: уровень от средней velocity + синусоидальная вилка; шаг 1/16."""
    ev = []
    for ph in phrases(notes):
        t0 = ph[0].start
        t1 = max(n.start + n.dur for n in ph)
        avg = sum(n.vel for n in ph) / len(ph)
        base = 58 + 0.42 * avg
        n = max(2, (t1 - t0) // step)
        for i in range(n + 1):
            x = i / n
            # подъём к 60 % фразы, спад к концу
            shape = math.sin(math.pi * min(1.0, x / 1.2)) if x < 0.6 else math.sin(math.pi * (0.5 + (x - 0.6) / 0.8 * 0.5))
            ev.append((t0 + i * step, 11, int(max(30, min(127, round(base + depth * shape - depth / 2))))))
    return ev


def humanize(notes, seed, dt=6, dv=5):
    rng = random.Random(seed)
    for n in notes:
        if any(k in n.tag for k in NO_HUMANIZE):
            continue
        n.start = max(0, n.start + rng.randint(-dt, dt))
        n.vel = max(1, min(127, n.vel + rng.randint(-dv, dv)))
    return notes


def legato(notes, overlap=15):
    """Мелодическая линия: если следующая нота начинается ровно в конце текущей — перекрытие 10–20 тиков."""
    starts = sorted({n.start for n in notes})
    import bisect
    for n in notes:
        e = n.start + n.dur
        i = bisect.bisect_left(starts, e - 2)
        if i < len(starts) and abs(starts[i] - e) <= 2:
            n.dur += overlap
    return notes


def breathe(notes, sc, max_sec=8.0, breath=PPQ // 2 + 40):
    """Духовым: фраза не длиннее max_sec без паузы ≥ 1/8. Обрезаем ноты перед точкой вдоха."""
    ns = sorted(notes, key=lambda n: n.start)
    changed = True
    guard = 0
    while changed and guard < 200:
        changed = False
        guard += 1
        for ph in phrases(ns, gap=PPQ // 2):
            t0 = ph[0].start
            t1 = max(n.start + n.dur for n in ph)
            if sc.seconds(t1) - sc.seconds(t0) <= max_sec:
                continue
            # точка вдоха — последнее начало ноты, не позже t0 + max_sec*0.9
            limit = t0
            for n in ph:
                if sc.seconds(n.start) - sc.seconds(t0) <= max_sec * 0.85 and n.start > t0:
                    limit = n.start
            if limit == t0:
                continue
            for n in ph:
                if n.start < limit < n.start + n.dur + 1 or (n.start < limit and n.start + n.dur > limit - breath):
                    n.dur = max(PPQ // 4, limit - breath - n.start)
            changed = True
            break
    return ns
