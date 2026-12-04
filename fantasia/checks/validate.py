"""Фаза 7 (часть для CHECKPOINT 1): проверки партицеллы.
Запуск: python3 checks/validate.py [--particella]. Отчёт печатается и пишется в out/VALIDATION_particella.md."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'src'))
from form import build_score, TARGET, MODULES
from harmony import Chord
from model import PPQ, pname
import json

TOL = 0.10


def chord_at(sc, tick):
    cur = None
    for t, d, sym, key, b, bt in sc.chords:
        if t <= tick < t + d:
            cur = sym
    return Chord(cur) if cur else None


def strong_ticks(sc):
    for s in sc.sections:
        strong = (0,) if s.num == 3 else (0, 2)
        for bar in range(1, s.bars + 1):
            for b in strong:
                yield s, bar, b, s.t(bar, b)


def melodic_notes(sc):
    res = [n for n in sc.parts.get('Melody', [])]
    res += [n for n in sc.parts.get('Piano Solo', []) if 'mel' in n.tag]
    return res


def check_harmony(sc):
    mel = melodic_notes(sc)
    by_tag = {}
    for n in mel:
        by_tag.setdefault((n.tag, 'pno' if n in sc.parts.get('Piano Solo', []) else 'mel'), []).append(n)
    viol, ok_susp, total = [], 0, 0
    for s, bar, b, T in strong_ticks(sc):
        ch = chord_at(sc, T)
        if ch is None or ch.qual == 'unison':
            continue
        allowed = ch.allowed()
        for n in mel:
            if n.start <= T < n.start + n.dur:
                total += 1
                if n.pitch % 12 in allowed:
                    continue
                # задержание/опевание: нота кончается в пределах доли и уходит ступенью в звук аккорда
                end = n.start + n.dur
                nxt = [m for m in mel if m.tag == n.tag and end - 30 <= m.start <= end + 30 and m is not n]
                if end - T <= PPQ and nxt and any(abs(m.pitch - n.pitch) <= 2 and
                                                  (chord_at(sc, m.start) and m.pitch % 12 in chord_at(sc, m.start).allowed())
                                                  for m in nxt):
                    ok_susp += 1
                    continue
                viol.append(f'{s.key} т.{bar} доля {b + 1}: {pname(n.pitch)} над {ch.sym} [{n.tag}]')
    return total, ok_susp, viol


def sample(notes, ticks, top=True):
    res = []
    for t in ticks:
        ps = [n.pitch for n in notes if n.start <= t < n.start + n.dur]
        res.append((max(ps) if top else min(ps)) if ps else None)
    return res


def check_parallels(sc):
    mel = sc.parts.get('Melody', [])
    bass = sc.parts.get('Bass', [])
    ticks = sorted({n.start for n in mel} | {n.start for n in bass})
    m = sample(mel, ticks, True)
    b = sample(bass, ticks, False)
    viol = []
    for i in range(1, len(ticks)):
        if None in (m[i - 1], m[i], b[i - 1], b[i]):
            continue
        dm, db = m[i] - m[i - 1], b[i] - b[i - 1]
        if dm == 0 or db == 0 or (dm > 0) != (db > 0):
            continue
        i1, i2 = (m[i - 1] - b[i - 1]) % 12, (m[i] - b[i]) % 12
        if i1 == i2 and i1 in (0, 7):
            s = sc.section_at(ticks[i])
            bar, beat = s.bar_of(ticks[i])
            viol.append(f'{s.key} т.{bar} доля {beat + 1:g}: {"8" if i1 == 0 else "5"} '
                        f'{pname(m[i-1])}/{pname(b[i-1])} → {pname(m[i])}/{pname(b[i])}')
    return viol


def check_durations(sc):
    rows, bad = [], []
    total = sc.seconds(sc.end_tick)
    for s in sc.sections:
        a, e = sc.seconds(s.start_tick), sc.seconds(s.end_tick)
        d = e - a
        dev = (d - TARGET[s.key]) / TARGET[s.key]
        rows.append((s.key, a, d, TARGET[s.key], dev))
        if abs(dev) > TOL:
            bad.append(s.key)
    return total, rows, bad


def check_recognition(sc):
    """Узнаваемость: интервальная последовательность припева в V vs T1 (analysis/melody.json)."""
    src = [n for n in json.load(open(os.path.join(HERE, '..', 'analysis', 'melody.json')))['notes'] if 25 <= n['bar'] <= 32]
    ref = [src[i + 1]['pitch'] - src[i]['pitch'] for i in range(len(src) - 1)]
    V = sc.sec('V')
    res = {}
    for name, b0 in (('A♭', 9), ('A', 18)):
        t0, t1 = V.t(b0), V.t(b0 + 8)
        ns = sorted([n for n in sc.parts['Melody'] if t0 <= n.start < t1 and 'chorus' in n.tag], key=lambda n: (n.start, -n.pitch))
        top, seen = [], set()
        for n in ns:
            if n.start not in seen:
                seen.add(n.start); top.append(n.pitch)
        iv = [top[i + 1] - top[i] for i in range(len(top) - 1)]
        match = sum(1 for a, b in zip(iv, ref) if a == b) / len(ref)
        res[name] = match
    return res


def proportions(sc):
    total = sc.seconds(sc.end_tick)
    IV, V = sc.sec('IV'), sc.sec('V')
    return {
        'IV: начало темы «Луна» (т. 5)': sc.seconds(IV.t(5)) / total,
        'IV: 2-е проведение (т. 21)': sc.seconds(IV.t(21)) / total,
        'V: припев в A (т. 18)': sc.seconds(V.t(18)) / total,
        'V: обрыв B7♭9/D♯ (т. 26)': sc.seconds(V.t(26)) / total,
    }


def fmt(sec):
    m, s = divmod(int(round(sec)), 60)
    return f'{m}:{s:02d}'


def main():
    sc = build_score()
    L = ['# VALIDATION — партицелла (CHECKPOINT 1)', '']
    total, ok_s, hv = check_harmony(sc)
    L += [f'## Гармония (сильные доли)', f'Проверено нот мелодии на сильных долях: {total}; задержаний с разрешением: {ok_s}; нарушений: {len(hv)}']
    L += [f'- {v}' for v in hv] + ['']
    pv = check_parallels(sc)
    L += ['## Параллельные 5/8 мелодия–бас', f'Нарушений: {len(pv)}'] + [f'- {v}' for v in pv] + ['']
    tot, rows, bad = check_durations(sc)
    L += ['## Длительность', f'Итог: **{fmt(tot)}** (норма 7:30–9:00): {"OK" if 450 <= tot <= 540 else "ВНЕ НОРМЫ"}', '',
          '| Раздел | Начало | Длит., с | План, с | Откл. |', '|---|---|---|---|---|']
    L += [f'| {k} | {fmt(a)} | {d:.1f} | {t} | {dev * 100:+.1f} % |' for k, a, d, t, dev in rows]
    L += ['', f'Вне допуска ±10 %: {", ".join(bad) if bad else "нет"}', '']
    L += ['## Пропорции'] + [f'- {k}: {v:.3f}' for k, v in proportions(sc).items()] + ['']
    rec = check_recognition(sc)
    L += ['## Узнаваемость припева в V'] + [f'- припев в {k}: совпадение интервалов {v * 100:.0f} %' for k, v in rec.items()] + ['']
    L += ['## Тематическое единство']
    for m in MODULES:
        for cell, bars, what in m.MOTIFS:
            L.append(f'- **{m.KEY}** — {cell}, т. {bars}: {what}')
    txt = '\n'.join(L) + '\n'
    open(os.path.join(HERE, '..', 'out', 'VALIDATION_particella.md'), 'w').write(txt)
    print(txt)


if __name__ == '__main__':
    main()


# ===================== DAW-проверки (Фазы 4–7) =====================
def daw_report(orc, keys, path):
    from instruments import INSTR, WINDS
    sc = orc.sc
    L = [f'# VALIDATION — DAW, разделы {", ".join(keys)}', '']
    # 1. диапазоны
    bad = []
    for ins in INSTR:
        if ins.family == 'kit':
            continue
        for n in orc.tracks[ins.name]:
            if not ins.lo <= n.pitch <= ins.hi:
                bad.append(f'{ins.name}: {pname(n.pitch)}')
    L += ['## 1. Диапазоны', f'Нот вне диапазона: {len(bad)}'] + [f'- {b}' for b in bad[:30]] + ['']
    # 2. полифония (на старте каждой ноты)
    pol = []
    for ins in INSTR:
        if ins.family in ('kit', 'solo', 'pluck', 'rhythm') and ins.name not in ('Violin Solo', 'Bass Guitar'):
            continue
        ns = sorted(orc.tracks[ins.name], key=lambda n: n.start)
        worst = 0
        for n in ns:
            tt = n.start + 40          # игнорировать legato-перекрытия и гуманизацию
            k = len({m.pitch for m in ns if m.start <= tt and m.start + m.dur > tt})
            if k > ins.poly:
                worst = max(worst, k)
                s = sc.section_at(n.start); b, bt = s.bar_of(n.start)
                if len(pol) < 40:
                    pol.append(f'{ins.name}: {k} > {ins.poly} ({s.key} т.{b} доля {bt + 1:g})')
    L += ['## 2. Полифония (голосов ≤ исполнителей)', f'Нарушений: {len(pol)}'] + [f'- {p}' for p in pol] + ['']
    # 5. каналы
    pc = [(i.port, i.channel) for i in INSTR]
    L += ['## 5. Каналы', f'Уникальных пар порт/канал: {len(set(pc))} из {len(pc)} — {"OK" if len(set(pc)) == len(pc) else "КОНФЛИКТ"}', '']
    # 7. дыхание
    from expression import phrases
    br = []
    for ins in INSTR:
        if ins.name not in WINDS:
            continue
        for ph in phrases(orc.tracks[ins.name], gap=PPQ // 2):
            t0, t1 = ph[0].start, max(n.start + n.dur for n in ph)
            dur = sc.seconds(t1) - sc.seconds(t0)
            if dur > 8.0:
                s = sc.section_at(t0); b, _ = s.bar_of(t0)
                br.append(f'{ins.name}: фраза {dur:.1f} с ({s.key} т.{b})')
    L += ['## 7. Дыхание духовых (≤ 8 с без паузы ≥ 1/8)', f'Нарушений: {len(br)}'] + [f'- {b}' for b in br] + ['']
    # мелодия не тонет: малые секунды с ведущим голосом на сильных долях
    leads = []
    for ins in INSTR:
        for n in orc.tracks[ins.name]:
            if 'lead' in n.tag or (ins.name == 'Piano Solo' and 'mel' in n.tag):
                leads.append((ins.name, n))
    m2 = []
    for s, bar, b, T in strong_ticks(sc):
        if s.key not in keys:
            continue
        T = T + 30
        lp = [(nm, n.pitch) for nm, n in leads if n.start <= T < n.start + n.dur]
        if not lp:
            continue
        for ins in INSTR:
            if ins.family == 'kit':
                continue
            for n in orc.tracks[ins.name]:
                if n.start <= T < n.start + n.dur and 'lead' not in n.tag and 'mel' not in n.tag:
                    for nm, p in lp:
                        if abs(n.pitch - p) == 1:
                            m2.append(f'{s.key} т.{bar} доля {b + 1}: {ins.name} {pname(n.pitch)} против {nm} {pname(p)}')
    L += ['## Мелодия не тонет: малые секунды с ведущим голосом на сильных долях', f'Нарушений: {len(m2)}'] + [f'- {x}' for x in m2[:40]] + ['']
    # список треков
    L += ['## Треки', '', '| # | Трек | GM | Порт/кан. | Нот |', '|---|---|---|---|---|']
    for i, ins in enumerate(INSTR, 1):
        L.append(f'| {i} | {ins.name} | {ins.program} | {ins.port}/{ins.channel} | {len(orc.tracks[ins.name])} |')
    txt = '\n'.join(L) + '\n'
    open(path, 'w').write(txt)
    print(txt)
