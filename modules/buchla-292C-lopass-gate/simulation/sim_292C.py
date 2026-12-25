import sys,os,json
H=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[os.environ.get("KISCH",""),os.path.join(H,"..","tools")]
from netlib import Net,ngspice
import numpy as np, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
plt.rcParams.update({"font.family":"DejaVu Sans","font.size":9,"axes.spines.top":False,"axes.spines.right":False,"axes.grid":True,"grid.alpha":.3})
N=Net(sys.argv[1]); OUT=sys.argv[2]; os.makedirs(OUT,exist_ok=True); P=lambda r,p=1:N.pin[r,str(p)]; res={}
for r in('R30','R60','R90'): N.val[r]='10k'
Nm=lambda n:N.rail[n]
def deck(cv,mode,aud='0 AC 1',ch=1,trim=.5,remote=False):
    # mode: gate, centre, lopass from the panel switch, or 'both' forced through the P12 pins
    pos={'gate':'1','centre':'2','lopass':'4','both':'2'}[mode]; rem='1' if not remote else '3'
    L=N.spice(pots={**{f'R{1+30*k}':0 for k in range(4)},**{f'R{8+30*k}':trim for k in range(4)}},switch={**{f'S{c}1':pos for c in(1,2,3,4)},**{f'S{c}2':False for c in(1,2,3,4)},'S51':rem,'S52':'3' if not remote else '1'})
    L+=[f"VP {P('J53')} 0 15",f"VN {P('J55')} 0 -15",f"V5 {P('J56')} 0 5"]+[f"VC{c} {P(f'J{c}{4 if remote else 1}')} 0 {cv if c==ch else 0}" for c in(1,2,3,4)]+[f"VA{c} {P(f'J{c}2')} 0 {aud if c==ch else 0}" for c in(1,2,3,4)]
    if mode=='both': L+=[f"VB{c}{p} {P(f'J{c}{p}')} 0 5" for c in(1,2,3,4) for p in(7,8)]
    return L+[f"RL{c} {P(f'J{c}3')} 0 100k" for c in(1,2,3,4)]+[f"RL5 {P('J51')} 0 100k"]
def ac(cv,mode,ch=1,**kw):
    f=f'{OUT}/ac'; k=ch-1; ngspice(deck(cv,mode,ch=ch,**kw),f+'.cir',['ac dec 20 5 100k',f"wrdata {f}.txt vdb({P(f'J{ch}3')}) vdb({P('J51')})",'op',f"wrdata {f}op.txt i(vlvc{ch}) v({P(f'VC{ch}',1)}) v({P(f'R{11+30*k}',1)}) v({P(f'R{23+30*k}',1)}) v({P(f'R{24+30*k}',1)})"]); d=np.loadtxt(f+'.txt'); o=np.loadtxt(f+'op.txt'); return d[:,0],d[:,1],d[:,3],[float(o[i]) for i in(1,3,5,7,9)]
at=lambda F,y,x: round(float(np.interp(np.log(x),np.log(F),y)),1)
CV=[0,.5,1,2,3,5,8,10]; cm=plt.cm.viridis(np.linspace(0,.85,len(CV)))
fig,A=plt.subplots(1,3,figsize=(11,3.4),sharey=True)
for a,m in zip(A,('gate','lopass','both')):
    for v,c in zip(CV,cm):
        F,y,z,o=ac(v,m); a.semilogx(F,y,color=c,label=f'{v} V'); b=[i for i in np.where(y<y.max()-3)[0] if i>y.argmax()]
        res[f'{m}, CV {v} V']=dict(dB_1k=at(F,y,1e3),peak=round(float(y.max()),1),corner_Hz=round(float(F[b[0]])) if len(b) else None,sum_1k=at(F,z,1e3),LED_mA=round(o[0]*1e3,3),LED_node=round(o[1],2),IC9=round(o[2],2),IC5_out=[round(o[3],2),round(o[4],2)])
    a.set_title(m if m!='both' else 'both on',loc='left',fontweight='bold'); a.set(xlabel='Hz',ylim=(-100,20))
A[0].set_ylabel('dB, input to output'); A[2].legend(frameon=False,fontsize=7,title='control',loc='center left',bbox_to_anchor=(1,.5)); fig.tight_layout(); fig.savefig(OUT+'/response.png',dpi=150)
F,y,z,o=ac(0,'centre'); res['centre position, CV 0 V']=[at(F,y,100),at(F,y,1e3)]
for t in(0.02,.98): res[f'R8 at {t}, 5 V: LED mA']=round(ac(5,'gate',trim=t)[3][0]*1e3,3)
for c in(2,3,4): F,y,z,o=ac(3,'lopass',c); res[f'section {c}, lopass, 3 V']=[at(F,y,1e3),at(F,z,1e3)]
F,y,z,o=ac(3,'both',2,remote=True); res['section 2, remote CV 3 V, both']=[at(F,y,1e3),round(o[0]*1e3,3)]
json.dump(res,open(OUT+'/results.json','w'),indent=1); [print(k,v) for k,v in res.items()]
