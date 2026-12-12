#!/usr/bin/env python3
"""Minimal deterministic structural QA, not an orchestration or musical-quality test."""
import sys, collections, mido
from pathlib import Path
if len(sys.argv)!=2:
    raise SystemExit('usage: python tools/validate_midi.py output/Medley_Orchestra_Logic.mid')
p=Path(sys.argv[1]); m=mido.MidiFile(p); errors=[]
if m.type!=1: errors.append('Expected SMF type 1')
if m.ticks_per_beat!=960: errors.append('Expected PPQ 960')
if not 300<=m.length<=420: errors.append(f'Duration out of bounds: {m.length:.3f}s')
if not m.tracks: errors.append('No tracks')
else:
    if not any(x.type=='set_tempo' for x in m.tracks[0]): errors.append('Missing conductor tempo')
    if not any(x.type=='time_signature' and x.numerator==4 and x.denominator==4 for x in m.tracks[0]): errors.append('Missing 4/4')
    if not any(x.type=='marker' for x in m.tracks[0]): errors.append('Missing markers')
for i,t in enumerate(m.tracks):
    active={}; pedals={}; tick=0; n=0
    for e in t:
        if e.time<0: errors.append(f'{i}: negative delta')
        tick+=e.time
        if e.type=='note_on' and e.velocity:
            k=(e.channel,e.note); n+=1
            if k in active: errors.append(f'{i}: overlapping {k} at {tick}')
            active[k]=tick
        elif e.type=='note_off' or e.type=='note_on' and not e.velocity:
            k=(e.channel,e.note)
            if k not in active: errors.append(f'{i}: orphan off {k} at {tick}')
            elif tick<=active.pop(k): errors.append(f'{i}: zero length {k}')
        elif e.type=='control_change' and e.control in (64,66,67): pedals[e.channel,e.control]=e.value
    if active: errors.append(f'{i}: hanging notes {len(active)}')
    if any(v>=64 for v in pedals.values()): errors.append(f'{i}: pedal not released')
    if i==0 and n: errors.append('Conductor contains notes')
    if i>0 and not n: errors.append(f'{i}: empty musical track')
    if i>0 and not t.name.strip(): errors.append(f'{i}: missing track name')
    print(f'{i:02} {t.name!r}: {n} note-on, end tick {tick}')
print(f'Duration {m.length:.3f} sec; tracks {len(m.tracks)}; errors {len(errors)}')
for x in errors[:100]: print('FAIL',x)
raise SystemExit(bool(errors))
