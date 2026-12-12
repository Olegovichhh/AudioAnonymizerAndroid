#!/usr/bin/env python3
"""Compact per-bar dump: onset(beat in bar,1-based) pitches+dur per track."""
import sys; sys.path.insert(0,'build')
from extract import extract, nn
from collections import defaultdict
src=sys.argv[1]; tracks=[int(x) for x in sys.argv[2].split(',')]; b0,b1=int(sys.argv[3]),int(sys.argv[4])
q=float(sys.argv[5]) if len(sys.argv)>5 else 0
ppq,notes,_=extract(src)
for bar in range(b0,b1+1):
    for t in tracks:
        g=defaultdict(list)
        for n in notes:
            if n['track']!=t: continue
            b=n['beat']; 
            if q: b=round(b/q)*q
            if int(b//4)+1!=bar: continue
            g[round(b-(bar-1)*4+1,3)].append(f"{nn(n['pitch'])}:{n['dur']:.2f}".rstrip('0').rstrip('.'))
        if g: print(f"{bar:3d} t{t}: "+" | ".join(f"{k:g} "+",".join(v) for k,v in sorted(g.items())))
