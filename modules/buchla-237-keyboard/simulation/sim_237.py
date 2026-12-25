import sys,os,json
H=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[os.environ.get("KISCH",""),os.path.join(H,"..","tools")]
from netlib import Net,ngspice
from concurrent.futures import ThreadPoolExecutor
import numpy as np, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
plt.rcParams.update({"font.family":"DejaVu Sans","font.size":9,"axes.spines.top":False,"axes.spines.right":False,"axes.grid":True,"grid.alpha":.3})
N=Net(sys.argv[1]); N.ttl=True; OUT=sys.argv[2]; os.makedirs(OUT,exist_ok=True); P=lambda r,p=1:N.pin[r,str(p)]; res={}
SUP=[f"V1 {P('J902')} 0 15",f"V2 {P('J905')} 0 -15",f"V3 {P('J903')} 0 5",f"V4 {P('J901')} 0 24",f"V5 {P('IC104',4)} 0 -5"]
num=lambda r:int(''.join(c for c in r if c.isdigit()))
PRE={r for r in N.lib if r[0]!='J' and 801<=num(r)<900}; PSU={'D40','D41'}; KEYS={f'S{k}' for k in range(1,38)}
def V(o): return {f'{r}{100+o+n}' for r,ns in(('R',range(59,78)),('C',(5,6)),('D',(3,4)),('IC',range(7,14))) for n in ns}
VOICE=[V(0)|{'Q104','Q105'},V(200)|{'Q106','Q107'},V(400)|{'Q108','Q109'}]
KN=Net(sys.argv[1]); KN.ttl=True; KN.spice(skip={'PC801'}|{f'LA{i}' for i in range(801,808)}); KN._pure-={KN.pin[p] for p in(('IC40','1'),('IC40','3'),('IC40','5'),('IC40','9'),('IC40','11'),('IC40','13'),('IC41','1'))} # for key(): number inputs driven by sources
def run(tag,skip,extra,ctl,o,pots={},sw={},t=280,N=N):
    f=f'{OUT}/{tag}'; ngspice(N.spice(pots=pots,switch=sw,skip=set(skip)|PSU)+SUP+extra,f+'.cir',[ctl,f'wrdata {f}.txt '+' '.join(f'v({n})' for n in o)],t); d=np.loadtxt(f+'.txt',ndmin=2); return d[:,0],d[:,1::2].T
O=dict(clock=P('IC1',11),strobe=P('IC2',8),reset=P('IC4',6),closed=P('IC9',15),transfer=P('IC2',3),hold=P('IC17',9),sum=P('IC122',6),note=P('IC123',6),all=P('J109'),noteout=P('J108'),allpulse=P('J107'),vel=P('J110'),v1=P('J112'),p1=P('J111'),vel1=P('J113'),v2=P('J115'),p2=P('J114'),v3=P('J118'),p3=P('J117'),ten=P('IC124',6)); N.probe=set(O.values())
def play(voice,keys,T,length='4'): # one of the three voices at a time, to keep it short; keys: (key 1..37, leaves the top contact at ms, reaches the bottom contact at ms, leaves it at ms)
    used={k[0] for k in keys}; skip=PRE|{f'S{k}' for k in used}|set().union(*(x for i,x in enumerate(VOICE,1) if i!=voice)); J={1:'J111',2:'J114',3:'J117'}[voice]
    X=[f"RL{j} {P(j)} 0 100k" for j in('J107',J)]+['.model TS SW(VT=.5 VH=.1 RON=.1 ROFF=1e12)']
    for k,a,b,c in keys: X+=[f"VU{k} u{k} 0 PULSE(1 0 {a}m 1u 1u {c+b-a-a}m 1)",f"VD{k} w{k} 0 PULSE(0 1 {b}m 1u 1u {c-b}m 1)",f"SU{k} {P(f'S{k}',2)} {P(f'S{k}',1)} u{k} 0 TS",f"SD{k} {P(f'S{k}',2)} {P(f'S{k}',3)} w{k} 0 TS"]
    o=[k for k in O if k[0] not in 'vp' or k=='vel' or k[-1]==str(voice)]; o=[k for k in o if k!='vel1']; sw={f'S{k}':'1' for k in range(1,38)}; sw['SW101']=length
    t,v=run(f'voice{voice}',skip,X,f'tran 2u {T}m 0 4u uic',[O[k] for k in o],{},sw,500); return t*1e3,dict(zip(o,v))
def key(n): # static voltages for key n (1..37 are on the 237, up to 61 on the 238): scan number set by hand
    n-=1; bits=dict(zip(('IC40.1','IC40.3','IC40.5','IC40.9','IC40.11','IC40.13','IC41.1'),[n%12>>b&1 for b in range(4)]+[n//12>>b&1 for b in range(3)]))
    keep={'IC40','IC41','IC119','IC120','IC121','IC122','IC123','IC124','R101','R102','R103','R104','R105','R106','C101'}|{f'R{i}' for i in[*range(107,120),*range(124,134)]}|{f'Q{i}' for i in range(112,121)}
    X=[f"VB{i} {P(*k.split('.'))} 0 {3.6 if b else .1}" for i,(k,b) in enumerate(bits.items())]
    return [round(float(x[-1]),4) for x in run(f'key{n}',set(N.lib)-keep,X,'tran 1u 400u 0 1u uic',[P('IC122',6),P('IC123',6),P('IC124',6)],N=KN)[1]]
def velocity(c): # velocity code 0 (fast) to 7 (slow) on the outputs of IC14
    keep={'IC106','IC105','D102','R151','R152','R153','R154','R155','R156','R157','R158'}
    X=[f"VB{i} {P('IC106',p)} 0 {3.6 if c>>i&1 else .1}" for i,p in enumerate((1,3,5))]+[f"VG {P('IC106',2)} 0 3.6",f"RL {P('J110')} 0 100k"]
    return round(float(run(f'vel{c}',set(N.lib)-keep,X,'tran 1u 400u 0 1u uic',[P('J110')]*2)[1][0][-1]),3)
def fixed(k): # preset k = 1..6 switched on: fixed interval and tuned voltage with the knob at its ends
    keep={r for r in PRE if r[0] in 'RID' or r in('D813','D814')}-{'PC801'}-{f'D{i}' for i in range(801,813)}-{f'R{800+8*j+i}' for j in range(6) for i in(3,5,6,7,8)}-{'R865','R866','R867','R868','R869','R870','R871','IC811','D815','D816','IC801','IC802','IC803'}
    X=[f"VB{i} {P('IC804',p)} 0 {.1 if i==k-1 else 3.6}" for i,p in enumerate((5,9,3,1,11,13))]+[f"RL1 {P('J808')} 0 100k",f"RL2 {P('J809')} 0 100k"]
    return [[round(float(x[-1]),3) for x in run(f'fix{k}_{w}',set(N.lib)-keep,X,'tran 1u 2m 0 5u uic',[P('J809'),P('J808')],{f'R{801+8*j}':w for j in range(6)})[1]] for w in(0.,.5,1.)]
def presets(): # the six preset switches pressed one after the other, 20 ms apart, 12 ms each
    keep=(PRE|{'IC808','IC809','IC810'})-{'PC801','R868','R869','R870','R871','IC811','D815','D816','LA807'}-{f'SW{i}' for i in range(801,807)}
    X=['.model TS SW(VT=.5 VH=.1 RON=.1 ROFF=1e12)',f"RL1 {P('J808')} 0 100k",f"RL2 {P('J809')} 0 100k",f"RL3 {P('J807')} 0 100k",f"RL4 {P('J801')} 0 100k"]
    X+=['VPU pu 0 PULSE(1 0 20u 1u 1u 9 99)',f"SPU {P('Q806',3)} 0 pu 0 TS"] # equal gates would oscillate without end at power-up, so one is held for 20 us
    for k,p in enumerate((1,2,3,4,5,6,1)): X+=[f"VS{k} s{k} 0 PULSE(0 1 {5+20*k}m 1u 1u 12m 999)",f"SS{k} {P(f'SW80{p}',1)} {P(f'SW80{p}',2)} s{k} 0 TS"]
    o=[P('J809'),P('J808'),P('J807'),P('J801')]+[P(f'Q80{k}',3) for k in range(1,7)]+[P('SW801',1)]
    return run('presets',set(N.lib)-keep,X,'tran 5u 145m 0 20u uic',o,{f'R{801+8*j}':w for j,w in enumerate((.9,.75,.6,.45,.3,.15))})
def pressure(Rp): # photocell resistance in ohms
    return round(float(run(f'press{int(Rp)}',set(N.lib)-{'R868','R869','R870','R871','IC811','D815'},[f"RP {P('PC801',1)} {P('PC801',2)} {Rp}",f"RL {P('J810')} 0 100k"],'tran 1u 1m 0 5u uic',[P('J810')]*2,{'R868':1.})[1][0][-1]),2)
KEYS_=[(1,8,16,46),(8,14,40,64),(20,23,27,60),(37,34,38,52)]
if __name__=='__main__':
    ex=ThreadPoolExecutor(3); S=ex.submit
    big=[S(play,i,KEYS_,72) for i in(1,2,3)]; pre=S(presets); ks=[*range(1,38),49,61]; kv={n:S(key,n) for n in ks}; ve=[S(velocity,c) for c in range(8)]; fx=[S(fixed,k) for k in range(1,7)]; pr={r:S(pressure,r) for r in(1e6,3e5,1e5,5e4,3e4,1e4)}
    K={n:j.result() for n,j in kv.items()}; k=list(range(1,38)); a=np.array([K[n][0] for n in k]); g=np.polyfit(k,a,1)
    res['keyboard voltage at IC122: key 1, 13, 25, 37']=[K[n][0] for n in(1,13,25,37)]; res['same, keys 49 and 61 (model 238 only)']=[K[49][0],K[61][0]]
    res['volts per key, largest error from a straight line (mV)']=[round(float(g[0]),4),round(float(np.abs(np.polyval(g,k)-a).max()*1e3),1)]
    res['note voltage at IC123: C, C#, F, B']=[K[n][1] for n in(1,2,6,12)]; res['constant voltage IC124, knobs in the middle']=K[1][2]
    res['velocity output for codes 0 (fast) to 7 (slow)']=[j.result() for j in ve]; F=[j.result() for j in fx]
    res['fixed interval output, presets 1 to 6']=[f[0][0] for f in F]; res['tuned output with the knob at one end, middle, other end']=[w[1] for w in F[0]]
    res['pressure output by photocell resistance']={f'{int(r/1e3)}k':j.result() for r,j in pr.items()}
    t,p=pre.result(); t=t*1e3; at=lambda x,i:round(float(p[i][np.searchsorted(t,x)]),2)
    res['presets pressed 1 to 6: fixed, tuned, which one is on']=[[at(15+20*i,0),at(15+20*i,1),[n for n in range(1,7) if at(15+20*i,3+n)<1]] for i in range(6)]
    res['preset pulse: peak, while pressed, released']=[round(float(p[3][t<20].max()),1),at(15,3),at(24,3)]
    R=[j.result() for j in big]; at_=lambda x:R[int(x[-1])-1 if x[-1] in '123' else 0]; pick=lambda x:(at_(x)[0],at_(x)[1][x])
    med=lambda x,a,b:(lambda t,y:round(float(np.median(y[(t>a)&(t<b)])),2))(*pick(x)); up=lambda x,l=1.5:(lambda t,y:t[1:][(y[:-1]<l)&(y[1:]>=l)])(*pick(x)); dn=lambda x,l=1.5:(lambda t,y:t[1:][(y[:-1]>=l)&(y[1:]<l)])(*pick(x))
    c=up('clock'); r=up('reset'); d=np.diff(c); T=up('transfer'); E=dn('transfer'); E=E[E>T[0]]
    res['clock']=dict(step_us=round(float(np.median(d))*1e3,1),one_scan_ms=round(float(np.median(np.diff(r))),2),strobe_us=round(float(np.median([dn('strobe')[dn('strobe')>x][0]-x for x in up('strobe')[5:60]]))*1e3,1),steps=len(c),strobes=len(up('strobe')))
    res['new keys found at ms']=[round(float(x),2) for x in T]; res['transfer pulse ms']=round(float(np.median(E[:len(T)]-T)),2)
    res['voices']={f'voice {i}':dict(voltage=med('v'+i,68,71.5),pulse_starts=[round(float(x),2) for x in up('p'+i,10)],pulse_ends=[round(float(x),2) for x in dn('p'+i) if x>1],peak=round(float(pick('p'+i)[1].max()),1),held=(lambda y:round(float(np.median(y[(y>3)&(y<9)])),1))(pick('p'+i)[1])) for i in '123'}
    res['all-notes outputs after each new key: S8-8, S7-8, velocity']=[[med(x,e+.5,e+1.5) for x in('all','noteout','vel')] for e in E[:len(T)]]
    json.dump(res,open(OUT+'/results.json','w'),indent=1); [print(a,b) for a,b in res.items()]
    fig,ax=plt.subplots(7,1,figsize=(8.6,5.6),sharex=True); L=(('transfer','transfer'),('all','S8-8\nkey voltage'),('vel','S8-9\nvelocity'),('p1','pulse 1'),('p2','pulse 2'),('p3','pulse 3'),('v1','voltages\n1, 2, 3'))
    for a,(k_,nm) in zip(ax,L):
        a.plot(*pick(k_),lw=.9,color='#1f5fa8'); a.set_ylabel(nm+', V',fontsize=6.5); a.set_xlim(0,72)
        for n,(q,u,b,o) in enumerate(KEYS_): a.axvspan(b,o,ymin=n/4,ymax=(n+1)/4,color=('#c0392b','#e0a030','#3a8a5a','#7a5aa8')[n],alpha=.13,lw=0)
    ax[-1].plot(*pick('v2'),lw=.9,color='#e0a030'); ax[-1].plot(*pick('v3'),lw=.9,color='#3a8a5a'); ax[-1].set_xlabel('milliseconds (coloured bands: keys 1, 8, 20 and 37 are down, from bottom to top)'); fig.tight_layout(); fig.savefig(OUT+'/voices.png',dpi=150); plt.close()
    fig,ax=plt.subplots(1,3,figsize=(8.6,2.9)); ax[0].plot(k,[K[n][0]*1.6807-6.81 for n in k],'.',ms=4,label='S8-8, all notes'); ax[0].plot(k,[K[n][0]*1.6667-.6667*K[n][2] for n in k],'.',ms=4,label='voices 1 to 3'); ax[0].set_xlabel('key'); ax[0].set_ylabel('V'); ax[0].legend(fontsize=7)
    ax[1].step(range(8),res['velocity output for codes 0 (fast) to 7 (slow)'],where='mid'); ax[1].set_xlabel('scans between top and bottom contact'); ax[1].set_ylabel('velocity output, V')
    t,p=pre.result(); ax[2].plot(t*1e3,p[0],lw=1,label='fixed interval'); ax[2].plot(t*1e3,p[1],lw=1,label='tuned'); ax[2].set_xlabel('ms, presets 1 to 6, then 1'); ax[2].legend(fontsize=7); fig.tight_layout(); fig.savefig(OUT+'/static.png',dpi=150)
