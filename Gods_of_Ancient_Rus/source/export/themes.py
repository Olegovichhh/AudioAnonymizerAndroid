"""Тематические эскизы и эскиз синтеза — вырезки из единого нотного исходника."""
import copy
from fractions import Fraction as Fr

from source.composition.notation import Movement


def excerpt(mv, b0, b1, mapping, title=None):
    """Такты b0..b1 части mv; mapping: {партия-источник: партия-назначение}."""
    ex = Movement(mv.number, title or mv.title, mv.subtitle)
    ex.bar_ts = mv.bar_ts[b0 - 1:b1]
    a, z = mv.at(b0), mv.at(b1 + 1)
    tq = sorted(mv.tempi, key=lambda t: t[0])
    first = [t for t in tq if t[0] <= a][-1]
    ex.tempi = [(Fr(0), first[1], first[2] or "", True, first[4])]
    ex.tempi += [(o - a, q, tx, sh, rf) for o, q, tx, sh, rf in tq if a < o < z]
    k = [x for x in mv.keys if x[0] <= b0][-1]
    ex.keys = [(1, k[1], k[2])]
    ex.texts = [(1, 0, f"{mv.number}. {mv.title}, т. {b0}–{b1}")]
    for src, dst in mapping.items():
        out = []
        for e in mv.parts.get(src, []):
            if a <= e.off < z:
                ne = copy.copy(e)
                ne.arts = set(e.arts)
                ne.off = e.off - a
                ne.dur = min(e.dur, z - e.off)
                out.append(ne)
        ex.parts.setdefault(dst, []).extend(out)
    return ex


def theme_sets(m):
    """m: dict номер части -> Movement. Возвращает {имя файла: [(Movement, [партии])]}."""
    return {
        "dazhbog": [excerpt(m[1], 13, 21, {"dp1": "mel", "bb": "bas"}, "Дажьбог — главная тема"),
                    excerpt(m[1], 38, 49, {"ob": "mel", "db": "bas"}, "Дажьбог — побочная тема")],
        "stribog": [excerpt(m[2], 11, 17, {"dp1": "mel", "db": "bas"}, "Стрибог — тема вихря"),
                    excerpt(m[2], 35, 42, {"bp": "mel", "db": "bas"}, "Стрибог — эпизод B")],
        "mokosh": [excerpt(m[3], 5, 13, {"da": "mel", "bnb": "bas"}, "Мокошь — тема"),
                   excerpt(m[3], 31, 34, {"gkr": "mel", "fg": "bas"}, "Мокошь — плач (средний раздел)")],
        "veles": [excerpt(m[4], 1, 5, {"bnb": "bas"}, "Велес — басовая тема пассакалии"),
                  excerpt(m[4], 16, 20, {"da": "mel", "bnb": "bas"}, "Велес — Var. 3: тема Мокоши как контрапункт")],
        "perun": [excerpt(m[5], 15, 24, {"ob": "mel", "bb": "bas"}, "Перун — главная тема"),
                  excerpt(m[5], 43, 51, {"da": "mel", "bb": "bas"}, "Перун — побочная (преображённая тема Дажьбога)")],
    }


SYNTH_PARTS = ["fl", "ob", "cl", "da", "dp1", "bb", "bk"]
