"""Фазы 4–6: сборка DAW-файла. Запуск: python3 src/build_daw.py I II  ->  out/Fantasia_DAW_I-II.mid
Без аргументов — все разделы -> out/Fantasia_DAW.mid."""
import os, sys, copy
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, '..', 'checks'))
from form import build_score
from orchestrate import Orchestra, SECTIONS
from instruments import INSTR, WINDS
from expression import cc11_curve, humanize, legato, breathe
from smf import conductor, instrument_track, save
from model import PPQ

OUT = os.path.join(HERE, '..', 'out')
SUSTAINED = WINDS | {'Violin Solo', 'Violins I', 'Violins II', 'Violas', 'Cellos', 'Contrabasses', 'Strings Trem'}


def finish(orc):
    """Фаза 6 (для готовых разделов): legato, дыхание, гуманизация, CC7/CC10/CC11."""
    sc = orc.sc
    for k, ins in enumerate(INSTR):
        ns = orc.tracks[ins.name]
        if not ns:
            continue
        if ins.name in SUSTAINED:
            leads = [n for n in ns if 'lead' in n.tag or 'M5' in n.tag or 'answer' in n.tag]
            legato(leads, 15)
        if ins.name in WINDS:
            orc.tracks[ins.name] = ns = breathe(ns, sc, 8.0)
        humanize(ns, seed=1000 + k)
        if ins.family in ('ww', 'sax', 'brass', 'str', 'solo') and ins.name != 'Piano Solo':
            orc.cc(ins.name, cc11_curve(ns))
        else:
            orc.cc(ins.name, [(0, 11, 110)])


def write(orc, sections, path):
    sc = orc.sc
    end = max(sc.sec(k).end_tick for k in sections)
    cond = copy.copy(sc)
    cond.tempo = [x for x in sc.tempo if x[0] < end]
    cond.markers = [x for x in sc.markers if x[0] < end]
    cond.keysigs = [x for x in sc.keysigs if x[0] < end]
    cond.timesigs = [x for x in sc.timesigs if x[0] < end]
    cond.end_tick = end
    tracks = [conductor(cond, 'Sogno della luna lilla - DAW')]
    for ins in INSTR:
        tracks.append(instrument_track(ins.name, ins.program, ins.channel - 1, orc.tracks[ins.name],
                                       sorted(orc.ccs[ins.name]), port=ins.port, pan=ins.pan, volume=ins.vol))
    save(path, tracks)
    import gm16
    secs = [sc.sec(k) for k in sections]
    gpath = path.replace('Fantasia_DAW', 'Fantasia_GM16')
    rep = gm16.write(sc, orc.tracks, orc.ccs, secs, end, gpath, cond)
    print('written', gpath, '; конфликты программ:', rep or 'нет')


def main(keys):
    sc = build_score()
    orc = Orchestra(sc)
    for k in keys:
        SECTIONS[k](orc)
    finish(orc)
    name = 'Fantasia_DAW.mid' if len(keys) == 7 else f'Fantasia_DAW_{keys[0]}-{keys[-1]}.mid'
    path = os.path.join(OUT, name)
    write(orc, keys, path)
    print('written', path)
    import validate
    validate.daw_report(orc, keys, os.path.join(OUT, f'VALIDATION_DAW_{keys[0]}-{keys[-1]}.md'))
    return orc


if __name__ == '__main__':
    keys = sys.argv[1:] or list(SECTIONS)
    main(keys)
