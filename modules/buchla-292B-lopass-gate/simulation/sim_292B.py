import sys,os,json
H=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[os.environ.get("KISCH",""),os.path.join(H,"..","tools")]
from netlib import Net,ngspice
import numpy as np, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
plt.rcParams.update({"font.family":"DejaVu Sans","font.size":9,"axes.spines.top":False,"axes.spines.right":False,"axes.grid":True,"grid.alpha":.3})
N=Net(sys.argv[1]); OUT=sys.argv[2]; os.makedirs(OUT,exist_ok=True); P=lambda r,p=1:N.pin[r,str(p)]; res={}
def deck(cv,mode,aud='0 AC 1',ch=1):
    L=N.spice(pots={f'R{1+20*k}':0 for k in range(4)},switch={f'S{c}{j}':'1' if mode=='filter' else '3' for c in(1,2,3,4) for j in(1,2)})
    L+=[f"VP {P('J52')} 0 15",f"VN {P('J53')} 0 -15",f"VM {P('J54')} 0 -24"]+[f"VC{c} {P(f'J{c}1')} 0 {cv if c==ch else 0}" for c in(1,2,3,4)]+[f"VA{c} {P(f'J{c}2')} 0 {aud if c==ch else 0}" for c in(1,2,3,4)]
    return L+[f"RL{c} {P(f'J{c}3')} 0 100k" for c in(1,2,3,4)]+[f"RL5 {P('J51')} 0 100k"]
def ac(cv,mode,ch=1):
    f=f'{OUT}/ac'; k=ch-1; vt=1+2*k; ngspice(deck(cv,mode,ch=ch),f+'.cir',['ac dec 20 5 100k',f"wrdata {f}.txt vdb({P(f'J{ch}3')}) vdb({P('J51')})",'op',f"wrdata {f}op.txt i(vlvt{vt}) v({P(f'IC{1+3*k}',6)}) v({P(f'R{4+20*k}',2)}) v({P(f'Q{ch}',1)})"]); d=np.loadtxt(f+'.txt'); o=np.loadtxt(f+'op.txt'); return d[:,0],d[:,1],d[:,3],[float(o[i]) for i in(1,3,5,7)]
at=lambda F,y,x: round(float(np.interp(np.log(x),np.log(F),y)),1)
CV=[0,1,2,3,5,8,10,15]; cm=plt.cm.viridis(np.linspace(0,.85,len(CV)))
fig,A=plt.subplots(1,2,figsize=(9,3.4),sharey=True)
for a,m in zip(A,('gate','filter')):
    for v,c in zip(CV,cm):
        F,y,z,o=ac(v,m); a.semilogx(F,y,color=c,label=f'{v} V'); b=np.where(y<y.max()-3)[0]; b=[i for i in b if i>y.argmax()]
        res[f'{m}, CV {v} V']=dict(dB_1k=at(F,y,1e3),peak=round(float(y.max()),1),corner_Hz=round(float(F[b[0]])) if len(b) else None,sum_1k=at(F,z,1e3),LED_mA=round(o[0]*1e3,3),IC1_out=round(o[1],2),R4_node=round(o[2],2),Q1_source=round(o[3],2))
    a.set_title(m,loc='left',fontweight='bold'); a.set(xlabel='Hz',ylim=(-90,20))
A[0].set_ylabel('dB, input to output'); A[1].legend(frameon=False,fontsize=7,title='control',loc='center left',bbox_to_anchor=(1,.5)); fig.tight_layout(); fig.savefig(OUT+'/response.png',dpi=150)
for c in(2,3,4): F,y,z,o=ac(8,'filter',c); res[f'stage {c}, filter, 8 V']=[at(F,y,1e3),at(F,z,1e3)]
f=OUT+'/tr'; ngspice(deck('PULSE(0 10 10m 1u 1u 5m 1)','gate','SIN(0 1 1k)'),f+'.cir',['tran 20u 250m',f"wrdata {f}.txt v({P('J13')}) i(vlvt1)"],300); d=np.loadtxt(f+'.txt')
fig,a=plt.subplots(figsize=(7,2.6)); a.plot(d[:,0]*1e3-10,d[:,1],color='#2f6db5',lw=.6); a.axvspan(0,5,color='#c0392b',alpha=.25); a.set(xlabel='ms after the pulse starts',ylabel='V'); a.set_title('Gate mode: 5 ms, 10 V control pulse (red)',loc='left',fontweight='bold'); fig.tight_layout(); fig.savefig(OUT+'/pluck.png',dpi=150)
json.dump(res,open(OUT+'/results.json','w'),indent=1); [print(k,v) for k,v in res.items()]
