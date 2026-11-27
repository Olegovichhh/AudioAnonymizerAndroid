"""
Компактная текстовая нотация произведения и модель музыкальных событий.

Это основной музыкальный исходник: все ноты сюиты записаны вручную в
LilyPond-подобном синтаксисе в файлах m1_*.py … m5_*.py. Код лишь
разбирает запись, проверяет такты и раскладывает удвоения по партиям.

Синтаксис (абсолютная высота, как в LilyPond):
  c' = до первой октавы (C4); c = C3; c, = C2; c'' = C5
  альтерации: is (диез), es (бемоль), isis, eses; ми-бемоль = ees, ля-бемоль = aes
  длительность: 1 2 4 8 16 32 (+ точки); если не указана — берётся предыдущая
  r — пауза; <d' fis' a'>4 — аккорд; q — повтор предыдущего аккорда/ноты
  ~ лига-связка;  : тремоло (домры/балалайки) или дробь (ударные)
  -. стаккато  -> акцент  -- тенуто  -^ маркато
  ( ) фразировочная лига
  \\ppp … \\fff \\sfz \\sf \\fp  — динамика;  \\< \\> \\! — вилки
  ^"текст" — исполнительское указание (подчёркивание = пробел)
  \\3{ … } — триоль;  | — проверка границы такта (ошибка, если не совпала)
Ударные без высоты: bd (б. барабан) tt (тамтам) sn (м. барабан)
  cy (тарелки парные) sc (тарелка подвесная) tb (бубен) tr (треугольник)
  wb / wl (деревянная коробочка высокая / низкая)
"""
import re
from fractions import Fraction as Fr
from dataclasses import dataclass, field
from typing import List, Optional

PERC = {"bd", "tt", "sn", "cy", "sc", "tb", "tr", "wb", "wl"}
DYNS = ["pppp", "ppp", "pp", "p", "mp", "mf", "f", "ff", "fff", "sfz", "sf", "fp", "sfp"]
STEPS = {"c": 0, "d": 2, "e": 4, "f": 5, "g": 7, "a": 9, "b": 11}
ACC = {"": 0, "is": 1, "es": -1, "isis": 2, "eses": -2}
ACC_M21 = {0: "", 1: "#", -1: "-", 2: "##", -2: "--"}


@dataclass
class Event:
    off: Fr
    dur: Fr
    pitches: List[str]            # music21-имена: 'F#5'; для ударных — коды
    tie_start: bool = False
    tie_stop: bool = False
    arts: set = field(default_factory=set)
    dyn: Optional[str] = None
    trem: bool = False
    slur_start: bool = False
    slur_stop: bool = False
    text: Optional[str] = None
    wedge: Optional[str] = None   # 'cresc' | 'dim' | 'stop'
    tuplet: bool = False
    fermata: bool = False
    instr: Optional[str] = None   # смена инструмента внутри партии ударных

    @property
    def is_rest(self):
        return not self.pitches

    @property
    def end(self):
        return self.off + self.dur


def lily_to_m21(tok):
    m = re.fullmatch(r"([a-g])(isis|eses|is|es)?([',]*)", tok)
    if not m:
        raise ValueError(f"неизвестная высота: {tok}")
    step, acc, octs = m.group(1), m.group(2) or "", m.group(3)
    octv = 3 + octs.count("'") - octs.count(",")
    return f"{step.upper()}{ACC_M21[ACC[acc]]}{octv}"


def m21_to_midi(name):
    m = re.fullmatch(r"([A-G])(##|--|#|-)?(-?\d)", name)
    step, acc, o = m.group(1), m.group(2) or "", int(m.group(3))
    a = {"": 0, "#": 1, "-": -1, "##": 2, "--": -2}[acc]
    return 12 * (o + 1) + STEPS[step.lower()] + a


def transpose_name(name, semis):
    """Октавная транспозиция без изменения написания; иные — через music21."""
    if semis % 12 == 0:
        m = re.fullmatch(r"([A-G](?:##|--|#|-)?)(-?\d)", name)
        return f"{m.group(1)}{int(m.group(2)) + semis // 12}"
    raise ValueError("неоктавная транспозиция: используйте transpose_interval")


def transpose_interval(name, interval):
    from music21 import pitch
    p = pitch.Pitch(name).transpose(interval)
    return p.nameWithOctave


class ParseError(Exception):
    pass


class Movement:
    """Часть сюиты: метрическая карта, темпы, знаки и партии."""

    def __init__(self, number, title, subtitle, key_fifths=0, mode="major"):
        self.number = number
        self.title = title
        self.subtitle = subtitle
        self.bar_ts = []          # [(num, den)] по тактам, индекс 0 = такт 1
        self.parts = {}           # имя партии -> [Event]
        self.tempi = []           # (offset, qpm, text|None, show(bool), referent)
        self.keys = []            # (bar, fifths, mode)
        self.marks = []           # (bar, label)
        self.texts = []           # (bar, beat_ql, text) — системный текст
        self.key_fifths = key_fifths
        self.keys.append((1, key_fifths, mode))
        self.dyn_state = {}

    # --- метрика -------------------------------------------------------
    def meter(self, ts, count=1):
        n, d = map(int, ts.split("/"))
        self.bar_ts += [(n, d)] * count

    def bar_len(self, bar):
        n, d = self.bar_ts[bar - 1]
        return Fr(4 * n, d)

    def at(self, bar, beat=0):
        """Смещение начала такта `bar` (+ beat в четвертях)."""
        if bar - 1 > len(self.bar_ts):
            raise ParseError(f"такт {bar} вне метрической карты ({len(self.bar_ts)})")
        return sum((Fr(4 * n, d) for n, d in self.bar_ts[: bar - 1]), Fr(0)) + Fr(beat)

    @property
    def nbars(self):
        return len(self.bar_ts)

    @property
    def length(self):
        return self.at(self.nbars + 1) if self.bar_ts else Fr(0)

    def bar_starts(self):
        out, o = [], Fr(0)
        for n, d in self.bar_ts:
            out.append(o)
            o += Fr(4 * n, d)
        out.append(o)
        return out

    def bar_of(self, off):
        starts = self.bar_starts()
        for i in range(len(starts) - 1):
            if starts[i] <= off < starts[i + 1]:
                return i + 1, off - starts[i]
        return len(starts), off - starts[-1]

    # --- темп, знаки ---------------------------------------------------
    def tempo(self, bar, qpm, text=None, beat=0, show=True, referent=1.0):
        self.tempi.append((self.at(bar, beat), float(qpm), text, show, referent))

    def ramp(self, bar_from, bar_to, q_from, q_to, text=None, beat_to=0):
        """Постепенное изменение темпа (rit./accel.) по долям-четвертям."""
        a, b = self.at(bar_from), self.at(bar_to, beat_to)
        if text:
            self.texts.append((bar_from, 0, text))
        n = int((b - a) / Fr(1, 2))
        for i in range(n):
            q = q_from + (q_to - q_from) * (i + 1) / n
            self.tempi.append((a + Fr(i, 2), float(q), None, False, 1.0))

    def key(self, bar, fifths, mode="major"):
        self.keys.append((bar, fifths, mode))

    def mark(self, bar, label):
        self.marks.append((bar, label))

    def text(self, bar, text, beat=0):
        self.texts.append((bar, beat, text))

    # --- запись нот ----------------------------------------------------
    def put(self, parts, bar, src, beat=0, oct=0, interval=None, trem=None,
            dyn=None, arts_add=None, strip_dyn=False, instr=None, text=None):
        """Записать строку `src` в одну или несколько партий.

        oct — октавный сдвиг (для удвоений), interval — тональная
        транспозиция (music21 Interval), trem — True/False: принудительно
        включить/снять тремоло у нот >= четверти; dyn — заменить первую
        динамику. Возвращает смещение конца.
        """
        if isinstance(parts, str):
            parts = parts.split()
        evs, end = self.parse(src, self.at(bar, beat), bar)
        for p in parts:
            lst = self.parts.setdefault(p, [])
            first = True
            for e in evs:
                ne = Event(**{k: (set(v) if isinstance(v, set) else (list(v) if isinstance(v, list) else v))
                              for k, v in e.__dict__.items()})
                if oct and ne.pitches and ne.pitches[0] not in PERC:
                    ne.pitches = [transpose_name(x, 12 * oct) for x in ne.pitches]
                if interval and ne.pitches:
                    ne.pitches = [transpose_interval(x, interval) for x in ne.pitches]
                if trem is True and ne.pitches and ne.dur >= 1 and not ne.arts & {"stacc"}:
                    ne.trem = True
                elif trem is False:
                    ne.trem = False
                if strip_dyn:
                    ne.dyn = None
                    ne.wedge = None
                if dyn and first and not ne.is_rest:
                    ne.dyn = dyn
                    first = False
                if arts_add and ne.pitches:
                    ne.arts |= set(arts_add)
                if instr:
                    ne.instr = instr
                lst.append(ne)
            if text:
                for ne in lst[-len(evs):]:
                    if not ne.is_rest:
                        ne.text = (ne.text + "; " if ne.text else "") + text
                        break
        return end

    def parse(self, src, start, bar0=None):
        s = re.sub(r"(?<![\\-])<([^<>\\]*)>", lambda m: "<" + m.group(1).replace(" ", "§") + ">", src)
        s = s.replace("\\3{", " \\3{ ").replace("}", " } ")
        toks = s.split()
        off = Fr(start)
        dur = Fr(1)
        last = None
        evs = []
        tup = False
        pend_text = None
        tok_re = re.compile(
            r"(?P<p><[^>]*>|(?:bd|tt|sn|cy|sc|tb|tr|wb|wl)(?![a-z])|[a-g](?:isis|eses|is|es)?[',]*|r|s|q)"
            r"(?P<d>(?:64|32|16|8|4|2|1)\.*)?(?P<m>.*)$")
        for t in toks:
            if t == "|":
                starts = self.bar_starts()
                if off not in starts:
                    b, r = self.bar_of(off)
                    raise ParseError(
                        f"[{self.title}] проверка такта: позиция {float(off)} (такт {b}+{float(r)}) "
                        f"не на границе; строка начата в такте {bar0}: …{src[:60]}")
                continue
            if t == "\\3{":
                tup = True
                continue
            if t == "}":
                tup = False
                continue
            if t.startswith("^\""):
                pend_text = t[2:-1].replace("_", " ")
                continue
            m = tok_re.match(t)
            if not m:
                raise ParseError(f"[{self.title}] неразобранный токен '{t}' (такт {bar0})")
            ptxt, dtxt, mods = m.group("p"), m.group("d"), m.group("m")
            if dtxt:
                base = Fr(4, int(dtxt.rstrip(".")))
                dots = dtxt.count(".")
                dur = base * (2 - Fr(1, 2 ** dots))
            d = dur * Fr(2, 3) if tup else dur
            if ptxt == "s":
                off += d
                continue
            if ptxt == "r":
                pitches = []
            elif ptxt == "q":
                pitches = list(last or [])
            elif ptxt.startswith("<"):
                inner = ptxt[1:-1].split("§")
                pitches = [x if x in PERC else lily_to_m21(x) for x in inner if x]
            elif ptxt in PERC:
                pitches = [ptxt]
            else:
                pitches = [lily_to_m21(ptxt)]
            if pitches:
                last = pitches
            e = Event(off, d, pitches, tuplet=tup)
            # модификаторы
            i = 0
            while i < len(mods):
                c = mods[i:]
                if c.startswith("~"):
                    e.tie_start = True; i += 1
                elif c.startswith(":"):
                    e.trem = True; i += 1
                elif c.startswith("-."):
                    e.arts.add("stacc"); i += 2
                elif c.startswith("->"):
                    e.arts.add("acc"); i += 2
                elif c.startswith("--"):
                    e.arts.add("ten"); i += 2
                elif c.startswith("-^"):
                    e.arts.add("marc"); i += 2
                elif c.startswith("("):
                    e.slur_start = True; i += 1
                elif c.startswith(")"):
                    e.slur_stop = True; i += 1
                elif c.startswith("\\<"):
                    e.wedge = "cresc"; i += 2
                elif c.startswith("\\>"):
                    e.wedge = "dim"; i += 2
                elif c.startswith("\\!"):
                    e.wedge = "stop"; i += 2
                elif c.startswith("\\fermata"):
                    e.fermata = True; i += 8
                elif c.startswith("\\"):
                    for dn in sorted(DYNS, key=len, reverse=True):
                        if c[1:].startswith(dn):
                            e.dyn = dn; i += 1 + len(dn); break
                    else:
                        raise ParseError(f"неизвестный модификатор {c} в '{t}'")
                elif c.startswith("^\""):
                    j = c.index("\"", 2)
                    e.text = c[2:j].replace("_", " "); i += j + 1
                else:
                    raise ParseError(f"[{self.title}] неизвестный модификатор '{c}' в '{t}' (такт {bar0})")
            if pend_text:
                e.text = pend_text
                pend_text = None
            evs.append(e)
            off += d
        # связки: отметить tie_stop у следующих
        for a, b in zip(evs, evs[1:]):
            if a.tie_start and b.pitches == a.pitches:
                b.tie_stop = True
        return evs, off

    def rest_to(self, parts, bar):
        pass


def dur_str(ql):
    return str(Fr(ql))
