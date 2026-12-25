import sys,os,json
H=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[os.environ.get("KISCH",""),os.path.join(H,"..","tools")]
from netlib import Net,ngspice
import numpy as np, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
plt.rcParams.update({"font.family":"DejaVu Sans","font.size":9,"axes.spines.top":False,"axes.spines.right":False,"axes.grid":True,"grid.alpha":.3})
N=Net(sys.argv[1]); OUT=sys.argv[2]; os.makedirs(OUT,exist_ok=True); P=lambda r,p=1:N.pin[r,str(p)]; res={}
MODE={'gate':'1','6 dB/octave':'2','20 dB/octave':'4'}; PO={f'R{i+100*k}':v for k in range(4) for i,v in((1,0),(13,.5),(15,.5))}
def deck(cv,mode,src='0 AC 1',ch=1,trim=.5):
    po=dict(PO); po[f'R{13+100*(ch-1)}']=trim; L=N.spice(pots=po,switch={f'S{c}{j}':MODE[mode] for c in(1,2,3,4) for j in(1,2)})
    L+=[f"VP {P('J51')} 0 15",f"VN {P('J53')} 0 -15"]+[f"VC{c} {P(f'J{c}1')} 0 {cv if c==ch else 0}" for c in(1,2,3,4)]+[f"VA{c} {P(f'J{c}2')} 0 {src if c==ch else 0}" for c in(1,2,3,4)]
    return L+[f"RL{c} {P(f'J{c}3')} 0 100k" for c in(1,2,3,4)]
def ac(cv,mode,ch=1,trim=.5):
    f=f'{OUT}/ac'; k=100*(ch-1); ngspice(deck(cv,mode,ch=ch,trim=trim),f+'.cir',['ac dec 20 5 100k',f"wrdata {f}.txt vdb({P(f'J{ch}3')})",'op',f"wrdata {f}op.txt v({P(f'IC{1+k}',6)}) v({P(f'IC{2+k}',6)}) v({P(f'IC{3+k}',6)})"]); d=np.loadtxt(f+'.txt'); o=np.loadtxt(f+'op.txt'); return d[:,0],d[:,1],[round(float(o[i]),2) for i in(1,3,5)]
at=lambda F,y,x: round(float(np.interp(np.log(x),np.log(F),y)),1)
CV=[0,2,4,6,8,10,12]; cm=plt.cm.viridis(np.linspace(0,.85,len(CV)))
fig,A=plt.subplots(1,3,figsize=(11,3.4),sharey=True)
for a,m in zip(A,MODE):
    for v,c in zip(CV,cm):
        F,y,o=ac(v,m); a.semilogx(F,y,color=c,label=f'{v} V'); pk=float(y.max()); i=int(y.argmax()); b=np.where((y<pk-3)&(np.arange(len(y))>i))[0]; fc=round(float(F[b[0]])) if len(b) else None
        res[f'{m}, CV {v} V']=dict(dB_1k=at(F,y,1e3),peak=round(pk,1),peak_Hz=round(float(F[i])),corner_Hz=fc,dB_10k=at(F,y,1e4),IC1_IC2_IC3=o)
    a.set_title(m,loc='left',fontweight='bold'); a.set(xlabel='Hz',ylim=(-90,20))
A[0].set_ylabel('dB, input to output'); A[2].legend(frameon=False,fontsize=7,title='control',loc='center left',bbox_to_anchor=(1,.5)); fig.tight_layout(); fig.savefig(OUT+'/response.png',dpi=150)
for c in(2,3,4): F,y,o=ac(8,'20 dB/octave',c); res[f'channel {c}, 20 dB/octave, 8 V']=at(F,y,1e3)
res['centre at 8 V, R13 at both ends']=[ac(8,'gate',1,t)[2] for t in(.02,.98)]
json.dump(res,open(OUT+'/results.json','w'),indent=1); [print(k,v) for k,v in res.items()]
