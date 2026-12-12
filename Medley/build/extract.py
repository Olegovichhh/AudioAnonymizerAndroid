#!/usr/bin/env python3
"""Extract paired note events from source MIDI in absolute ticks (source PPQ) and beats."""
import mido, json, sys
from pathlib import Path
NAMES=['C','C#','D','Eb','E','F','F#','G','Ab','A','Bb','B']
def nn(p): return f"{NAMES[p%12]}{p//12-1}"
def extract(path):
    m=mido.MidiFile(path); ppq=m.ticks_per_beat; out=[]; stats={}
    for ti,t in enumerate(m.tracks):
        tick=0; active={}; unmatched=0; dup=0
        for e in t:
            tick+=e.time
            if e.type=='note_on' and e.velocity>0:
                k=(e.channel,e.note)
                active.setdefault(k,[]).append((tick,e.velocity))
            elif e.type in('note_off',) or (e.type=='note_on' and e.velocity==0):
                k=(e.channel,e.note)
                if active.get(k):
                    s,v=active[k].pop(0)
                    out.append(dict(track=ti,ch=e.channel,pitch=e.note,on=s,off=tick,vel=v,beat=s/ppq,dur=(tick-s)/ppq))
                else: unmatched+=1
        stats[ti]=dict(name=t.name,unmatched_off=unmatched,unclosed=sum(len(v) for v in active.values()))
    out.sort(key=lambda n:(n['on'],n['track'],n['pitch']))
    return ppq,out,stats
if __name__=='__main__':
    src=sys.argv[1]; tracks=[int(x) for x in sys.argv[2].split(',')] if len(sys.argv)>2 and sys.argv[2] else None
    b0,b1=(int(sys.argv[3]),int(sys.argv[4])) if len(sys.argv)>4 else (1,999)
    ppq,notes,stats=extract(src)
    for n in notes:
        bar=int(n['beat']//4)+1; pos=n['beat']-(bar-1)*4
        if tracks and n['track'] not in tracks: continue
        if b0<=bar<=b1:
            print(f"bar {bar:3d} b{pos+1:6.3f} t{n['track']:2d} {nn(n['pitch']):5s}({n['pitch']:3d}) dur {n['dur']:.3f} v{n['vel']}")
