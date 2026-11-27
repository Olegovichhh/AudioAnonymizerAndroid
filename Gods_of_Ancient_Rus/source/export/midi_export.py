"""MIDI-экспорт: tempo map, размеры, динамика, артикуляция, тремоло, вилки."""
import random
from fractions import Fraction as Fr
import mido

from source.orchestration.instruments import INSTR, ORDER, PERC_MAP, GLOCK_SHIFT
from source.composition.notation import m21_to_midi, PERC

TPQ = 480
VEL = {"pppp": 18, "ppp": 26, "pp": 36, "p": 48, "mp": 60, "mf": 72, "f": 88,
       "ff": 104, "fff": 118}
LEVELS = ["pppp", "ppp", "pp", "p", "mp", "mf", "f", "ff", "fff"]
SUSTAINED = {"winds", "bayans"}
PLUCKED = {"domras", "balalaikas", "gusli"}


def tick(off):
    return int(round(Fr(off) * TPQ))


def tempo_at(tempi, off):
    q = tempi[0][1]
    for o, qq, *_ in tempi:
        if o <= off:
            q = qq
        else:
            break
    return q


def event_levels(events):
    """Базовая громкость (0..127) каждой ноты с учётом вилок."""
    lv = [None] * len(events)
    cur = VEL["mf"]
    wedge_start = None
    wedge_dir = 0
    for i, e in enumerate(events):
        if e.dyn in VEL:
            new = VEL[e.dyn]
            if wedge_start is not None:
                a = wedge_start
                span = i - a
                for k in range(a, i):
                    lv[k] = lv[a] + (new - lv[a]) * (k - a) / max(1, span)
                wedge_start = None
            cur = new
        elif e.dyn in ("sfz", "sf"):
            pass
        elif e.dyn in ("fp", "sfp"):
            cur = VEL["p"]
        if e.wedge in ("cresc", "dim"):
            wedge_start = i
            wedge_dir = 1 if e.wedge == "cresc" else -1
        elif e.wedge == "stop" and wedge_start is not None:
            a = wedge_start
            target = max(20, min(120, lv[a] + 22 * wedge_dir)) if lv[a] else cur
            for k in range(a, i + 1):
                if lv[k] is None:
                    lv[k] = cur
                lv[k] = lv[a] + (target - lv[a]) * (k - a) / max(1, i - a)
            cur = target
            wedge_start = None
            lv[i] = cur
            continue
        lv[i] = cur if lv[i] is None else lv[i]
    if wedge_start is not None:   # незакрытая вилка
        a = wedge_start
        n = len(events) - a
        for k in range(a, len(events)):
            lv[k] = max(20, min(120, lv[a] + 22 * wedge_dir * (k - a) / max(1, n)))
    return [lv[i] if lv[i] is not None else cur for i in range(len(events))]


def note_events(part, events, tempi, seed=0, sounding=True):
    """Список (tick_on, tick_off, key, vel, program_override) для партии."""
    rnd = random.Random(hash(part) % 1000 + seed)
    group = INSTR[part][8]
    lv = event_levels(events)
    out = []
    # склеивание связок
    i = 0
    n = len(events)
    while i < n:
        e = events[i]
        if e.is_rest:
            i += 1
            continue
        dur = e.dur
        j = i
        while events[j].tie_start and j + 1 < n and events[j + 1].pitches == e.pitches \
                and events[j + 1].off == events[j].end:
            j += 1
            dur += events[j].dur
        vel = lv[i]
        if e.dyn in ("sfz", "sf"):
            vel = max(vel + 25, 110)
        if e.dyn in ("fp", "sfp"):
            vel = VEL["f"]
        if "acc" in e.arts:
            vel += 14
        if "marc" in e.arts:
            vel += 20
        vel = int(max(12, min(127, vel + rnd.randint(-3, 3))))
        if "stacc" in e.arts:
            fac = Fr(45, 100)
        elif "ten" in e.arts:
            fac = Fr(1)
        elif group in SUSTAINED:
            fac = Fr(96, 100)
        else:
            fac = Fr(92, 100)
        # фермата: удлинение отражено в tempo map
        keys = []
        prog = None
        for p in e.pitches:
            if p in PERC:
                keys.append(PERC_MAP[p][3])
            else:
                k = m21_to_midi(p)
                if part == "p5" and e.instr == "glock":
                    k += GLOCK_SHIFT
                    prog = 9
                elif part == "p5":
                    prog = 14
                keys.append(k)
        on = e.off
        trem = e.trem and (group in PLUCKED or group == "perc")
        if trem:
            q = tempo_at(tempi, on)
            per_sec = 13.0 if group != "perc" else 16.0
            step = Fr(q / 60.0 / per_sec).limit_denominator(64)
            reps = max(1, int(dur / step))
            step = dur / reps
            for r in range(reps):
                t0 = on + step * r
                v = int(max(10, min(127, vel * (0.82 if r else 1.0) + rnd.randint(-6, 6))))
                for kk, k in enumerate(keys):
                    out.append((tick(t0) + kk * 3, tick(t0 + step * Fr(95, 100)), k, v, prog))
        else:
            spread = 14 if (group in ("balalaikas", "gusli") and len(keys) > 2) else 0
            jit = rnd.randint(-4, 4) if group != "perc" else rnd.randint(-2, 2)
            for kk, k in enumerate(sorted(keys)):
                t_on = max(0, tick(on) + jit + kk * spread)
                t_off = max(t_on + 10, tick(on + dur * fac))
                out.append((t_on, t_off, k, vel, prog))
        i = j + 1
    return out


def cc_curve(events, lv_fn=None):
    """Кривая CC11 для протяжных инструментов (вилки внутри длинных нот)."""
    lv = event_levels(events)
    pts = []
    for e, v in zip(events, lv):
        pts.append((e.off, v))
    if events:
        pts.append((events[-1].end, lv[-1]))
    return pts


def build_midi(mv_list, path, parts=None, separate_channels=False, gain=None):
    """Записывает Type-1 MIDI. mv_list — список (offset, Movement)."""
    mid = mido.MidiFile(type=1, ticks_per_beat=TPQ, charset="utf-8")
    # дорожка темпа/размеров
    meta = mido.MidiTrack()
    mid.tracks.append(meta)
    tempi_all, ts_all, marks = [], [], []
    for base, mv in mv_list:
        for o, q, txt, show, ref in mv.tempi:
            tempi_all.append((base + o, q))
        starts = mv.bar_starts()
        prev = None
        for b, (num, den) in enumerate(mv.bar_ts):
            if (num, den) != prev:
                ts_all.append((base + starts[b], num, den))
                prev = (num, den)
        marks.append((base, f"{mv.number}. {mv.title} — {mv.subtitle}"))
        for b, lab in mv.marks:
            marks.append((base + mv.at(b), str(lab)))
    tempi_all.sort(key=lambda x: x[0])
    evs = []
    for o, q in tempi_all:
        evs.append((tick(o), 0, mido.MetaMessage("set_tempo", tempo=mido.bpm2tempo(q))))
    for o, n, d in ts_all:
        evs.append((tick(o), 1, mido.MetaMessage("time_signature", numerator=n, denominator=d)))
    for o, t in marks:
        evs.append((tick(o), 2, mido.MetaMessage("marker", text=t)))
    evs.sort(key=lambda x: (x[0], x[1]))
    last = 0
    meta.append(mido.MetaMessage("track_name", name="Боги Древней Руси"))
    for t, _, m in evs:
        meta.append(m.copy(time=t - last))
        last = t
    tempi_sorted = [(o, q) for o, q in tempi_all]
    end_tick = tick(mv_list[-1][0] + mv_list[-1][1].length) + TPQ * 2
    meta.append(mido.MetaMessage("end_of_track", time=max(0, end_tick - last)))

    use = parts or ORDER
    free = [c for c in range(16) if c != 9]
    for idx, p in enumerate(use):
        name, short, clef, wr, rng, ch, prog, nplay, group = INSTR[p]
        if separate_channels:
            ch = 9 if ch == 9 else free[idx % len(free)]
        tr = mido.MidiTrack()
        mid.tracks.append(tr)
        tr.append(mido.MetaMessage("track_name", name=name))
        msgs = []
        if ch != 9:
            msgs.append((0, 0, mido.Message("program_change", channel=ch, program=prog)))
            msgs.append((0, 0, mido.Message("control_change", channel=ch, control=7,
                                            value=int(gain.get(p, 100) if gain else 100))))
            msgs.append((0, 0, mido.Message("control_change", channel=ch, control=91, value=50)))
        cur_prog = prog
        for base, mv in mv_list:
            events = sorted(mv.parts.get(p, []), key=lambda e: e.off)
            tmv = [(o, q, None, None, None) for o, q in
                   [(o - base, q) for o, q in tempi_sorted]]
            tmv = sorted([x for x in tmv], key=lambda x: x[0]) or [(0, 100, 0, 0, 0)]
            for on, off, k, v, pr in note_events(p, events, tmv):
                b = tick(base)
                if pr is not None and pr != cur_prog and ch != 9:
                    msgs.append((b + on - 1, 0, mido.Message("program_change", channel=ch, program=pr)))
                    cur_prog = pr
                msgs.append((b + on, 2, mido.Message("note_on", channel=ch, note=k, velocity=v)))
                msgs.append((b + off, 1, mido.Message("note_off", channel=ch, note=k, velocity=0)))
            if group in SUSTAINED and events:
                pts = cc_curve(events)
                for (o1, v1), (o2, v2) in zip(pts, pts[1:]):
                    steps = max(1, int((o2 - o1) * 4))
                    for s in range(steps):
                        o = o1 + (o2 - o1) * s / steps
                        v = v1 + (v2 - v1) * s / steps
                        msgs.append((tick(base + o), 0, mido.Message(
                            "control_change", channel=ch, control=11,
                            value=int(max(40, min(127, 50 + v * 0.65))))))
        msgs.sort(key=lambda x: (x[0], x[1]))
        # защита от перекрытия одинаковых нот на канале
        last = 0
        active = {}
        for t, pri, m in msgs:
            t = max(t, 0)
            if m.type == "note_on":
                key = m.note
                if active.get(key, 0) > 0:
                    tr.append(mido.Message("note_off", channel=m.channel, note=key, velocity=0, time=t - last))
                    last = t
                    active[key] -= 1
                active[key] = active.get(key, 0) + 1
            elif m.type == "note_off":
                if active.get(m.note, 0) <= 0:
                    continue
                active[m.note] -= 1
            tr.append(m.copy(time=t - last))
            last = t
        tr.append(mido.MetaMessage("end_of_track", time=0))
    mid.save(path)
    return mid
