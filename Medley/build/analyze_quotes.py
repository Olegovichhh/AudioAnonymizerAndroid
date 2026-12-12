#!/usr/bin/env python3
"""Print half-bar harmony tables for quoted source ranges (for reduction & QA)."""
import sys; sys.path.insert(0,'build')
from extract import extract
from harmony import pcs_window,name_chord,NAMES
def load(path,tracks):
    ppq,notes,_=extract(path)
    return [dict(start=n['on']/ppq,dur=(n['off']-n['on'])/ppq,pitch=n['pitch']) for n in notes if n['track'] in tracks]
src,tracks,b0,b1=sys.argv[1],[int(x) for x in sys.argv[2].split(',')],int(sys.argv[3]),int(sys.argv[4])
step=float(sys.argv[5]) if len(sys.argv)>5 else 2
N=load(src,tracks)
for bar in range(b0,b1+1):
    row=[]
    for h in range(int(4/step)):
        t0=(bar-1)*4+h*step; w,b=pcs_window(N,t0,t0+step)
        nm,c=name_chord(w,b); tot=sum(w) or 1
        pcs=' '.join(f"{NAMES[i]}" for i in sorted(range(12),key=lambda i:-w[i]) if w[i]/tot>0.06)
        row.append(f"{nm:10s}[{pcs}]")
    print(bar,' | '.join(row))
