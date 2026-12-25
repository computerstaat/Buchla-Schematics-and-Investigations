import sys,os,json,re
H=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[os.environ.get("KISCH",""),os.path.join(H,"..","tools")]
from netlib import Net,ngspice
from concurrent.futures import ThreadPoolExecutor
import numpy as np, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
plt.rcParams.update({"font.family":"DejaVu Sans","font.size":9,"axes.spines.top":False,"axes.spines.right":False,"axes.grid":True,"grid.alpha":.3})
N=Net(sys.argv[1]); OUT=sys.argv[2]; os.makedirs(OUT,exist_ok=True); P=lambda r,p=1:N.pin[r,str(p)]; res={}
def chan(r): # channel a part belongs to, 0 for shared parts
    m=re.match(r'([A-Z]+)(\d+)',r); k,n=m[1],int(m[2])
    if k in 'JS' and len(k)==1: return n//10 if n<50 else 0
    if n>=500 and n<1000: return 0
    if n>=1000: n//=10
    if k=='Q' and n in(61,62,71,72,81,82,131,132,141,142,151,152): return 1
    return n//100+1
def deck(c,knobs,pulse,sustain=False,cv=0,att=.5):
    skip=[r for r in N.lib if chan(r) not in(0,c)]; k=100*(c-1); po=dict(zip((f'R{1+k}',f'R{3+k}',f'R{5+k}',f'R{7+k}'),knobs)); po.update({f'R{9+k}':att,f'R{27+k}':.5,f'R{48+k}':.5})
    return N.spice(pots=po,switch={f'S{c}1':'1' if sustain else '3',f'S{c}2':'1' if sustain else '3'},skip=skip)+[f".ic v({P(f'Q{2+k}',3)})=0 v({P(f'Q8{1}' if c==1 else f'Q{8+k}1',3)})=0 v({P(f'Q{15+k}1',3)})=0",f"VP {P('J51')} 0 15",f"VN {P('J53')} 0 -15",f"VH {P('J54')} 0 24",f"VI {P(f'J{c}1')} 0 {pulse}",f"VC {P(f'J{c}2')} 0 {cv}",f"RLA {P(f'J{c}3')} 0 100k",f"RLB {P(f'J{c}4')} 0 100k",f"RLC {P(f'J{c}5')} 0 100k",f"RLL {P(f'J{c}6')} 0 1k"]
def run(tag,c,knobs,tstop,pulse='PULSE(0 10 5m 100u 100u 5m 100)',**kw):
    k=100*(c-1); f=f'{OUT}/{tag}'; q=lambda n:f'Q{n+k}'; nodes=[P(f'J{c}3'),P(q(2),3),P(q(8)+'1',3),P(q(15)+'1',3),P(f'J{c}5'),P(q(9),3),P(f'J{c}6'),P(f'J{c}1')]
    e=ngspice(deck(c,knobs,pulse,**kw)+['.option method=gear itl4=100'],f+'.cir',[f'tran {tstop/4000} {tstop} 0 {tstop/2000}',f"wrdata {f}.txt "+' '.join(f'v({n})' for n in nodes)],80); d=np.loadtxt(f+'.txt'); return d[:,0],[d[:,i] for i in range(1,16,2)]
def meas(t,v):
    env,grey=v[0],v[1]; pk=env.max(); on=t[np.argmax(grey>7)]; a=t[np.argmax(env>.1*pk)]; b=t[np.argmax(env>.9*pk)]; hi=np.where(env>.9*pk)[0][-1]; lo=np.where(env>.1*pk)[0][-1]; pu=t[v[4]>7]
    ms=lambda x:round(float(x)*1e3,2)
    return dict(peak_V=round(float(pk),2),rest_V=round(float(env[5]),2),delay_ms=ms(a-on),attack_ms=ms(b-a),hold_ms=ms(t[hi]-b),decay_ms=ms(t[lo]-t[hi]),end_pulse_ms=[ms(pu[0]),ms(pu[-1]-pu[0])] if len(pu) else None)
if __name__=='__main__':
    jobs={'mid':(1,(.5,.5,.5,.5),1.2),'all fast':(1,(1,1,1,1),.05),'slow attack':(1,(1,1,1,.5),.3),'slow decay':(1,(1,1,.5,1),.3),'long delay':(1,(.5,1,1,1),.3),'long duration':(1,(1,.5,1,1),.3)}
    jobs.update({f'channel {c}':(c,(.5,.5,.5,.5),1.2) for c in(2,3,4)})
    kw={'sustain':dict(sustain=True,pulse='PULSE(0 10 5m 100u 100u 150m 100)'),'CV +5':dict(cv=5,att=1),'CV -5':dict(cv=5,att=0)}
    jobs.update({'slowest attack':(1,(1,1,1,0),40),'slowest decay':(1,(1,1,0,1),40)}); jobs.update({'sustain':(1,(1,1,.7,.7),.4),'CV +5':(1,(.5,.5,.5,.5),6),'CV -5':(1,(.5,.5,.5,.5),2.5)})
    with ThreadPoolExecutor(4) as ex: R=dict(zip(jobs,ex.map(lambda t:run(re.sub(r'\W','_',t.replace('+','p').replace('-','m')),*jobs[t],**kw.get(t,{})),jobs)))
    for k,(t,v) in R.items():
        try: res[k]=meas(t,v)
        except Exception as e: res[k]=repr(e)
    fig,A=plt.subplots(4,1,figsize=(7.4,6.4),sharex=True); t,v=R['mid']
    for a,(i,l,c) in zip(A,((1,'GREY: trigger latch','#7f8c8d'),(2,'first ramp (C1)','#2f6db5'),(0,'CV output','#c0392b'),(4,'end pulse','#27864a'))): a.plot(t*1e3,v[i],color=c); a.set_ylabel('V'); a.set_title(l,loc='left',fontsize=9,fontweight='bold')
    A[-1].set_xlabel('ms'); fig.tight_layout(); fig.savefig(OUT+'/timing.png',dpi=150)
    fig,A=plt.subplots(1,2,figsize=(9,2.8))
    for a,k in zip(A,('slow attack','sustain')): t,v=R[k]; a.plot(t*1e3,v[7],color='#bbb',label='pulse in'); a.plot(t*1e3,v[0],color='#c0392b',label='CV output'); a.set_title(k,loc='left',fontweight='bold'); a.set_xlabel('ms'); a.legend(frameon=False,fontsize=7)
    fig.tight_layout(); fig.savefig(OUT+'/examples.png',dpi=150)
    json.dump(res,open(OUT+'/results.json','w'),indent=1); [print(k,v) for k,v in res.items()]
