"""Модель данных: ноты, треки, партитура, таймлайн с разными размерами."""
from dataclasses import dataclass, field

PPQ = 480
DYN = dict(ppp=22, pp=30, p=45, mp=60, mf=75, f=92, ff=108, fff=120)
NAMES = ['C', 'C#', 'D', 'Eb', 'E', 'F', 'F#', 'G', 'Ab', 'A', 'Bb', 'B']
_PC = {'C': 0, 'D': 2, 'E': 4, 'F': 5, 'G': 7, 'A': 9, 'B': 11}


def pname(p):
    return NAMES[p % 12] + str(p // 12 - 1)


def pc_of(name):
    """'C#', 'Db', 'Bbb', 'E#' -> pitch class"""
    pc = _PC[name[0].upper()]
    for ch in name[1:]:
        if ch in '#♯':
            pc += 1
        elif ch in 'b♭':
            pc -= 1
    return pc % 12


def P(s):
    """'C#5' -> 73; 'Bb3' -> 58. Октава по научной нотации (C4 = 60)."""
    i = 1
    while i < len(s) and s[i] in '#b♯♭':
        i += 1
    letter, acc, octv = s[0], s[1:i], int(s[i:])
    semis = _PC[letter.upper()] + sum(1 if c in '#♯' else -1 for c in acc)
    return 12 * (octv + 1) + semis


@dataclass
class Note:
    start: int
    dur: int
    pitch: int
    vel: int
    tag: str = ''          # служебная метка (мотив, роль)


@dataclass
class Track:
    name: str
    program: int
    port: int
    channel: int
    notes: list = field(default_factory=list)
    ccs: list = field(default_factory=list)       # (tick, cc, value)
    programs: list = field(default_factory=list)  # (tick, program) — смены программ


@dataclass
class Section:
    key: str          # код раздела: I, II, III, CAD, IV, V, VI
    marker: str
    bars: int
    num: int          # числитель размера
    den: int
    keysig: str
    start_tick: int = 0
    first_bar: int = 1   # глобальный номер первого такта

    @property
    def bar_ticks(self):
        return self.num * PPQ * 4 // self.den

    @property
    def beats(self):   # длина такта в четвертях
        return self.num * 4 / self.den

    @property
    def end_tick(self):
        return self.start_tick + self.bars * self.bar_ticks

    def t(self, bar, beat=0.0):
        """Такт раздела (с 1) и доля в четвертях от начала такта (с 0) -> тик."""
        return self.start_tick + int(round(((bar - 1) * self.beats + beat) * PPQ))

    def bar_of(self, tick):
        rel = tick - self.start_tick
        b = rel // self.bar_ticks
        return b + 1, (rel - b * self.bar_ticks) / PPQ


class Score:
    def __init__(self, sections):
        self.sections = sections
        tk, gb = 0, 1
        for s in sections:
            s.start_tick, s.first_bar = tk, gb
            tk = s.end_tick
            gb += s.bars
        self.end_tick = tk
        self.tempo = []      # (tick, bpm четвертями)
        self.markers = []    # (tick, text)
        self.timesigs = [(s.start_tick, s.num, s.den) for s in sections]
        self.keysigs = []    # (tick, key)
        self.parts = {}      # имя -> list[Note]
        self.ccs = {}        # имя -> list[(tick, cc, val)]
        self.chords = []     # (tick, dur, symbol, section_key, bar, beat)

    def sec(self, key):
        return next(s for s in self.sections if s.key == key)

    def section_at(self, tick):
        for s in self.sections:
            if s.start_tick <= tick < s.end_tick:
                return s
        return self.sections[-1]

    def add(self, part, notes):
        self.parts.setdefault(part, []).extend(notes)

    def add_cc(self, part, items):
        self.ccs.setdefault(part, []).extend(items)

    # --- время ---
    def tempo_at(self, tick):
        bpm = self.tempo[0][1]
        for t, b in self.tempo:
            if t <= tick:
                bpm = b
            else:
                break
        return bpm

    def seconds(self, tick):
        tm = sorted(self.tempo)
        sec, last_t, last_b = 0.0, 0, tm[0][1]
        for t, b in tm:
            if t >= tick:
                break
            sec += (t - last_t) / PPQ * 60.0 / last_b
            last_t, last_b = t, b
        sec += (tick - last_t) / PPQ * 60.0 / last_b
        return sec
