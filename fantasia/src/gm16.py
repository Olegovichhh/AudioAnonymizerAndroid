"""PLAN §5.3: сведение 29 треков в 16 каналов одного порта (превью на любом GM-плеере)."""
from collections import defaultdict
from smf import conductor, instrument_track, save
from instruments import BY_NAME

# канал (0-based) -> треки; программа берётся по треку, на общих каналах — program change на границах разделов
MAP = {
    0: ['Piccolo', 'Flutes 1-2'],
    1: ['Oboes 1-2'], 2: ['Clarinets 1-2'], 3: ['Bassoons 1-2'],
    4: ['Alto Sax 1-2', 'Tenor Sax 1-2', 'Baritone Sax'],
    5: ['Horns 1-4'], 6: ['Trumpets 1-3'], 7: ['Trombones 1-3', 'Tuba'],
    8: ['Timpani'], 9: ['Drum Kit', 'Percussion'], 10: ['Harp'], 11: ['Piano Solo'],
    12: ['Celesta', 'Guitar (nylon)'],
    13: ['Vibraphone', 'Bass Guitar', 'Violin Solo', 'Strings Pizz', 'Strings Trem'],
    14: ['Violins I', 'Violins II'],
    15: ['Violas', 'Cellos', 'Contrabasses'],
}
# программа канала для «семейных» каналов (одна на весь канал)
FIXED = {0: 73, 4: 65, 7: 57, 9: 0, 14: 48, 15: 48}
NAMES = {0: 'Flutes+Picc', 4: 'Saxes', 7: 'Trombones+Tuba', 9: 'Drums+Perc', 12: 'Celesta/Guitar',
         13: 'Vib/BassGtr/VlnSolo/Pizz/Trem', 14: 'Violins', 15: 'Low strings'}


def build(sc, tracks, ccs, sections, end):
    """Каналы с несколькими «хозяевами»: program change перед первой нотой нового хозяина;
    если ноты прежнего ещё звучат — это конфликт (два разных тембра одновременно)."""
    out, report = [], []
    for ch, names in MAP.items():
        owned = sorted([(x.start, x.start + x.dur, n) for n in names for x in tracks[n]])
        notes = [x for n in names for x in tracks[n]]
        progs, prog0 = [], FIXED.get(ch)
        if ch not in FIXED and owned:
            cur, cur_end = owned[0][2], 0
            prog0 = BY_NAME[cur].program
            ends = {}
            for s0, e0, n in owned:
                if n != cur and BY_NAME[n].program != BY_NAME[cur].program:
                    if ends.get(cur, 0) > s0 + 30:
                        sec = sc.section_at(s0)
                        report.append(f'КОНФЛИКТ: канал {ch + 1}, {sec.key} т.{sec.bar_of(s0)[0]}: {cur} ещё звучит, входит {n}')
                    progs.append((max(ends.get(cur, 0), s0 - 60), BY_NAME[n].program))
                    cur = n
                ends[n] = max(ends.get(n, 0), e0)
        elif prog0 is None:
            prog0 = BY_NAME[names[0]].program
        cc = []
        for n in names:
            cc += [c for c in ccs[n] if c[1] in (11, 64)]
        if len([n for n in names if tracks[n]]) > 1:
            cc = [c for c in cc if c[1] == 64]          # общий канал: CC11 разных треков не смешиваем
        label = NAMES.get(ch, names[0])
        out.append(instrument_track(label, prog0, ch, notes, sorted(cc), pan=BY_NAME[names[0]].pan,
                                    volume=BY_NAME[names[0]].vol, programs=progs))
    return out, report


def write(sc, tracks, ccs, sections, end, path, cond):
    out, report = build(sc, tracks, ccs, sections, end)
    save(path, [conductor(cond, 'Sogno della luna lilla - GM16')] + out)
    return report
