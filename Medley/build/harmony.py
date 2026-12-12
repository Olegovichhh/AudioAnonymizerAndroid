#!/usr/bin/env python3
"""Beat-level harmony extraction (pitch-class weights + bass) and chord naming by templates."""
NAMES=['C','Db','D','Eb','E','F','Gb','G','Ab','A','Bb','B']
TEMPL={'':(0,4,7),'m':(0,3,7),'7':(0,4,7,10),'m7':(0,3,7,10),'maj7':(0,4,7,11),'ø7':(0,3,6,10),
       'dim':(0,3,6),'dim7':(0,3,6,9),'sus4':(0,5,7),'7sus4':(0,5,7,10),'aug':(0,4,8),'5':(0,7),'6':(0,4,7,9),'m6':(0,3,7,9),
       '7(b9)':(0,4,7,10,1),'add9':(0,4,7,2),'madd9':(0,3,7,2),'mM7':(0,3,7,11)}
def pcs_window(notes,t0,t1):
    w=[0.0]*12; bass=None; low=999
    for n in notes:
        s,e=n['start'],n['start']+n['dur']
        ov=min(e,t1)-max(s,t0)
        if ov>1e-6:
            w[n['pitch']%12]+=ov
            if n['pitch']<low: low=n['pitch']; bass=n['pitch']
    return w,bass
def name_chord(w,bass,thr=0.18):
    tot=max(sum(w),1e-9); present={i for i in range(12) if w[i]/tot>=thr*0.5 and w[i]>0}
    best=None
    for r in range(12):
        for q,iv in TEMPL.items():
            tones={(r+i)%12 for i in iv}
            cover=sum(w[p] for p in tones)/tot
            miss=sum(1 for p in tones if w[p]==0)
            score=cover-0.22*miss-0.02*len(iv)+(0.08 if bass is not None and bass%12==r else 0)
            if best is None or score>best[0]: best=(score,r,q,cover)
    _,r,q,cover=best
    nm=NAMES[r]+q
    if bass is not None and bass%12!=r: nm+='/'+NAMES[bass%12]
    return nm,round(cover,2)
