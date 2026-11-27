"""MusicXML-экспорт через music21 (записанная высота для транспонирующих)."""
from fractions import Fraction as Fr
import copy

from music21 import tie as m21tie
from music21 import (stream, note, chord, meter, key, clef, tempo, expressions,
                     articulations, dynamics, spanner, instrument, interval,
                     metadata, layout, duration, pitch as m21pitch, bar)

from source.orchestration.instruments import INSTR, ORDER, PERC_MAP
from source.composition.notation import PERC

CLEFS = {"treble": clef.TrebleClef, "bass": clef.BassClef, "perc": clef.PercussionClef}
DYN_OK = {"pppp", "ppp", "pp", "p", "mp", "mf", "f", "ff", "fff", "sfz", "sf", "fp", "sfp"}


def make_instrument(p):
    name, short, cl, wr, *_ = INSTR[p]
    ins = instrument.Instrument()
    ins.partName = name
    ins.partAbbreviation = short
    ins.instrumentName = name
    ins.instrumentAbbreviation = short
    if wr:
        # звучит ниже записанного на wr
        ins.transposition = interval.Interval(wr).reverse()
    pass
    if INSTR[p][6] and p not in ("p2", "p3", "p4"):
        ins.midiProgram = INSTR[p][6]
    return ins


def split_at_bars(events, starts):
    """Режем события по тактовым чертам (с лигами)."""
    out = []
    for e in events:
        segs = []
        a, b = e.off, e.end
        cut = [s for s in starts if a < s < b]
        pts = [a] + cut + [b]
        for i in range(len(pts) - 1):
            ne = copy.copy(e)
            ne.arts = set(e.arts)
            ne.off, ne.dur = pts[i], pts[i + 1] - pts[i]
            if i > 0:
                ne.tie_stop = True
                ne.dyn = None
                ne.text = None
                ne.slur_start = False
                ne.wedge = None
                ne.arts = ne.arts - {"acc", "marc", "stacc"}
            if i < len(pts) - 2:
                ne.tie_start = True
                ne.slur_stop = False
                ne.fermata = False
            segs.append(ne)
        out.extend(segs)
    return out


def m21_obj(e, p, written_iv):
    if e.is_rest:
        n = note.Rest()
    elif e.pitches[0] in PERC:
        if len(e.pitches) == 1:
            n = note.Unpitched()
            _, st, oc, _ = PERC_MAP[e.pitches[0]]
            n.displayStep, n.displayOctave = st, oc
        else:
            ups = []
            for x in e.pitches:
                u = note.Unpitched()
                _, st, oc, _ = PERC_MAP[x]
                u.displayStep, u.displayOctave = st, oc
                ups.append(u)
            from music21 import percussion
            n = percussion.PercussionChord(ups)
    else:
        ps = [m21pitch.Pitch(x) for x in e.pitches]
        if written_iv:
            ps = [x.transpose(written_iv) for x in ps]
        n = note.Note(ps[0]) if len(ps) == 1 else chord.Chord(ps)
    n.duration = duration.Duration(Fr(e.dur))
    if not e.is_rest:
        if e.tie_start and e.tie_stop:
            n.tie = m21tie.Tie("continue")
        elif e.tie_start:
            n.tie = m21tie.Tie("start")
        elif e.tie_stop:
            n.tie = m21tie.Tie("stop")
        A = {"stacc": articulations.Staccato, "acc": articulations.Accent,
             "ten": articulations.Tenuto, "marc": articulations.StrongAccent}
        for a in sorted(e.arts):
            n.articulations.append(A[a]())
        if e.trem and not e.tie_stop:
            t = expressions.Tremolo()
            t.numberOfMarks = 3
            n.expressions.append(t)
        elif e.trem:
            t = expressions.Tremolo()
            t.numberOfMarks = 3
            n.expressions.append(t)
    if e.fermata:
        n.expressions.append(expressions.Fermata())
    return n


def build_part(mv, p, starts, top=False, bar_offset=0, events=None):
    name, short, cl, wr, *_ = INSTR[p]
    written_iv = interval.Interval(wr) if wr else None
    part = stream.PartStaff() if p in ("gkr", "gkl") else stream.Part()
    part.id = p
    part.partName = name
    part.partAbbreviation = short
    ins = make_instrument(p)
    evs = sorted(events if events is not None else mv.parts.get(p, []), key=lambda e: e.off)
    evs = split_at_bars(evs, starts)
    # группировка по тактам
    by_bar = [[] for _ in range(len(starts) - 1)]
    bi = 0
    for e in evs:
        while e.off >= starts[bi + 1]:
            bi += 1
        by_bar[bi].append(e)
    keymap = {b: (f, m) for b, f, m in mv.keys}
    prev_ts = None
    slur_open = None
    wedge_open = None
    wedge_last = None
    spans = []
    seen_perc = set()
    prev_instr = None
    for b in range(len(starts) - 1):
        m = stream.Measure(number=b + 1 + bar_offset)
        num, den = mv.bar_ts[b]
        if b == 0:
            m.insert(0, ins)
            m.insert(0, CLEFS[cl]())
        if (num, den) != prev_ts:
            ts = meter.TimeSignature(f"{num}/{den}")
            m.insert(0, ts)
            prev_ts = (num, den)
        if (b + 1) in keymap and cl != "perc" and p not in ("timp",):
            f, mode = keymap[b + 1]
            ks = key.KeySignature(f)
            if written_iv and wr != "P8":
                ks = ks.transpose(written_iv)
            m.insert(0, ks)
        if top:
            for o, q, txt, show, ref in mv.tempi:
                if show and starts[b] <= o < starts[b + 1]:
                    mm = tempo.MetronomeMark(text=txt, number=round(q / ref),
                                             referent=duration.Duration(ref))
                    m.insert(o - starts[b], mm)
            for bb, lab in mv.marks:
                if bb == b + 1:
                    m.insert(0, expressions.RehearsalMark(str(lab)))
            for bb, beat, txt in mv.texts:
                if bb == b + 1:
                    te = expressions.TextExpression(txt)
                    te.placement = "above"
                    te.style.fontStyle = "italic"
                    m.insert(Fr(beat), te)
        blen = starts[b + 1] - starts[b]
        cur = starts[b]
        bar_evs = by_bar[b]
        if not bar_evs:
            r = note.Rest()
            r.duration = duration.Duration(blen)
            r.fullMeasure = True
            m.insert(0, r)
        else:
            for e in bar_evs:
                if e.off > cur:
                    r = note.Rest()
                    r.duration = duration.Duration(e.off - cur)
                    m.insert(cur - starts[b], r)
                if e.off < cur:
                    raise ValueError(f"наложение в партии {p}, такт {b+1}: {e}")
                n = m21_obj(e, p, written_iv)
                m.insert(e.off - starts[b], n)
                # указания смены инструмента у ударников
                chg = None
                if not e.is_rest and p in ("p2", "p3", "p4"):
                    new = [x for x in e.pitches if x not in seen_perc]
                    if new:
                        seen_perc.update(new)
                        chg = ", ".join(PERC_MAP[x][0] for x in new)
                if not e.is_rest and p == "p5":
                    cur = e.instr or "bells"
                    if cur != prev_instr:
                        chg = ("Колокольчики (звучат на 2 октавы выше)" if cur == "glock" else "Колокола")
                        prev_instr = cur
                if chg:
                    te = expressions.TextExpression(chg)
                    te.placement = "above"
                    m.insert(e.off - starts[b], te)
                if e.dyn and e.dyn in DYN_OK:
                    m.insert(e.off - starts[b], dynamics.Dynamic(e.dyn))
                if e.text:
                    te = expressions.TextExpression(e.text)
                    te.placement = "above"
                    te.style.fontStyle = "italic"
                    m.insert(e.off - starts[b], te)
                if not e.is_rest:
                    if e.slur_start:
                        slur_open = [n]
                    elif slur_open is not None:
                        slur_open.append(n)
                    if e.slur_stop and slur_open:
                        if len(slur_open) > 1:
                            spans.append(spanner.Slur(slur_open[0], slur_open[-1]))
                        slur_open = None
                    if wedge_open is not None and (e.dyn or e.wedge):
                        spans.append(wedge_open[0](wedge_open[1], n))
                        wedge_open = None
                    if e.wedge in ("cresc", "dim"):
                        wedge_open = (dynamics.Crescendo if e.wedge == "cresc"
                                      else dynamics.Diminuendo, n)
                    wedge_last = n
                cur = e.end
            if cur < starts[b + 1]:
                r = note.Rest()
                r.duration = duration.Duration(starts[b + 1] - cur)
                m.insert(cur - starts[b], r)
        part.append(m)
    if wedge_open is not None and wedge_last is not None and wedge_last is not wedge_open[1]:
        spans.append(wedge_open[0](wedge_open[1], wedge_last))
    for s in spans:
        part.insert(0, s)
    part.atSoundingPitch = False
    return part


def build_score(mv_list, title, subtitle=None, parts=None):
    """mv_list: [Movement]; несколько частей — подряд в одной партитуре."""
    sc = stream.Score()
    sc.metadata = metadata.Metadata()
    sc.metadata.title = title
    if subtitle:
        sc.metadata.movementName = subtitle
    sc.metadata.composer = "Сюита для русского народного оркестра"
    use = parts or ORDER
    built = {}
    for p in use:
        built[p] = stream.PartStaff() if p in ("gkr", "gkl") else stream.Part()
    bar_offset = 0
    for mi, mv in enumerate(mv_list):
        starts = mv.bar_starts()
        for i, p in enumerate(use):
            pt = build_part(mv, p, starts, top=(i == 0), bar_offset=bar_offset)
            if mi > 0:
                # заголовок части как системный текст в верхней партии
                ms = list(pt.getElementsByClass(stream.Measure))
                for x in ms[0].getElementsByClass(instrument.Instrument):
                    ms[0].remove(x)
                if i == 0:
                    te = expressions.TextExpression(f"{mv.number}. {mv.title} — «{mv.subtitle}»")
                    te.style.fontWeight = "bold"
                    te.placement = "above"
                    ms[0].insert(0, te)
            for x in pt.getElementsByClass(spanner.Spanner):
                built[p].insert(0, x)
            for m in pt.getElementsByClass(stream.Measure):
                built[p].append(m)
            built[p].id = p
            built[p].partName = INSTR[p][0]
            built[p].partAbbreviation = INSTR[p][1]
        bar_offset += mv.nbars
    for p in use:
        built[p].atSoundingPitch = False
        sc.insert(0, built[p])
    if "gkr" in use and "gkl" in use:
        sg = layout.StaffGroup([built["gkr"], built["gkl"]], name="Гусли клавишные",
                               abbreviation="Гк.", symbol="brace")
        sc.insert(0, sg)
    groups = [("winds", ["fl", "ob", "cl", "fg"]), ("domras", ["dp1", "dp2", "da", "db"]),
              ("balalaikas", ["bp", "bs", "ba", "bb", "bk"]), ("bayans", ["bn1", "bn2", "bn3", "bnb"]),
              ("perc", ["timp", "p2", "p3", "p4", "p5"])]
    for g, ps in groups:
        ps = [built[x] for x in ps if x in built]
        if len(ps) > 1:
            sc.insert(0, layout.StaffGroup(ps, symbol="bracket"))
    return sc


def write_score(mv_list, path, title, subtitle=None, parts=None):
    sc = build_score(mv_list, title, subtitle, parts)
    sc.write("musicxml", fp=path)
    return sc
