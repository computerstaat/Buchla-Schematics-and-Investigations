import sys,os,json
H=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[os.environ.get("KISCH",""),os.path.join(H,"..","tools")]
from netlib import Net,ngspice
import numpy as np, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
plt.rcParams.update({"font.family":"DejaVu Sans","font.size":9,"axes.spines.top":False,"axes.spines.right":False,"axes.grid":True,"grid.alpha":.3}); B,D="#2f6db5","#c0392b"
N=Net(sys.argv[1]); OUT=sys.argv[2]; os.makedirs(OUT,exist_ok=True); P=lambda r,p=1:N.pin[r,str(p)]; res={}
LV=['R7','R18','R29','R40']; at=lambda F,y,x=1e3:round(float(np.interp(np.log(x),np.log(F),y)),2)
def deck(n,src,lo,lev):
    t='1' if lo else '3'; u='3' if lo else '1'; sw={f'S{k}1':t for k in range(1,5)}|{f'S{k}2':u for k in range(1,5)}
    L=N.spice(pots={LV[k-1]:lev if k==n else 0 for k in range(1,5)},switch=sw)+[f"VP {P('J52')} 0 15",f"VN {P('J53')} 0 -15"]+[f'RL{k} {P(f"J{k}4")} 0 1g' for k in range(1,5)]+[f"RL5 {P('J51')} 0 1g"]
    L+=[f'RT{k} {P(f"J{k}1")} {P(f"J{k}3")} 1k' for k in range(1,5) if k!=n]
    return L+[f'VS a b {src}',f'RS a {P(f"J{n}1")} {150 if lo else 1}',f'RSB b {P(f"J{n}2")} 0.1',f'RSC {P(f"J{n}3")} 0 1meg']
def ac(n,lo=False,lev=1):
    f=f'{OUT}/ac'; o=[f'J{n}4','J51',LV[n-1]+'.x']; ngspice(deck(n,'0 AC 1',lo,lev),f+'.cir',['ac dec 20 2 200k',f'wrdata {f}.txt vdb({P(f"J{n}4")}) vdb({P("J51")})']); d=np.loadtxt(f+'.txt'); return d[:,0],d[:,1],d[:,3]
for n in range(1,5): F,y,z=ac(n); res[f'channel {n} HI']=[at(F,y),at(F,z)]
F,y,z=ac(1); F,w,_=ac(1,True); res['LO, 150 ohm source']=at(F,w); g=at(F,y); m=F<1e3; res['-3 dB Hz']=[round(float(np.interp(g-3,y[m],F[m])),1),round(float(np.interp(3,g-y[~m],F[~m])))]
fig,a=plt.subplots(figsize=(6,3.1)); a.semilogx(F,y,color=B,label='HI input'); a.semilogx(F,w,color=D,label='LO input'); a.legend(frameon=False); a.set(xlabel='Hz',ylabel='dB',ylim=(10,70)); a.set_title('Channel 1, level full up',loc='left',fontweight='bold'); fig.tight_layout(); fig.savefig(OUT+'/response.png',dpi=150)
ps=np.linspace(0,1,21); q=[at(*ac(1,False,p)[:2]) for p in ps]; res['half track']=q[10]; res['level down']=q[0]
# largest input before the first stage clips
fig,a=plt.subplots(figsize=(6,3.1))
for v,c in((2,B),(3,D)):
    f=f'{OUT}/clip'; ngspice(deck(1,f'SIN(0 {v/2} 1k)',False,.1),f+'.cir',['tran 5u 8m 5m',f'wrdata {f}.txt v({P("IC1",3)})']); d=np.loadtxt(f+'.txt'); res[f'first stage, {v} V p-p in']=[round(float(d[:,1].min()),1),round(float(d[:,1].max()),1)]; m=d[:,0]<7e-3; a.plot((d[m,0]-5e-3)*1e3,d[m,1],color=c,label=f'{v} V p-p in')
a.legend(frameon=False,loc='upper right'); a.set(xlabel='ms',ylabel='V'); a.set_title('Output of the first stage (IC1 pin 3)',loc='left',fontweight='bold'); fig.tight_layout(); fig.savefig(OUT+'/clip.png',dpi=150)
json.dump(res,open(OUT+'/results.json','w'),indent=1); [print(k,v) for k,v in res.items()]
