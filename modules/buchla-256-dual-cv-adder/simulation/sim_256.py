import sys,os,json
H=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[os.environ.get("KISCH",""),os.path.join(H,"..","tools")]
from netlib import Net,ngspice
import numpy as np, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
plt.rcParams.update({"font.family":"DejaVu Sans","font.size":9,"axes.spines.top":False,"axes.spines.right":False,"axes.grid":True,"grid.alpha":.3}); B,D="#2f6db5","#c0392b"
N=Net(sys.argv[1]); OUT=sys.argv[2]; os.makedirs(OUT,exist_ok=True); P=lambda r,p=1:N.pin[r,str(p)]; res={}

from concurrent.futures import ThreadPoolExecutor
R=lambda n:N.rail.get(n)
skip=[r for r in N.lib if (r[0]=='R' and int(r[1:])>21) or r in('IC3','IC4','Q2','D2')]
def out(vin=(0,0,0,0),knob=(.5,)*4,off=0.,tag='x'):
    L=N.spice(pots={'R1':knob[0],'R2':knob[1],'R3':knob[2],'R4':knob[3],'R9':off},skip=skip)
    L+=[f'VP {R("+15V")} 0 15',f'VN {R("-15V")} 0 -15',f'V24 {R("+24V")} 0 24']+[f'VI{i+1} {P("J%d"%(i+1))} 0 {v}' for i,v in enumerate(vin)]+['RL %s 0 100k'%P('J5')]
    f=f'{OUT}/{tag}'; ngspice(L,f+'.cir',['tran 2u 6m 4m 2u',f'wrdata {f}.txt v({P("J5")}) v({P("IC2",6)})']); d=np.loadtxt(f+'.txt'); return float(d[:,1].mean()),float(np.ptp(d[:,1]))
C={'+15 V in, knob full +':dict(vin=(15,0,0,0),knob=(1,.5,.5,.5)),'+15 V in, knob centre':dict(vin=(15,0,0,0)),'+15 V in, knob full -':dict(vin=(15,0,0,0),knob=(0,.5,.5,.5)),
 'offset 15, knob centre':dict(vin=(15,0,0,0),off=1.),'offset 15, knob full +':dict(vin=(15,0,0,0),knob=(1,.5,.5,.5),off=1.),'offset 15, knob full -':dict(vin=(15,0,0,0),knob=(0,.5,.5,.5),off=1.),
 'offset 7.5, 4 + 6 - 2':dict(vin=(8,12,4,0),knob=(1,1,0,.5),off=0.5),'nothing patched':dict()}
ks=np.linspace(0,1,21)
with ThreadPoolExecutor(4) as e:
    r=list(e.map(lambda x:out(tag='c%d'%x[0],**x[1]),enumerate(C.values()))); s=list(e.map(lambda i:out((15,0,0,0),(ks[i],.5,.5,.5),.5,'k%d'%i)[0],range(21)))
for k,v in zip(C,r): res[k]=round(v[0],2); print(k,round(v[0],3),'ripple',round(v[1],4))
f,a=plt.subplots(figsize=(6,3.1)); a.plot(ks*2-1,s,'o-',color=B,ms=4); a.set_xlabel('Input knob, -1 (full -) to +1 (full +)'); a.set_ylabel('Output, V'); a.set_title('One input at +15 V, offset knob half way',loc='left',fontweight='bold'); f.tight_layout(); f.savefig(OUT+'/knob.png',dpi=150); res['curve']=[round(x,2) for x in s]; print(res['curve'])
json.dump(res,open(OUT+'/results.json','w'),indent=1)
