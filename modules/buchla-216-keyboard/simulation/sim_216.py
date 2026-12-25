import sys,os,json,re
H=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[os.environ.get("KISCH",""),os.path.join(H,"..","tools")]
from netlib import Net,ngspice
from concurrent.futures import ThreadPoolExecutor
import numpy as np, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
plt.rcParams.update({"font.family":"DejaVu Sans","font.size":9,"axes.spines.top":False,"axes.spines.right":False,"axes.grid":True,"grid.alpha":.3})
N=Net(sys.argv[1]); OUT=sys.argv[2]; os.makedirs(OUT,exist_ok=True); P=lambda r,p=1:N.pin[r,str(p)]; res={}
SUP=[f"VP {P('J52')} 0 15",f"VM {P('J54')} 0 -15",f"VK {P('J51')} 0 24",'.model TS SW(VT=.5 VH=.1 RON=1k ROFF=1e12)','.model BZ D(BV=6.5 IS=1e-14 RS=50)']
OSCP={'R1','R3','R4','R6','R210','R232','C1','C2','C3','Q1','Q2','IC1'}; num=lambda r:int(re.search(r'\d+',r)[0])
def parts(k): # the parts of one of the first eight keys, or of one of the last three
    n=k-1; g=lambda a,w,i:range(a+w*i,a+w*(i+1))
    if k<9: S=dict(R=g(7,13,n),C=g(4,3,n),D=g(1,3,n),Q=g(3,4,n)); x={f'R{210+k}'}
    else: n=k-9; S=dict(R=g(124,23,n),C=g(28,4,n),D=g(25,2,n),Q=g(41,7,n)); x={f'R{210+k}',f'R{223+n}',f'R{226+n}',f'R{229+n}',f'Q{64+n}'}
    return {f'{a}{i}' for a,r in S.items() for i in r}|x
COM={f'R{i}' for i in(111,112,113,114,115,116,117,118,119,120,121,122,123,222)}|{'Q35','Q36','Q37','Q39','Q40'}; AMPS={r for r in N.lib if (r[0]=='R' and (193<=num(r)<=209 or num(r)==233)) or r in('C41','C42','D31','D32','Q62','Q63','IC2','IC3')}
def osc():
    f=f'{OUT}/osc'; L=N.spice(skip=set(N.lib)-OSCP-parts(1)); a,b,e=P('Q1',2),P('Q2',2),P('Q1',1)
    ngspice(L+SUP+[f'DZ1 {e} {a} BZ',f'DZ2 {e} {b} BZ',f"IK 0 {P('IC1',2)} PULSE(0 1u 10u 1u 1u 20u)"],f+'.cir',['tran .5u 24m 12m .5u',f"wrdata {f}.txt v({a}) v({P('IC1',6)})"],60)
    d=np.loadtxt(f+'.txt'); t,v=d[:,0],d[:,1]; x=np.flatnonzero((v[:-1]<0)&(v[1:]>=0)); return t,v,float((len(x)-1)/(t[x[-1]]-t[x[0]]))
def touch(tag,ks,T,o,pots={},amps=False,step=8): # ks: key -> (touch capacitance in pF, on, off); the oscillator is a sine wave with its simulated level
    f=f'{OUT}/{tag}'; K=set().union(*(parts(k) for k in ks))|COM|(AMPS if amps else set()); X=[f"VO {P('R8',1)} 0 SIN(0 {AMP} {FO})"]
    for k,(c,a,b) in ks.items(): j=P(f'J{k}'); X+=[f'CS{k} {j} 0 8p',f'ST{k} {j} tp{k} ctl{k} 0 TS',f'CT{k} tp{k} 0 {c}p',f'VT{k} ctl{k} 0 PULSE(0 1 {a} 1m 1m {b-a} 99)']
    ngspice(N.spice(pots=pots,skip=set(N.lib)-K)+SUP+X,f+'.cir',[f'tran {step}u {T} 0 {step}u',f'wrdata {f}.txt '+' '.join(f'v({n})' for n in o)],100)
    d=np.loadtxt(f+'.txt'); return d[:,0],d[:,1::2].T
if __name__=='__main__':
    t,v,FO=osc(); AMP=round(float(np.ptp(v)/2),2); res['oscillator']=dict(Hz=round(FO),peak_V=AMP)
    ex=ThreadPoolExecutor(4); key=lambda p:{'R8':p,'R18':.7,'R19':.4}
    O=[P('Q3',3),P('Q4',3),P('Q36',2),P('Q39',3),P('Q40',3),P('Q5',3),P('J14'),P('J15')]
    C=(0,20,40,70,100,150,250,500,1000); J={(c,p):ex.submit(touch,f'c{c}_{p}',{1:(c,.02,9)},.35,O[:6],key(p),False,8) for c in C for p in(.0,.3,.6,1.)}
    st={}
    for (c,p),j in J.items(): t,v=j.result(); k=t>.33; st[c,p]=[round(float(x[k].mean()),2) for x in v]
    for p in(.0,.3,.6,1.): res[f'pressure output against touch capacitance, sensitivity knob {p}']={c:st[c,p][3] for c in C}; res[f'latched at {p}']={c:st[c,p][5]>7 for c in C}; res[f'gate {p}']={c:st[c,p][0] for c in C}
    # keys 1, 2 and 3 in turn, voltage knobs set differently, the two output amplifiers running
    kn={'R8':.3,'R21':.3,'R34':.3,'R18':.8,'R31':.5,'R44':.3,'R19':.2,'R32':.6,'R45':.9}
    seq=ex.submit(touch,'keys',{1:(150,.2,.5),2:(150,.8,1.1),3:(150,1.4,1.7)},2.1,O+[P('Q9',3),P('Q13',3)],kn,True,10)
    k9={p:ex.submit(touch,f'k9{p}',{9:(150,.2,.6)},4,[P('Q42',3),P('C31',1),P('J18'),P('J21')],{'R125':.3,'R146':.0,'R226':p},False,10) for p in(.0,.5,1.)}
    rest={p:ex.submit(touch,f'r9{p}',{9:(0,8,9)},4,[P('C31',1),P('J18')],{'R125':.3,'R146':p,'R226':.0},False,10) for p in(0,.25,.5,.75,1)}
    t,v=seq.result(); av=lambda x,a,b:round(float(x[(t>a)&(t<b)].mean()),2)
    res['keys in turn']={n:dict(pressure=av(v[3],*w),pulse=av(v[4],*w),key1=av(v[5],*w),key2=av(v[8],*w),key3=av(v[9],*w),voltage_A=av(v[6],*w),voltage_B=av(v[7],*w)) for n,w in{'key 1 held':(.45,.49),'released':(.72,.78),'key 2 held':(1.05,1.09),'released again':(1.32,1.38),'key 3 held':(1.65,1.69),'released at the end':(2.0,2.08)}.items()}
    fig,ax=plt.subplots(3,1,figsize=(8.6,5.2),sharex=True)
    ax[0].plot(t,v[3],color='#a33b20',label='pressure'); ax[0].plot(t,v[4],color='#888',lw=1,label='pulse'); ax[1].plot(t,v[5],label='key 1 line'); ax[1].plot(t,v[8],label='key 2 line'); ax[1].plot(t,v[9],label='key 3 line'); ax[2].plot(t,v[6],color='#1f5fa8',label='voltage A'); ax[2].plot(t,v[7],color='#2f7d4f',label='voltage B')
    for a in ax: a.set_ylabel('V'); a.legend(loc='upper right',fontsize=8); [a.axvspan(x,x+.3,color='k',alpha=.07,lw=0) for x in(.2,.8,1.4)]
    ax[2].set_xlabel('seconds'); fig.tight_layout(); fig.savefig(OUT+'/keys.png',dpi=150)
    fig,ax=plt.subplots(1,2,figsize=(8.6,3))
    for p in(.0,.3,.6,1.): ax[0].plot(C,[max(st[c,p][3],0) for c in C],'o-',ms=3,label=f'knob at {p:.0%}')
    ax[0].set_xlim(0,300); ax[0].set_xlabel('touch capacitance, pF'); ax[0].set_ylabel('pressure output, V'); ax[0].legend(fontsize=8)
    for p,j in k9.items():
        t,v=j.result(); ax[1].plot(t,v[2],label=f'1M knob at {round((1-p)*1000)}k'); k=t>.65; pk=v[2][(t>.5)&(t<.6)].mean(); e=v[2][-1]; x=np.flatnonzero(k&(v[2]<e+(pk-e)*.37)); res[f'key 9 with the 1M knob at {p:.0%}']=dict(top=round(float(pk),2),after_4s=round(float(e),2),pulse=round(float(v[3][(t>.5)&(t<.6)].mean()),2),fall_to_37pc_s=round(float(t[x[0]]-.6),3) if len(x) else None)
    ax[1].set_xlabel('seconds'); ax[1].set_ylabel('voltage out 9, V'); ax[1].legend(fontsize=8); fig.tight_layout(); fig.savefig(OUT+'/touch.png',dpi=150)
    res['voltage out 9 at rest against the 10k knob']={p:round(float(j.result()[1][1][-1]),2) for p,j in rest.items()}
    json.dump(res,open(OUT+'/results.json','w'),indent=1); [print(k,v_) for k,v_ in res.items()]
