"""Фаза 1: извлечение мелодии T1 и контрголоса T6 из source.mid.
Нумерация тактов — без такта отсчёта (такт файла − 1). Сетка 1/16."""
import json, os, sys
import mido

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, '..', 'source.mid')
NAMES = ['C', 'C#', 'D', 'Eb', 'E', 'F', 'F#', 'G', 'Ab', 'A', 'Bb', 'B']
def pname(p): return NAMES[p % 12] + str(p // 12 - 1)

def raw_notes(mf, ti):
    tk, on, out = 0, {}, []
    for x in mf.tracks[ti]:
        tk += x.time
        if x.type == 'note_on' and x.velocity > 0:
            on[(x.channel, x.note)] = (tk, x.velocity)
        elif x.type in ('note_off', 'note_on') and (x.channel, x.note) in on:
            s, v = on.pop((x.channel, x.note))
            out.append((s, tk - s, x.note, v))
    return sorted(out)

def quantize(mf, ti, legato=True, sixteenth=None):
    ppq = mf.ticks_per_beat
    six = ppq // 4
    count_in = ppq * 4          # такт отсчёта
    notes = []
    for s, d, p, v in raw_notes(mf, ti):
        q = round((s - count_in) / six)          # в 1/16 от начала т.1
        dq = max(1, round(d / six))
        notes.append([q, dq, p, v])
    notes.sort()
    if legato:
        for i in range(len(notes) - 1):
            q, dq, p, v = notes[i]
            nxt = notes[i + 1][0]
            if nxt > q and 0 <= nxt - (q + dq) < 2:   # пауза < 1/8
                notes[i][1] = nxt - q
    res = []
    for q, dq, p, v in notes:
        res.append({'bar': q // 16 + 1, 'pos16': q % 16, 'dur16': dq,
                    'pitch': p, 'name': pname(p), 'vel': v})
    return res

def main():
    mf = mido.MidiFile(SRC)
    mel = quantize(mf, 1)
    cnt = quantize(mf, 6, legato=False)
    json.dump({'source': 'T1 (ch0) vocal melody', 'grid': '1/16', 'bar_numbering': 'без такта отсчёта',
               'notes': mel}, open(os.path.join(HERE, 'melody.json'), 'w'), ensure_ascii=False, indent=1)
    json.dump({'source': 'T6 (ch6) strings counterline', 'grid': '1/16', 'notes': cnt},
              open(os.path.join(HERE, 'counterline.json'), 'w'), ensure_ascii=False, indent=1)
    # краткий дамп по тактам
    by = {}
    for n in mel:
        by.setdefault(n['bar'], []).append(f"{n['pos16']}:{n['name']}/{n['dur16']}")
    for b in sorted(by):
        print(b, ' '.join(by[b]))
    print('T1 notes', len(mel), 'range', pname(min(n['pitch'] for n in mel)), pname(max(n['pitch'] for n in mel)))

if __name__ == '__main__':
    main()
