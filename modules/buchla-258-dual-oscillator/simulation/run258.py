import numpy as np, json, sys
from core258 import build
out={}
for I in (20e-6,100e-6,500e-6):
    est=I/(2*4.7e-9*3.5); per=1/est
    c=build(I); T,W=c.tran(6*per,dtmax=per/200,record=('A','T','SQ','B8','B3'))
    m=T>2*per; sq=W['SQ']; ed=T[1:][(sq[1:]>5)&(sq[:-1]<=5)]
    f=1/np.diff(ed).mean() if len(ed)>2 else float('nan')
    out[I]=dict(f=f,Tmin=float(W['T'][m].min()),Tmax=float(W['T'][m].max()),SQmin=float(sq[m].min()),SQmax=float(sq[m].max()),B8min=float(W['B8'][m].min()),B8max=float(W['B8'][m].max()))
    print(f'I={I*1e6:.0f}uA f={f:.1f}Hz',{k:round(v,2) for k,v in out[I].items() if k!='f'},flush=True)
    np.savez(f'w_{int(I*1e6)}.npz',time=T,**W)
json.dump({str(k):v for k,v in out.items()},open('core_results.json','w'),indent=1)
