import sys,os,json
H=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[os.environ.get("KISCH",""),os.path.join(H,"..","tools")]
from netlib import Net,ngspice
from concurrent.futures import ThreadPoolExecutor
import re,numpy as np, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
plt.rcParams.update({"font.family":"DejaVu Sans","font.size":9,"axes.spines.top":False,"axes.spines.right":False,"axes.grid":True,"grid.alpha":.3})
N=Net(sys.argv[1]); OUT=sys.argv[2]; os.makedirs(OUT,exist_ok=True); P=lambda r,p=1:N.pin[r,str(p)]; res={}
def half(r):
    k,n=re.match(r'([A-Z]+)(\d+)',r).groups(); n=int(n)
    if k=='J': return 0 if n<10 or n>50 else n//10
    if k=='D' and n>100: return n//100
    if k in 'RC': return 0 if n in(*range(1,22),78,80,81) or k=='C' and (n<9 or n in(21,25,26)) else 1 if n<100 else 2
    lo,sp=dict(IC=(5,8),Q=(2,10),D=(2,5),VT=(1,2))[k]; return 0 if n<lo else 1 if n<lo+sp else 2
SUP=[f"VP {P('J51')} 0 15",f"VN {P('J53')} 0 -15",f"VL {P('J54')} 0 12",f"VH {P('J55')} 0 24"]
# D1 is taken as 6 V behind 50 ohms; noise of the selected zener, put in as a voltage source of 1.2 mV rms; the level is assumed
NOISE=f"VZ {P('D1',1)} zz 6\nRZZ zz {P('D1',2)} 50\nIN 0 {P('D1',2)} dc 0 trnoise(8u 150u 0 0)"
def part(r,h): # 'a' sample and hold, 'b' fluctuating voltage, '' the sawtooth oscillator that both need
    k,n=re.match(r'([A-Z]+)(\d+)',r).groups(); n=int(n); k1=h-1
    if k=='J' or k=='D' and n>100: return 'a' if n%10<3 else 'b'
    n-=k1*dict(R=100,C=100,IC=8,Q=10,D=5,VT=2)[k]; a,b=dict(R=(29,53),C=(10,15),IC=(7,11),Q=(2,5),D=(2,5),VT=(0,0))[k]; return '' if n<a else 'a' if n<b else 'b'
def full(go,fn,tstop): # the noise is different in every run, and now and then ngspice gives up on it: try again
    for i in range(6):
        if os.path.exists(fn): os.remove(fn)
        go()
        if os.path.exists(fn):
            d=np.loadtxt(fn)
            if d[-1,0]>.99*tstop: return d
    raise SystemExit(f'{fn}: no complete run')
_B=[]
def bits(): # the long runs are fed with a recording of the noise at IC4, made with the noise section alone
    if not _B:
        f=OUT+'/bits'; d=full(lambda:ngspice(N.spice(skip=[r for r in N.lib if half(r) or r in('IC3','D1')])+SUP+[NOISE],f+'.cir',['tran 2e-4 4.2 0 4e-4',f"wrdata {f}.txt v({P('IC4',6)})"],60),f+'.txt',4.2); t=np.arange(.1,4.2,5e-4); v=np.interp(t,d[:,0],d[:,1]); _B.append('VB '+P('IC4',6)+' 0 PWL('+'\n+ '.join(f'{x-.1:.5f} {y:.2f}' for x,y in zip(t,v))+')')
    return _B[0]
def sim(tag,h,tstop,step,nodes,extra=(),leave='',**kw):
    f=f'{OUT}/{tag}'; skip=[r for r in N.lib if half(r)==3-h or (half(r)==h and part(r,h) in(leave,)) or r in('IC3','D1') or leave=='a' and half(r)==0 and r[0] in 'QI' or leave=='a' and r=='R21']
    d=full(lambda:ngspice(N.spice(skip=skip,**kw)+SUP+([bits()] if leave=='a' else [NOISE])+list(extra)+['.option method=gear itl4=300'+(' reltol=.003 abstol=10n vntol=20u' if leave=='a' else '')],f+'.cir',[f'tran {step} {tstop} 0 {step*2}'+' uic',f'wrdata {f}.txt '+' '.join(f'v({n})' for n in nodes)],110),f+'.txt',tstop)
    return d[:,0],[d[:,1+2*i] for i in range(len(nodes))]
def names(h):
    k=h-1; return dict(saw=P(f'IC{5+8*k}',6),bits=P('IC4',6),pulse=P(f'IC{7+8*k}',6),held=P(f'IC{9+8*k}',6),sh=P(f'J{h}2'),gate=P(f'Q{5+10*k}',3),ramp=P(f'Q{6+10*k}',2),smp=P(f'IC{11+8*k}',6),cv=P(f'J{h}4'))
PU=lambda h,per:f"VI {P(f'J{h}1')} 0 PULSE(0 10 .03 10u 10u 5m {per})"
def stored(h,corr): return sim(f'stored{h}_{int(corr*100)}',h,1.5,2e-5,[names(h)[x] for x in('saw','bits','pulse','held','sh')],[PU(h,.05)],leave='b',pots={f'R{46+100*(h-1)}':corr,f'R{65+100*(h-1)}':0})
def flux(h,rate,T): return sim(f'flux{h}_{int(rate*100)}',h,T,1e-4,[names(h)[x] for x in('gate','ramp','smp','cv','saw')],[f"VC {P(f'J{h}3')} 0 0"],leave='a',pots={f'R{65+100*(h-1)}':rate})
def ac():
    o=[P('J1'),P('J2'),P('J3')]; f=OUT+'/ac'; log=ngspice(N.spice(skip=[r for r in N.lib if half(r) or r=='D1'])+SUP+[NOISE.replace('dc 0 trnoise(8u 150u 0 0)','dc 0 ac 1u')],f+'.cir',['op','print '+' '.join(f'v({n})' for n in(P('Q1',2),P('Q1',1),P('Q1',3),*o)),'ac dec 40 10 20k',f'wrdata {f}.txt '+' '.join(f'vdb({n})' for n in o)],60); d=np.loadtxt(f+'.txt')
    res['Q1 base, emitter, collector; outputs']=[round(float(x),2) for x in re.findall(r'^v\(\S+\) = (\S+)',log,re.M)]; F,Y=d[:,0],[d[:,1+2*i] for i in range(3)]; res['level against 1 kHz, dB']={n:{q:round(float(np.interp(q,F,y)-np.interp(1000,F,y)),1) for q in(50,100,300,3000,10000)} for n,y in zip(('HIGH','LOW','FLAT'),Y)}; return F,Y
def edges(t,v,th): i=np.where((v[1:]>th)&(v[:-1]<=th))[0]; return t[i]
if __name__=='__main__':
    want=sys.argv[3:] or ['ac','s1','s50','s0','s2','f25','f50','f100','g50']
    J={'ac':ac,'s0':lambda:stored(1,0),'s50':lambda:stored(1,.5),'s1':lambda:stored(1,1),'s2':lambda:stored(2,0),'f25':lambda:flux(1,.25,4),'f50':lambda:flux(1,.5,4),'f100':lambda:flux(1,1,4),'g50':lambda:flux(2,.5,4)}
    if any(k[0] in 'fg' for k in want): bits()
    with ThreadPoolExecutor(4) as ex: R=dict(zip(want,ex.map(lambda k:J[k](),want)))
    for k in want:
        if k=='ac': continue
        t,v=R[k]
        if k[0]=='s':
            saw=edges(t,v[0],4); pu=edges(t,v[2],0); at=[np.interp(p+.02,t,v[3]) for p in pu if p+.02<t[-1]]; so=[np.interp(p+.02,t,v[4]) for p in pu if p+.02<t[-1]]
            res[k]=dict(saw_Hz=round(len(saw)/t[-1]),saw_V=[round(float(x),2) for x in np.percentile(v[0],[1,99])],samples=len(at),held_V=[round(float(f(at)),2) for f in(min,max)],mean_step=round(float(np.abs(np.diff(at)).mean()),2),out_V=[round(float(f(so)),2) for f in(min,max)],gain=round(float(np.polyfit(at,so,1)[0]),2),pulse_us=round(float(((v[2]>0)[:-1]*np.diff(t)).sum()/len(pu))*1e6))
        else:
            e=edges(t,v[0],0); b=t>t[-1]*.3; res[k]=dict(clock_Hz=round(float(1/np.median(np.diff(e))),2) if len(e)>2 else len(e),gate_ms=round(float(((v[0]>0)[:-1]*np.diff(t)).sum()/max(1,len(e)))*1e3,2),ramp_V=[round(float(f(v[1][b])),1) for f in(min,max)],sampled_V=[round(float(f(v[2][b])),1) for f in(min,max)],cv_V=[round(float(f(v[3][b])),1) for f in(min,max)])
    if len(want)>8:
        fig,A=plt.subplots(1,1,figsize=(8,3))
        for n,y,c in zip(('HIGH','LOW','FLAT'),R['ac'][1],('#c0392b','#2f6db5','#27864a')): A.semilogx(R['ac'][0],y-R['ac'][1][0][80],color=c,label=n)
        A.set_xlabel('Hz'); A.set_ylabel('dB'); A.legend(frameon=False); A.set_title('Response from the noise transistor to the three noise outputs',loc='left',fontweight='bold'); fig.tight_layout(); fig.savefig(OUT+'/noise.png',dpi=150)
        fig,A=plt.subplots(3,1,figsize=(8,6)); t,v=R['s0']; b=t<.12; A[0].plot(t[b]*1e3,v[0][b],color='#888',lw=.8,label='noisy sawtooth'); A[0].plot(t[b]*1e3,v[3][b],color='#c0392b',label='held voltage'); A[0].set_title('Sampling the sawtooth, a pulse every 50 ms',loc='left',fontweight='bold')
        for k,c,l in(('s0','#c0392b','knob at random'),('s50','#d98c00','knob in the middle'),('s1','#2f6db5','knob at hold')): A[1].plot(R[k][0],R[k][1][4],color=c,label=l)
        A[1].set_title('STORED RANDOM OUT',loc='left',fontweight='bold')
        for k,c,l in(('f100','#c0392b','rate knob full'),('f50','#27864a','rate knob at half')): A[2].plot(R[k][0],R[k][1][3],color=c,label=l)
        A[2].set_title('CV OUT',loc='left',fontweight='bold'); A[2].set_xlabel('s'); [(a.legend(frameon=False,fontsize=7,loc='upper right'),a.set_ylabel('V')) for a in A]; fig.tight_layout(); fig.savefig(OUT+'/voltages.png',dpi=150); json.dump(res,open(OUT+'/results.json','w'),indent=1)
    for k,x in res.items(): print(k,x)
