"""Техническая валидация нотного исходника (до экспорта)."""
from fractions import Fraction as Fr
from collections import defaultdict

from source.orchestration.instruments import INSTR, ORDER, GLOCK_SHIFT
from source.composition.notation import m21_to_midi, PERC


def seconds_map(mv):
    """Функция offset -> секунды по tempo map части."""
    tempi = sorted([(o, q) for o, q, *_ in mv.tempi])

    def sec(off):
        t, cur_o, cur_q = 0.0, Fr(0), tempi[0][1]
        for o, q in tempi:
            if o > off:
                break
            t += float(o - cur_o) * 60.0 / cur_q
            cur_o, cur_q = o, q
        return t + float(off - cur_o) * 60.0 / cur_q
    return sec


def validate(mv):
    errs, warns = [], []
    sec = seconds_map(mv)
    L = mv.length

    def where(off):
        b, r = mv.bar_of(off)
        return f"т.{b}" + (f"+{float(r):g}" if r else "")

    for p in mv.parts:
        if p not in INSTR:
            errs.append(f"неизвестная партия {p}")
            continue
        name, short, cl, wr, rng, ch, prog, nplay, group = INSTR[p]
        evs = sorted(mv.parts[p], key=lambda e: e.off)
        prev = None
        for e in evs:
            if e.dur <= 0:
                errs.append(f"{name}: нулевая длительность {where(e.off)}")
            if e.end > L:
                errs.append(f"{name}: событие за концом части {where(e.off)}")
            if prev is not None and e.off < prev.end:
                errs.append(f"{name}: наложение нот в одноголосной партии {where(e.off)}")
            prev = e
            if e.is_rest:
                continue
            if e.pitches[0] in PERC:
                if p not in ("p2", "p3", "p4"):
                    errs.append(f"{name}: ударный код вне партии ударных {where(e.off)}")
                if len(e.pitches) > 2 or (p == "p3" and "cy" in e.pitches and len(e.pitches) > 1):
                    errs.append(f"{name}: невозможное сочетание для одного исполнителя {where(e.off)}")
                continue
            midis = [m21_to_midi(x) for x in e.pitches]
            if p == "p5":
                if e.instr == "glock":
                    lo, hi = 79, 108
                    midis = [m + GLOCK_SHIFT for m in midis]
                else:
                    lo, hi = 60, 77
            else:
                lo, hi = rng
            for m in midis:
                if not lo <= m <= hi:
                    errs.append(f"{name}: вне диапазона ({m}; {lo}–{hi}) {where(e.off)}")
            if group == "winds" and len(midis) > 1:
                errs.append(f"{name}: аккорд у духового {where(e.off)}")
            if group == "domras" and len(midis) > 2:
                warns.append(f"{name}: трёхзвучие у домр (div.) {where(e.off)}")
            if group == "balalaikas" and len(midis) > 3:
                errs.append(f"{name}: >3 звуков у балалайки {where(e.off)}")
            if group == "balalaikas" and len(midis) > 1 and max(midis) - min(midis) > 14:
                warns.append(f"{name}: широкий аккорд {max(midis)-min(midis)} пт {where(e.off)}")
            if e.trem and group in ("winds", "bayans"):
                warns.append(f"{name}: тремоло у духового/баяна {where(e.off)}")
        # дыхание духовых: непрерывное звучание
        if group == "winds":
            start = None
            last_end = None
            brk = False
            for e in evs:
                if e.is_rest:
                    continue
                if last_end is None or e.off > last_end or brk:
                    start = e.off
                brk = e.slur_stop
                if sec(e.end) - sec(start) > 14.0:
                    warns.append(f"{name}: фраза без дыхания > 14 с (до {where(e.off)})")
                    start = e.end
                last_end = e.end
        # скорость
        notes = [e for e in evs if not e.is_rest]
        for a, b in zip(notes, notes[1:]):
            dt = sec(b.off) - sec(a.off)
            if 0 < dt < 0.055:
                warns.append(f"{name}: очень быстрая смена нот ({dt*1000:.0f} мс) {where(b.off)}")
    # литавры: число различных высот в окне 8 тактов (≤4 котла)
    tp = sorted([e for e in mv.parts.get("timp", []) if not e.is_rest], key=lambda e: e.off)
    for i, e in enumerate(tp):
        win = {x.pitches[0] for x in tp if e.off <= x.off < e.off + 32}
        if len(win) > 4:
            warns.append(f"Литавры: >4 высот в окне 8 тактов от {where(e.off)}: {sorted(win)}")
            break
    dur = sec(L)
    return errs, warns, dur


GZ_RETUNE_SEC = 6.0     # время на перестройку переключателя строя гуслей звончатых
SWITCH_SEC = {("sn", "cy"): 1.5, ("cy", "sn"): 1.5, ("sc", "cy"): 1.2, ("cy", "sc"): 1.2,
              ("tb", "tr"): 1.0, ("tr", "tb"): 1.0, ("tb", "wb"): 0.0, ("wb", "tb"): 0.0,
              ("wl", "tb"): 0.0, ("tb", "wl"): 0.0, ("tr", "wb"): 1.0, ("wb", "tr"): 1.0,
              ("bells", "glock"): 2.0, ("glock", "bells"): 2.0}


def validate_extra(mv):
    """Строй гуслей звончатых (диатонические, с переключателями) и смены ударных."""
    import re
    errs, warns = [], []
    sec = seconds_map(mv)

    def where(off):
        b, r = mv.bar_of(off)
        return f"т.{b}" + (f"+{float(r):g}" if r else "")
    last = {}   # буква -> (альтерация, время)
    for e in sorted(mv.parts.get("gz", []), key=lambda e: e.off):
        for p in e.pitches:
            m = re.fullmatch(r"([A-G])(##|--|#|-)?(-?\d)", p)
            letter, acc = m.group(1), m.group(2) or ""
            t = sec(e.off)
            if letter in last and last[letter][0] != acc and t - last[letter][1] < GZ_RETUNE_SEC:
                errs.append(f"Гусли звончатые: {letter}{last[letter][0]}→{letter}{acc} без времени на "
                            f"перестройку ({t - last[letter][1]:.1f} с) {where(e.off)}")
            last[letter] = (acc, t)
    for p in ("p3", "p4", "p5"):
        prev = None
        for e in sorted(mv.parts.get(p, []), key=lambda e: e.off):
            if e.is_rest:
                continue
            kinds = set(e.pitches) if p != "p5" else {e.instr or "bells"}
            if p == "p3":
                kinds = {"cy" if k == "cy" else ("sn" if k == "sn" else "sc") for k in kinds}
            if prev:
                pk, pend = prev
                for a in pk:
                    for b in kinds:
                        need = SWITCH_SEC.get((a, b), 0)
                        if need and sec(e.off) - sec(pend) < need:
                            errs.append(f"{p}: смена {a}→{b} за {sec(e.off)-sec(pend):.2f} с {where(e.off)}")
            prev = (kinds, e.end)
    return errs, warns
