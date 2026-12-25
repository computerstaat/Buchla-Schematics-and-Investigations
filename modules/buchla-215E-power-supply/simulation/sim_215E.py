import sys,os,json,re
H=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[os.environ.get("KISCH",""),os.path.join(H,"..","tools")]
from netlib import Net,ngspice
from concurrent.futures import ThreadPoolExecutor
import numpy as np, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
plt.rcParams.update({"font.family":"DejaVu Sans","font.size":9,"axes.spines.top":False,"axes.spines.right":False,"axes.grid":True,"grid.alpha":.3}); B,D="#2f6db5","#c0392b"
N=Net(sys.argv[1]); OUT=sys.argv[2]; os.makedirs(OUT,exist_ok=True); P=lambda r,p=1:N.pin[r,str(p)]; res={}
n={'+5':P('J17'),'+15':P('J16'),'-15':P('J18'),'raw +22':P('C7',1),'raw -22':P('C11',2),'raw -10':P('C9',2),'bridge':P('Q3',3),'osc':P('IC1',9),'gate':P('IC1',2)}
def run(a): # fed with 12 V at the external input, S1 on; loads in ohms
    tag,loads,T,vin,ic=a; L=N.spice(pots={'R21':.8,'R24':.47},switch={'S11':'3','S12':'1'})+[f"VIN {P('J13')} 0 {vin}",f"RX {P('J11')} 0 1k",f"RY {P('J12')} 0 1k"]+[f'RL{i} {n[k]} 0 {v}' for i,(k,v) in enumerate(loads.items())]
    if ic: L.append(f".ic v({n['+5']})=5 v({n['+15']})=15 v({n['-15']})=-15 v({n['raw +22']})=20 v({n['raw -22']})=-20 v({n['raw -10']})=-9")
    else: L+=[] 
    fn=OUT+'/'+re.sub(r'\W+','_',tag.replace('+','p').replace('-','m')); ngspice(L,fn+'.cir',[f'tran .5u {T} 0 .5u'+('' if ic else ' uic'),f"wrdata {fn}.txt "+' '.join(f'v({x})' for x in n.values())+' i(vin)'],100); return tag,np.loadtxt(fn+'.txt')
F={'+5':7.1,'+15':18.75,'-15':30}
J=[('no load',{},.03,12,1),('full load',F,.04,12,1),('full load, 10.5 V in',F,.04,10.5,1),('full load, 14 V in',F,.03,14,1),('+15 V shorted',{**F,'+15':.05},.05,12,1),('start',F,.1,12,0)]
with ThreadPoolExecutor(4) as ex: R=dict(ex.map(run,J))
for t,d in R.items():
    if t=='start': continue
    T=d[-1,0]; m=d[:,0]>T-.003; r={k:[round(float(d[m,2*i+1].mean()),2),round(float(np.ptp(d[m,2*i+1])*1e3))] for i,k in enumerate(list(n)[:6])}; r['input A']=round(float(-d[m,19].mean()),2); s=d[m,13]>6; r['kHz']=round(float((np.diff(s.astype(int))==1).sum()/3),1); res[t]=r
d=R['full load']; m=d[:,0]>d[-1,0]-2e-4; t=(d[m,0]-d[m,0][0])*1e6; fig,a=plt.subplots(3,1,figsize=(7,4.6),sharex=True)
for x,c,l in zip(a,(15,17,13),('IC1 pin 9','IC1 pin 2','Q3/Q4')): x.plot(t,d[m,c],color=B); x.set_ylabel(l)
a[-1].set_xlabel('microseconds'); fig.tight_layout(); fig.savefig(OUT+'/inverter.png',dpi=140)
d=R['start']; fig,a=plt.subplots(figsize=(6,3.2)); q=slice(None,None,20)
for i,(k,c) in enumerate(zip(('raw +22','+15','+5','-15','raw -22'),('#999',D,'#e08a1e',B,'#999'))): a.plot(d[q,0]*1e3,d[q,2*list(n).index(k)+1],color=c,label=k)
a.legend(frameon=False,fontsize=7,loc='center right'); a.set(xlabel='ms after switching on',ylabel='V'); a.set_title('Start with full load',loc='left',fontweight='bold'); fig.tight_layout(); fig.savefig(OUT+'/start.png',dpi=150)
res['start, V at 100 ms']={k:round(float(d[-1,2*i+1]),2) for i,k in enumerate(list(n)[:5])}
json.dump(res,open(OUT+'/results.json','w'),indent=1); [print(k,v) for k,v in res.items()]
