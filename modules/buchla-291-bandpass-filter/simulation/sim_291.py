import sys,os,json
H=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[os.environ.get("KISCH",""),os.path.join(H,"..","tools")]
from netlib import Net,ngspice
import numpy as np, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
plt.rcParams.update({"font.family":"DejaVu Sans","font.size":9,"axes.spines.top":False,"axes.spines.right":False,"axes.grid":True,"grid.alpha":.3})
N=Net(sys.argv[1]); OUT=sys.argv[2]; os.makedirs(OUT,exist_ok=True); P=lambda r,p=1:N.pin[r,str(p)]; res={}
def deck(cf,bw,h=1,lev=1,trim=.5,src='0 AC 1',cfcv=0,bwcv=0,att=.5):
    po={}
    for k in(0,1): po.update({f'R{47+50*k}':lev,f'R{7+50*k}':trim,f'R{46+50*k}':0,f'R{37+50*k}':cf,f'R{41+50*k}':bw,f'R{40+50*k}':att,f'R{44+50*k}':.5})
    L=N.spice(pots=po)+[f"VP {P('J51')} 0 15",f"VN {P('J53')} 0 -15"]
    for k in(1,2): L+=[f"VA{k} {P(f'J{k}1')} 0 {src if k==h else 0}",f"VC{k} {P(f'J{k}4')} 0 {cfcv}",f"VB{k} {P(f'J{k}5')} 0 {bwcv}",f"VF{k} {P(f'J{k}3')} 0 0",f"RL{k} {P(f'J{k}2')} 0 100k"]
    return L
def ac(cf,bw,h=1,**kw):
    f=f'{OUT}/ac'; k=h-1; v=lambda r,p:f'v({P(r,p)})'; ngspice(deck(cf,bw,h,**kw),f+'.cir',['ac dec 60 10 40k',f"wrdata {f}.txt vdb({P(f'J{h}2')})",'op',f"wrdata {f}op.txt i(vlvt{1+4*k}) i(vlvt{2+4*k}) {v(f'IC{5+5*k}',6)} {v(f'IC{4+5*k}',6)} {v(f'Q{4+4*k}',1)} {v(f'Q{3+4*k}',1)} {v(f'IC{3+5*k}',6)} {v(f'IC{2+5*k}',6)} {v(f'R{16+50*k}',2)}"]); d=np.loadtxt(f+'.txt'); o=np.loadtxt(f+'op.txt'); return d[:,0],d[:,1],[float(o[i]) for i in range(1,19,2)]
def show(F,y):
    i=int(y.argmax()); lo=[j for j in range(i) if y[j]<y[i]-3]; hi=[j for j in range(i,len(y)) if y[j]<y[i]-3]; q=F[i]/(F[hi[0]]-F[lo[-1]]) if lo and hi else 0
    return dict(peak_Hz=round(float(F[i])),dB=round(float(y[i]),1),Q=round(float(q),1))
ks=lambda o:dict(LED_BW_mA=round(o[0]*1e3,2),LED_CF_mA=round(o[1]*1e3,2),IC5=round(o[2],2),IC4=round(o[3],2),Q4E=round(o[4],2),Q3E=round(o[5],2),IC3=round(o[6],2),IC2=round(o[7],2),F2=round(o[8],2))
if __name__=='__main__':
    fig,A=plt.subplots(1,2,figsize=(10,3.4),sharey=True); cm=plt.cm.viridis(np.linspace(0,.85,6))
    for cf,c in zip((0,.05,.15,.3,.5,1),cm): F,y,o=ac(cf,.3); A[0].semilogx(F,y,color=c,label=f'{cf*100:.0f}%'); res[f'CF knob {cf}, BW .3']={**show(F,y),**ks(o)}
    for bw,c in zip((0,.1,.25,.5,.75,1),cm): F,y,o=ac(.4,bw); A[1].semilogx(F,y,color=c,label=f'{bw*100:.0f}%'); res[f'CF .4, BW knob {bw}']={**show(F,y),**ks(o)}
    A[0].set_title('centre frequency knob',loc='left',fontweight='bold'); A[1].set_title('bandwidth knob',loc='left',fontweight='bold')
    for a in A: a.set(xlabel='Hz',ylim=(-60,40)); a.legend(frameon=False,fontsize=7)
    A[0].set_ylabel('dB'); fig.tight_layout(); fig.savefig(OUT+'/response.png',dpi=150)
    for cv,at in((5,1),(5,0)): F,y,o=ac(.3,.3,cfcv=cv,att=at); res[f'CF knob .3, CV {cv} V, R40 at {"+" if at else "-"} end']=show(F,y)
    for h in(1,2): F,y,o=ac(.4,.3,h); res[f'filter {h}']=show(F,y)
    for t in(0,1): F,y,o=ac(.4,0,trim=t); res[f'min bandwidth, R7 at {t}']=show(F,y)
    json.dump(res,open(OUT+'/results.json','w'),indent=1); [print(k,v) for k,v in res.items()]
