"""Запись SMF format 1 через mido (PPQ 480): conductor-трек + треки инструментов."""
import mido
from model import PPQ


def _abs_to_delta(events):
    events.sort(key=lambda e: (e[0], e[1]))
    out, last = [], 0
    for t, _, msg in events:
        msg.time = t - last
        last = t
        out.append(msg)
    return out


def conductor(sc, title):
    ev = [(0, 0, mido.MetaMessage('track_name', name=title, time=0))]
    for t, bpm in sc.tempo:
        ev.append((t, 1, mido.MetaMessage('set_tempo', tempo=int(round(60_000_000 / bpm)), time=0)))
    for t, n, d in sc.timesigs:
        ev.append((t, 1, mido.MetaMessage('time_signature', numerator=n, denominator=d, time=0)))
    for t, k in sc.keysigs:
        ev.append((t, 1, mido.MetaMessage('key_signature', key=k, time=0)))
    for t, txt in sc.markers:
        ev.append((t, 2, mido.MetaMessage('marker', text=txt, time=0)))
    ev.append((sc.end_tick + PPQ, 9, mido.MetaMessage('end_of_track', time=0)))
    tr = mido.MidiTrack(_abs_to_delta(ev))
    return tr


def fix_overlaps(notes):
    """На одном канале одинаковая высота не должна перекрываться: укоротить предыдущую ноту."""
    by = {}
    for n in sorted(notes, key=lambda n: (n.pitch, n.start)):
        by.setdefault(n.pitch, []).append(n)
    res = []
    for p, lst in by.items():
        for i, n in enumerate(lst):
            if i + 1 < len(lst) and n.start + n.dur > lst[i + 1].start - 1:
                n.dur = max(10, lst[i + 1].start - n.start - 1)
            if i + 1 < len(lst) and lst[i + 1].start == n.start:
                continue           # дубликат
            res.append(n)
    return res


def instrument_track(name, program, channel, notes, ccs=(), port=None, pan=None, volume=None, programs=()):
    ev = [(0, 0, mido.MetaMessage('track_name', name=name, time=0))]
    if port is not None:
        ev.append((0, 0, mido.MetaMessage('midi_port', port=port, time=0)))
    if program is not None:
        ev.append((0, 1, mido.Message('program_change', channel=channel, program=program, time=0)))
    if volume is not None:
        ev.append((0, 2, mido.Message('control_change', channel=channel, control=7, value=volume, time=0)))
    if pan is not None:
        ev.append((0, 2, mido.Message('control_change', channel=channel, control=10, value=max(0, min(127, 64 + pan)), time=0)))
    for t, prg in programs:
        ev.append((t, 3, mido.Message('program_change', channel=channel, program=prg, time=0)))
    for t, cc, v in ccs:
        ev.append((max(0, t), 4, mido.Message('control_change', channel=channel, control=cc, value=int(v), time=0)))
    for n in fix_overlaps(list(notes)):
        v = max(1, min(127, int(n.vel)))
        ev.append((n.start, 6, mido.Message('note_on', channel=channel, note=n.pitch, velocity=v, time=0)))
        ev.append((n.start + n.dur, 5, mido.Message('note_off', channel=channel, note=n.pitch, velocity=0, time=0)))
    end = max([e[0] for e in ev] + [0])
    ev.append((end, 9, mido.MetaMessage('end_of_track', time=0)))
    return mido.MidiTrack(_abs_to_delta(ev))


def save(path, tracks):
    mf = mido.MidiFile(type=1, ticks_per_beat=PPQ)
    mf.tracks.extend(tracks)
    mf.save(path)
