import sys,os,json,re
H=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[os.environ.get("KISCH",""),os.path.join(H,"..","tools")]
from netlib import Net,ngspice
from concurrent.futures import ThreadPoolExecutor
import numpy as np, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
plt.rcParams.update({"font.family":"DejaVu Sans","font.size":9,"axes.spines.top":False,"axes.spines.right":False,"axes.grid":True,"grid.alpha":.3}); B,D="#2f6db5","#c0392b"
N=Net(sys.argv[1]); OUT=sys.argv[2]; os.makedirs(OUT,exist_ok=True); P=lambda r,p=1:N.pin[r,str(p)]; res={}
n={'+24':P('J6'),'+15':P('J9'),'+5':P('J7'),'-15':P('J10'),'-24':P('J4'),'120 Hz':P('J8'),'C5':P('C5',1)}
def run(a): # 120 V, 60 Hz mains; loads in ohms
    tag,loads,vm=a; T=.05 if 'short' in tag else .22; L=N.spice(pots={'R6':.87,'R26':.47},switch={'S1':True})+[f"VM {P('J1')} {P('J2')} SIN(0 {vm*2**.5} 60)",f"RM {P('J2')} 0 1meg","RE "+N.rail.get('Earth',P('R20',2))+" 0 1",f"RR {n['120 Hz']} 0 10k"]+[f'RL{i} {n[k]} 0 {v}' for i,(k,v) in enumerate(loads.items())]
    L.append(f".ic v({n['+24']})=22 v({P('C1',1)})=22 v({n['-24']})=-22 v({P('C2',2)})=-22 v({n['C5']})=7 v({n['+15']})=15 v({n['-15']})=-15 v({n['+5']})=5")
    fn=OUT+'/'+re.sub(r'\W+','_',tag.replace('+','p').replace('-','m')); ngspice(L,fn+'.cir',[f'tran 10u {T} 0 20u',f"wrdata {fn}.txt "+' '.join(f'v({x})' for x in n.values())],100); return tag,np.loadtxt(fn+'.txt')
F={'+24':40,'+15':25,'+5':8.3,'-15':25,'-24':40}
J=[('no load',{},120),('0.6 A from each output',F,120),('the same at 105 V mains',F,105),('+15 V shorted',{**F,'+15':.5},120),('-15 V shorted',{**F,'-15':.5},120)]
with ThreadPoolExecutor(4) as ex: R=dict(ex.map(run,J))
for t,d in R.items(): m=d[:,0]>d[-1,0]-1/30; res[t]={k:[round(float(np.trapezoid(d[m,2*i+1],d[m,0])/(d[m,0][-1]-d[m,0][0])),2),round(float(np.ptp(d[m,2*i+1])),3)] for i,k in enumerate(n)}
res['short circuit A']=[round(res['+15 V shorted']['+15'][0]/.5,2),round(res['-15 V shorted']['-15'][0]/.5,2)]
d=R['0.6 A from each output']; m=d[:,0]>d[-1,0]-1/30; t=(d[m,0]-d[m,0][0])*1e3; fig,a=plt.subplots(2,1,figsize=(6.5,4.6),sharex=True)
for k,c in(('+24',D),('+15','#e08a1e'),('+5','#2c9c69'),('-15',B),('-24','#666')): a[0].plot(t,d[m,2*list(n).index(k)+1],color=c,label=k)
a[0].legend(frameon=False,fontsize=7,ncol=5); a[0].set_ylabel('V'); a[1].plot(t,d[m,11],color=D); a[1].set(xlabel='ms',ylabel='120 Hz ref, V'); fig.tight_layout(); fig.savefig(OUT+'/ripple.png',dpi=150)
json.dump(res,open(OUT+'/results.json','w'),indent=1); [print(k,v) for k,v in res.items()]
