#!/usr/bin/env python3
"""Hand transcription of sources/lepestok.pdf, bars 1-8 and 25-44 (printed numbering;
the empty bar before printed bar 1 is excluded). Read visually from 300/400 dpi renders
with a pitch-grid overlay (no OCR, no PDF text layer). Key: 6 flats (Bb Eb Ab Db Gb Cb),
4/4, treble (RH) + bass (LH). Spelling below is written-pitch with key signature applied;
'Cn' = C natural (printed natural sign, valid to the end of the bar).

Format per bar: list of (onset_beat_0based, duration_beats, [pitches]).
"""
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from lib import P, ROOT

def ev(on, dur, *names):
    return (on, dur, [P(x.replace('Cn', 'C')) for x in names])

E8 = lambda *ps: [ev(i * 0.5, 0.5, p) for i, p in enumerate(ps)]  # eight eighths

# --- LH patterns (eighth-note arpeggios), verified bar by bar
LH_Ebm = E8('Eb2', 'Bb2', 'Eb3', 'Gb3', 'Bb3', 'Gb3', 'Eb3', 'Gb3')
LH_Ab = E8('Ab1', 'Eb2', 'Ab2', 'Eb3', 'Ab3', 'Eb3', 'Cn3', 'Eb3')   # Ab1 = 3 ledger lines (400 dpi check)
LH_Cb = E8('Cb2', 'Gb2', 'Cb3', 'Eb3', 'Cb4', 'Gb3', 'Eb3', 'Cb3')
LH_Bb = E8('Bb1', 'F2', 'Bb2', 'F2', 'Bb1', 'F2', 'Bb2', 'F2')
LH_Db = E8('Db2', 'Ab2', 'Db3', 'F3', 'Ab3', 'F3', 'Db3', 'F3')
LH_Bbm = E8('Bb1', 'F2', 'Bb2', 'F3', 'Bb3', 'F3', 'Db3', 'F3')
LH_Cb35 = E8('Cb2', 'Gb2', 'Cb3', 'Eb3', 'Cb4', 'Gb3')[:6] + [
    ev(3.0, 0.25, 'Cb4'), ev(3.25, 0.25, 'Gb3'), ev(3.5, 0.25, 'Eb3'), ev(3.75, 0.25, 'Cb3')]
LH_BbOct = [ev(0, 1, 'Bb1', 'Bb2')]                      # quarter + rests (bars 36, 40)
LH_BbQQ = [ev(0, 1, 'Bb1', 'Bb2'), ev(1, 1, 'Bb1', 'Bb2')]  # bar 26
LH_CbOct8 = [ev(i * 0.5, 0.5, 'Cb2', 'Cb3') for i in range(8)]  # bar 25

# --- RH (melody in octaves from bar 25; single line in 1-8)
O = lambda on, dur, a, b: ev(on, dur, a, b)
RH_P = [O(0.5, .5, 'Bb3', 'Bb4'), O(1, .5, 'Bb3', 'Bb4'), O(1.5, .25, 'Bb3', 'Bb4'), O(1.75, .25, 'Ab4', 'Ab5'),
        O(2.5, .5, 'Gb4', 'Gb5'), O(3, .5, 'F4', 'F5'), O(3.5, .5, 'Eb4', 'Eb5')]
RH_Q = [O(0, 1, 'Gb4', 'Gb5'), O(1, .5, 'F4', 'F5'), O(1.5, .5, 'Eb4', 'Eb5'), O(2, .5, 'F4', 'F5'),
        O(2.5, .5, 'Gb4', 'Gb5')]
RH_R = [O(0.5, .5, 'F4', 'F5'), O(1, .5, 'F4', 'F5'), O(1.5, .25, 'Eb4', 'Eb5'), O(1.75, .25, 'F4', 'F5'),
        O(2.5, .5, 'Eb4', 'Eb5'), O(3, .5, 'F4', 'F5'), O(3.5, .5, 'Eb4', 'Eb5')]
T3 = 1 / 3

BARS = {
    1: (E8('Gb4', 'Eb4', 'Gb4', 'Eb4', 'F4', 'Eb4', 'F4', 'Eb4'), LH_Ebm, 'Ebm'),
    2: ([ev(1, .5, 'Ab4'), ev(1.5, .5, 'Gb4'), ev(2, 1, 'Bb4'), ev(3, .5, 'Ab4'), ev(3.5, .5, 'Gb4')], LH_Ab, 'Ab'),
    3: (E8('Gb4', 'Eb4', 'Gb4', 'Eb4', 'F4', 'Eb4', 'F4')[:7] + [ev(3.5, 1.5, 'Eb4')], LH_Ebm, 'Ebm'),  # last Eb4 tied into bar 4 (quarter)
    4: ([ev(1, .5, 'Ab4'), ev(1.5, .5, 'Gb4'), ev(2, 1, 'Bb4'), ev(3, .5, 'Ab4'), ev(3.5, .5, 'Gb4')], LH_Ab, 'Ab'),
    5: (E8('Gb5', 'Eb5', 'Gb5', 'Eb5', 'F5', 'Eb5', 'F5', 'Eb5'), LH_Ebm, 'Ebm'),
    6: ([ev(1, .5, 'Ab5'), ev(1.5, .5, 'Gb5'), ev(2, 1, 'Bb5'), ev(3, .5, 'Ab5'), ev(3.5, .5, 'Gb5')], LH_Ab, 'Ab'),
    7: (E8('Gb5', 'Eb5', 'Gb5', 'Eb5', 'F5', 'Eb5', 'F5', 'Eb5'), LH_Ebm, 'Ebm'),
    8: ([], LH_Ab, 'Ab'),  # RH whole rest
    25: ([O(1, .5, 'Ab4', 'Ab5'), O(1.5, .5, 'Gb4', 'Gb5'), O(2, .5, 'Ab4', 'Ab5'), O(2.5, .5, 'Gb4', 'Gb5'),
          O(3, 1, 'Bb4', 'Bb5')], LH_CbOct8, 'Cb'),
    26: ([O(0, 1, 'F4', 'F5'), O(1.5, .5, 'Bb3', 'Bb4'), O(2, .75, 'Eb4', 'Eb5'), O(2.75, .25, 'F4', 'F5'),
          O(3.5, .5, 'Gb4', 'Gb5')], LH_BbQQ, 'Bb(no3)'),
    27: ([O(1, .5, 'F4', 'F5'), O(1.5, .5, 'Eb4', 'Eb5'), O(2, .5, 'F4', 'F5'), O(2.5, .5, 'Gb4', 'Gb5')], LH_Cb, 'Cb'),
    28: (RH_P, LH_Bb, 'Bb(no3)'),
    29: (RH_Q, LH_Ebm, 'Ebm'),
    30: (RH_P, LH_Db, 'Db'),
    31: (RH_Q, LH_Cb, 'Cb'),
    32: (RH_R, LH_Bbm, 'Bbm'),
    33: ([O(0, 1, 'F4', 'F5'), O(1, .5, 'Gb4', 'Gb5'), O(1.5, 1.5, 'Gb4', 'Gb5')], LH_Ebm, 'Ebm'),  # tie 8th+quarter
    34: ([O(0, 1, 'Eb4', 'Eb5'), O(1, 1, 'F4', 'F5'), O(2, .5, 'Gb4', 'Gb5'), O(2.5, .5, 'Bb3', 'Bb4'),
          O(3, .5, 'Eb4', 'Eb5'), O(3.5, .5, 'F4', 'F5')], LH_Db, 'Db'),
    35: (RH_Q, LH_Cb35, 'Cb'),
    36: ([O(0.5, .5, 'Ab4', 'Ab5'), O(1, .5, 'Ab4', 'Ab5'), O(1.5, .25, 'Gb4', 'Gb5'), O(1.75, .25, 'Ab4', 'Ab5'),
          O(2.5, .5, 'Gb4', 'Gb5'), O(3, .5, 'F4', 'F5'), O(3.5, .5, 'Eb4', 'Eb5')], LH_BbOct, 'Bb(no3)'),
    37: ([O(0, 1, 'F4', 'F5'), O(1, .5, 'F4', 'F5'), O(1.5, .5, 'Eb4', 'Eb5'), O(2, .5, 'F4', 'F5'),
          O(2.5, .5, 'Gb4', 'Gb5')], LH_Ebm, 'Ebm'),
    38: (RH_P, LH_Db, 'Db'),
    39: (RH_Q, LH_Cb, 'Cb'),
    40: (RH_R, LH_BbOct, 'Bb(no3)'),
    41: ([O(0, 1, 'F4', 'F5'), O(1, .5, 'Eb4', 'Eb5'), O(1.5, .5, 'Eb4', 'Eb5'),
          O(3, T3, 'Cn4', 'Cn5'), O(3 + T3, T3, 'Db4', 'Db5'), O(3 + 2 * T3, T3, 'Eb4', 'Eb5')], LH_Ebm, 'Ebm'),
    42: ([O(0, 1, 'Db4', 'Db5'), O(1.5, .5, 'Cn4', 'Cn5'), O(3, 1, 'Cn4', 'Cn5')], LH_Ab, 'Ab'),
    43: ([O(0, 1, 'Eb4', 'Eb5'), O(1.5, .5, 'Eb4', 'Eb5'), O(2.5, .5, 'Eb4', 'Eb5'),
          O(3, T3, 'Cn4', 'Cn5'), O(3 + T3, T3, 'Db4', 'Db5'), O(3 + 2 * T3, T3, 'Eb4', 'Eb5')], LH_Ebm, 'Ebm'),
    44: ([O(0, 1, 'Db4', 'Db5'), O(1.5, .5, 'Cn4', 'Cn5')], LH_Ab, 'Ab'),
}

NOTES_ON_READING = {
    2: 'LH low note = Ab1 (three ledger lines, checked at 400 dpi); chord Ab major with printed C natural (bar 2,4,6,8,42,44).',
    3: 'Last RH Eb4 tied to quarter Eb4 at start of bar 4 (tie arc visible).',
    25: 'LH repeated octaves Cb2/Cb3 (8 eighths); RH octaves Ab/Gb/Ab/Gb + quarter Bb.',
    26: 'LH Bb1/Bb2 quarter x2 then half rest; RH dotted-eighth Eb + sixteenth F.',
    33: 'RH Gb eighth tied to Gb quarter.',
    35: 'LH last beat four sixteenths Cb4 Gb3 Eb3 Cb3.',
    41: 'Triplet eighths C-natural/Db/Eb in octaves (printed 3).',
    43: 'Same triplet figure; C natural printed.',
    44: 'RH Db4/Db5 quarter, eighth rest, C-natural eighth, half rest; LH = Ab pattern. NOT a Bb dominant (plan hypothesis refuted).',
}


def dur_sum(evs):
    return sum(d for _, d, _ in evs)


def check_meter():
    """Each bar's events must fit inside 4 beats; returns table rows."""
    rows = []
    for b, (rh, lh, ch) in sorted(BARS.items()):
        rh_end = max([o + d for o, d, _ in rh], default=0)
        lh_end = max([o + d for o, d, _ in lh], default=0)
        # bar 3 tie extends 0.5+1.0 into bar 4 by design
        ok = (rh_end <= 4 + 1e-6 or b == 3) and lh_end <= 4 + 1e-6
        rows.append(dict(bar=b, rh_events=len(rh), lh_events=len(lh), rh_last_end=round(rh_end, 3),
                         lh_last_end=round(lh_end, 3), harmony=ch, meter_ok=ok,
                         note=NOTES_ON_READING.get(b, '')))
    return rows


def to_json(path):
    data = {'source': 'sources/lepestok.pdf', 'method': 'visual reading of 300/400 dpi renders with pitch-grid overlay',
            'key': 'Eb minor (6 flats)', 'meter': '4/4', 'bars': {}}
    for b, (rh, lh, ch) in sorted(BARS.items()):
        data['bars'][str(b)] = {'harmony': ch,
                                'rh': [[o, d, ps] for o, d, ps in rh],
                                'lh': [[o, d, ps] for o, d, ps in lh]}
    path.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding='utf-8')


def to_midi(path):
    import mido
    mf = mido.MidiFile(type=1, ticks_per_beat=960)
    t0 = mido.MidiTrack(); t0.append(mido.MetaMessage('track_name', name='Lepestok transcription (bars 1-8, 25-44 consecutively)'))
    t0.append(mido.MetaMessage('set_tempo', tempo=500000)); t0.append(mido.MetaMessage('time_signature', numerator=4, denominator=4))
    order = sorted(BARS)
    for i, b in enumerate(order):
        t0_tick = i * 4 * 960
    mf.tracks.append(t0)
    for hand, idx, ch in (('RH', 0, 0), ('LH', 1, 1)):
        evs = []
        for i, b in enumerate(order):
            for o, d, ps in BARS[b][idx]:
                for p in ps:
                    s = int(round((i * 4 + o) * 960)); e = int(round((i * 4 + o + d) * 960))
                    evs.append((s, 1, p)); evs.append((e, 0, p))
        evs.sort(key=lambda x: (x[0], x[1]))
        tr = mido.MidiTrack(); tr.append(mido.MetaMessage('track_name', name=hand)); last = 0
        for t, on, p in evs:
            tr.append(mido.Message('note_on' if on else 'note_off', note=p, velocity=80 if on else 0, channel=ch, time=t - last)); last = t
        mf.tracks.append(tr)
    mf.save(path)


if __name__ == '__main__':
    out = ROOT / 'intermediate'; out.mkdir(exist_ok=True)
    to_json(out / 'lepestok_transcription.json')
    to_midi(out / 'lepestok_transcription.mid')
    for r in check_meter():
        print(r)
