import sys,os,json,re
H=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[os.environ.get("KISCH",""),os.path.join(H,"..","tools")]
from netlib import Net,ngspice
from concurrent.futures import ThreadPoolExecutor
import numpy as np, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
plt.rcParams.update({"font.family":"DejaVu Sans","font.size":9,"axes.spines.top":False,"axes.spines.right":False,"axes.grid":True,"grid.alpha":.3})
N=Net(sys.argv[1]); OUT=sys.argv[2]; os.makedirs(OUT,exist_ok=True); P=lambda r,p=1:N.pin[r,str(p)]; res={}
SUP=[f"VP {P('J51')} 0 15",f"VN {P('J52')} 0 -15",f"V5 {P('J54')} 0 5"]; num=lambda r:int(re.search(r'\d+',r)[0])
SH2={f'R{200+i}' for i in range(1,60)}|{f'C{200+i}' for i in [*range(1,15),18]}|{f'Q{200+i}' for i in range(1,23)}|{'IC201','IC209'}; FILT={'R303','R304','C303','C304'}; SW={'S1'}; PH2={'R293','R294','R295','R296','R297','C219','Q226','IC210'}
B1={r for r in N.lib if r[0]!='J' and (r[:3]=='VTL' or num(r)<=100) and r!='S1'}; B3={r for r in N.lib if 400<num(r)<600}; OSC={r for r in N.lib if 200<num(r)<303}-SH2-PH2
RING={f'R{i}' for i in [*range(58,97)]}|{'C7','C8','C9','C10','C13','C14','IC3','IC7','IC8','Q1','Q2','VTL1','VTL2'}
keep=lambda *s:set(N.lib)-set().union(*s)-{r for r in N.lib if r[0]=='J'}
F0=(1.1,11,110,1100,11000); TR=(35,40,45,50,55)
def phase(tr,tag,b=400): # phase between the two outputs of a shifter board
    f=f'{OUT}/{tag}'; ngspice(N.spice(pots={f'R{b+n}':1-t for n,t in zip(TR,tr)},skip=keep(B3))+SUP+[f"VI {P('J2')} 0 0 AC 1"],f+'.cir',['ac dec 40 .3 60k',f"wrdata {f}.txt v({P('IC401',6)}) v({P('IC409',6)})"],60)
    d=np.loadtxt(f+'.txt'); a,c=d[:,1]+1j*d[:,2],d[:,4]+1j*d[:,5]; return d[:,0],np.degrees(np.unwrap(np.angle(c/a))),20*np.log10(abs(a)),20*np.log10(abs(c))
def trim():
    ex=ThreadPoolExecutor(4); t=np.full(5,.5)
    for it in range(5): # Newton steps on the five alignment frequencies
        X=[t]+[t+.02*np.eye(5)[i]*(1 if t[i]<.9 else -1) for i in range(5)]; R=list(ex.map(lambda i:phase(X[i],f'tr{i}'),range(6)))
        e=np.array([[np.interp(np.log(g),np.log(r[0]),r[1]) for g in F0] for r in R]); tgt=90*np.sign(np.median(e[0])); J=np.array([(e[i+1]-e[0])/(X[i+1][i]-t[i]) for i in range(5)]).T; t=np.clip(t+np.linalg.lstsq(J,tgt-e[0],rcond=None)[0],0,1)
    return t
def osc(tag,vc,T,fp=0.,sel=None,cp=0.): # oscillator alone; vc: volts at the control jack; cp: control pot (0 or 1)
    f=f'{OUT}/{tag}'; o=[P('IC206',6),P('IC202',6),P('J7') if 0 else P('IC203',6),P('IC211',8),P('IC204',6)]
    ngspice(N.spice(pots=dict(R261=cp,R263=fp,R264=0,R289=SHAPE),skip=keep(OSC|FILT)-{'R301','R302'}|{'R301','R302'})+SUP+[f"VC {P('J10')} 0 {vc}"],f+'.cir',[f'tran {T/4000} {T} 0 {T/8000}',f'wrdata {f}.txt '+' '.join(f'v({n})' for n in o)],100)
    d=np.loadtxt(f+'.txt'); return d[:,0],d[:,1::2].T
SHAPE=.5
def freq(t,v): x=np.flatnonzero((v[:-1]<0)&(v[1:]>=0)); return float((len(x)-1)/(t[x[-1]]-t[x[0]])) if len(x)>2 else 0.
def spec(t,v,fs,fm): # amplitude of a sine at each frequency, over the last fm seconds
    g=np.linspace(t[-1]-fm,t[-1],20001)[:-1]; y=np.interp(g,t,v); return {q:float(abs(np.mean(y*np.exp(-2j*np.pi*q*g)))*2) for q in fs}
def shift(tag,pots,vs,vr,ref=200,sig=1000,T=.12,sw='14'):
    f=f'{OUT}/{tag}'; o=[P('IC5',6),P('IC6',6),P('IC1',14),P('IC2',14)]
    ngspice(N.spice(pots={**PT,**pots},switch=dict(S1=sw),skip=keep(B1-RING,SH2,B3,FILT,SW))+SUP+[f"VS {P('J2')} 0 SIN(0 {vs} {sig})",f"VR {P('J1')} 0 SIN(0 {vr} {ref})"],f+'.cir',[f'tran 10u {T} {T-.05} 10u',f'wrdata {f}.txt '+' '.join(f'v({n})' for n in o)],110)
    d=np.loadtxt(f+'.txt'); return d[:,0],d[:,1::2].T
def ring(tag,pots,vs,vr,ref=200,sig=1000,xf=.5,vc=0,T=.12):
    f=f'{OUT}/{tag}'; o=[P('IC7',6),P('IC8',6)]
    ngspice(N.spice(pots={'R93':xf,'R95':1,**pots},skip=keep(RING,{'R97','R98','C11','C12'}))+SUP+[f"VS {P('J6')} 0 SIN(0 {vs} {sig})",f"VR {P('J5')} 0 SIN(0 {vr} {ref})",f"VC {P('J9')} 0 {vc}"],f+'.cir',[f'tran 10u {T} {T-.05} 10u',f'wrdata {f}.txt '+' '.join(f'v({n})' for n in o)],110)
    d=np.loadtxt(f+'.txt'); return d[:,0],d[:,1::2].T
TV=[(4,6,18,19),(24,26,38,39),(61,63,75,76)] # X to Y offset, Y to X offset, Y offset, X offset
def null(k): # trim one multiplier as the drawing suggests: least leakage of each input alone, and least even harmonics
    n=TV[k]; f=f'{OUT}/null{k}'; ic=f'IC{k+1}'; xi,yi=P(ic,10),P(ic,9); parts={r for r,q in N.lib.items() if r==ic or (r[0]=='R' and num(r) in (range(3,21),range(23,41),(*range(60,78),))[k])}
    X=np.array([0,1,-1,0,0,1,-1.]); Y=np.array([0,0,0,1,-1,1,1.])
    def curr(p):
        r=[]
        for i,(x,y) in enumerate(zip(X,Y)):
            fn=f'{f}_{i}'; ngspice(N.spice(pots={f'R{a}':b for a,b in zip(n,p)},skip=set(N.lib)-parts)+SUP+[f'VQ {P("IC1",15)} 0 15',f'VX {xi} 0 {x}',f'VY {yi} 0 {y}',f'VO {P(ic,14)} 0 0'],fn+'.cir',['op',f'print i(VO) > {fn}.txt'],20); r.append(float(open(fn+'.txt').read().split('=')[1])*1e6)
        r=np.array(r); return np.array([r[0],r[1]-r[2],r[3]-r[4],r[1]+r[2]-2*r[0],r[3]+r[4]-2*r[0]]),r
    p=np.full(4,.5); e0,r0=curr(p)
    for it in range(4):
        e,r=curr(p); J=np.array([(curr(p+.02*np.eye(4)[i])[0]-e)/.02 for i in range(4)]).T; p=np.clip(p+np.linalg.lstsq(J,-e,rcond=None)[0],0,1)
    e,r=curr(p); return dict(zip([f'R{a}' for a in n],map(float,p))),[round(float(x),3) for x in e0],[round(float(x),3) for x in e],round(float((r[5]-r[6])/2),2)
def full(tag,ref,sign,MP,sig=1000,T=.2): # everything except the ring modulator and the oscillator; the latter is replaced by its simulated sine and sign voltage
    f=f'{OUT}/{tag}'; o=[P('IC5',6),P('IC6',6)]
    ngspice(N.spice(pots={**PT,**MP,'R43':.5,'R44':.5},switch=dict(S1='16'),skip=RING|OSC)+SUP+[f"VS {P('J2')} 0 SIN(0 1 {sig})",f"VR {P('J1')} 0 SIN(0 2.54 {ref})",f"VG {P('IC204',6)} 0 {sign}"],f+'.cir',[f'tran 10u {T} {T-.1} 10u',f'wrdata {f}.txt '+' '.join(f'v({n})' for n in o)],110)
    d=np.loadtxt(f+'.txt'); t,v=d[:,0],d[:,1::2].T; return {n:{q:round(a,3) for q,a in spec(t,y,[sig-ref,sig,sig+ref],.1).items()} for n,y in(('SUM',v[0]),('DIFF',v[1]))}
if __name__=='__main__':
    f,p,a,b=phase([.5]*5,'mid'); t5=trim(); f,p2,a2,b2=phase(t5,'trim'); sg=np.sign(np.median(p)); w=(f>20)&(f<16000)
    res['phase trimmers in the middle, 20 Hz to 16 kHz']=[round(float((sg*p)[w].min()),1),round(float((sg*p)[w].max()),1)]; res['phase trimmed']=[round(float((sg*p2)[w].min()),1),round(float((sg*p2)[w].max()),1)]; res['trimmer positions']=[round(float(x),2) for x in t5]; res['gain of the two outputs at 1 kHz, dB']=[round(float(np.interp(1000,f,q)),1) for q in(a2,b2)]
    PT={**{f'R{b_+n}':1-t for b_ in(200,400) for n,t in zip(TR,t5)}}
    ex=ThreadPoolExecutor(4); L=list(ex.map(null,range(3))); 
    for k,(q,e0,e1,g) in enumerate(L): res[f'multiplier {k+1}']=dict(trims={a:round(b,2) for a,b in q.items()},uA_error_before=e0,uA_error_after=e1,uA_per_V2=g)
    MP={**L[0][0],**L[1][0]}; RP=L[2][0]; mid={k:.5 for k in(*MP,*RP)}
    fq=[200,400,800,1000,1200,2000]
    jobs=dict(shift=(shift,('shift',{**MP,'R43':.5,'R44':.5},1,1)),untrim=(shift,('untrim',{**mid,'R43':.5,'R44':.5},1,1)),ring=(ring,('ring',RP,1,1)),ring0=(ring,('ring0',RP,1,1,200,1000,0.)),ring1=(ring,('ring1',RP,1,1,200,1000,1.)))
    J={k:ex.submit(g,*a_) for k,(g,a_) in jobs.items()}; J={k:v.result() for k,v in J.items()}; jobsres=J
    # balance of the two mixers: a scan of R43 and R44
    sc=list(ex.map(lambda x:shift(f'bal{x}',{**MP,'R43':x,'R44':x},1,1),(.2,.35,.65,.8))); S={x:[spec(t,v[i],fq,.05) for i in(0,1)] for x,(t,v) in zip((.2,.35,.5,.65,.8),[*sc[:2],J['shift'],*sc[2:]])}
    res['SUM and DIFF against R43, R44']={x:[[round(s[800],3),round(s[1200],3)] for s in y] for x,y in S.items()}
    for k,(t,v) in J.items():
        for i,n in enumerate(('SUM','DIFF') if 'ring' not in k else ('RING','VARIABLE')): res[f'{k} {n}']={q:round(a_,4) for q,a_ in spec(t,v[i],fq,.05).items()}
    # oscillator
    sh={}
    for x in(.1,.3,.4,.5,.6,.7,.9):
        SHAPE=x; t,v=osc('sh',0,.05,1.); f0=freq(t,v[0]); T0=int(.03*f0)/f0; h=spec(t,v[2],[f0*i for i in range(1,8)],T0); h=list(h.values()); sh[x]=(round(100*float(np.sqrt(sum(q*q for q in h[1:]))/h[0]),1),round(h[0],2))
    res['sine: position of R89, distortion %, amplitude']=sh; SHAPE=min(sh,key=lambda k:sh[k][0]); res['best']=SHAPE
    J=[ex.submit(osc,f'o{i}',*a_) for i,a_ in enumerate(((0,.03,1.),(0,.6,.02),(10,.03,0.),(10,.03,1.,None,1.),(5,.05,0.),(2,.1,0.)))]; O=[j.result() for j in J]
    for n,(t,v) in zip(('knob up','knob at 2 %','control 10 V','both','control 5 V','control 2 V'),O): res['osc '+n]=dict(Hz=round(freq(t,v[0]),1),VF=round(float(v[1].mean()),2),tri=[round(float(v[0].min()),2),round(float(v[0].max()),2)],sine=[round(float(v[2].min()),2),round(float(v[2].max()),2)],sign=round(float(np.median(v[4])),1))
    J=[ex.submit(full,n,ref,sg_,MP) for n,ref,sg_ in(('pos',220,-.5),('neg',130,13.3))]; res['control voltage positive, 220 Hz, 1000 Hz in'],res['control voltage negative, 130 Hz, 1000 Hz in']=[j.result() for j in J]
    json.dump(res,open(OUT+'/results.json','w'),indent=1); [print(k,v_) for k,v_ in res.items()]
    fig,X=plt.subplots(1,1,figsize=(8,2.9)); X.semilogx(f,sg*p,color='#bbb',label='trimmers in the middle'); X.semilogx(f,sg*p2,color='#2f6db5',label='trimmed'); X.axhline(90,color='#c0392b',lw=.7); X.set_ylim(75,105); X.set_xlim(1,40000); X.set_ylabel('degrees'); X.set_xlabel('Hz'); X.legend(frameon=False,fontsize=8); X.set_title('Phase between the two outputs of a phase shifter board',loc='left',fontweight='bold'); plt.tight_layout(); plt.savefig(OUT+'/phase.png',dpi=170); plt.close()
    fig,X=plt.subplots(3,1,figsize=(8,5),sharex=True)
    def sp(ax,t,v,c,title):
        g=np.linspace(t[-1]-.05,t[-1],4001)[:-1]; y=np.abs(np.fft.rfft(np.interp(g,t,v)))/2000; q=np.arange(len(y))*20; ax.bar(q[1:121],y[1:121],width=22,color=c); ax.set_title(title,loc='left',fontweight='bold'); ax.set_ylabel('V')
    t,v=jobsres['shift']; sp(X[0],t,v[0],'#c0392b','SUM OUT: 1000 Hz in, 200 Hz reference'); sp(X[1],t,v[1],'#2f6db5','DIFF OUT'); t,v=jobsres['ring']; sp(X[2],t,v[0],'#2e8b57','RING OUT, same two tones'); X[2].set_xlabel('Hz'); plt.tight_layout(); plt.savefig(OUT+'/spectra.png',dpi=170); plt.close()
    fig,X=plt.subplots(2,1,figsize=(8,3.8),sharex=True); t,v=O[0]; k=t>.02; X[0].plot(t[k]*1e3,v[0][k],color='#888',label='triangle, IC206'); X[0].plot(t[k]*1e3,v[2][k],color='#2f6db5',label='sine, IC203'); X[0].legend(frameon=False,fontsize=8,loc='upper right'); X[1].plot(t[k]*1e3,v[3][k],color='#2e8b57'); X[0].set_title('Internal oscillator at its highest knob setting',loc='left',fontweight='bold'); X[1].set_title('Flip-flop, IC211 pin 8',loc='left',fontweight='bold'); X[1].set_xlabel('ms'); [x.set_ylabel('V') for x in X]; plt.tight_layout(); plt.savefig(OUT+'/osc.png',dpi=170)
