import sys,os,json
H=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[os.environ.get("KISCH",""),os.path.join(H,"..","tools")]
from netlib import Net,ngspice
from concurrent.futures import ThreadPoolExecutor
import numpy as np, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
plt.rcParams.update({"font.family":"DejaVu Sans","font.size":9,"axes.spines.top":False,"axes.spines.right":False,"axes.grid":True,"grid.alpha":.3})
N=Net(sys.argv[1]); N.ttl=True; OUT=sys.argv[2]; os.makedirs(OUT,exist_ok=True); P=lambda r,p=1:N.pin[r,str(p)]; res={}
SUP=[f"V1 {P('IC3',7)} 0 15",f"V2 {P('IC3',4)} 0 -15",f"V3 {P('IC17',14)} 0 5"]; PSU={'R208','R209','R210','C201','C202','C203'}
PORTA={'IC13','IC14','IC15','VT1','C3','D2'}|{f'R{i}' for i in(32,33,34,35,36,37,38,39,40,41,42,96,331,332,341)}
def run(tag,skip,extra,ctl,o,pots={},sw={},t=280):
    f=f'{OUT}/{tag}'; ngspice(N.spice(pots=pots,switch=sw,skip=set(skip)|PSU|{'R201','R202'})+SUP+extra,f+'.cir',[ctl,f'wrdata {f}.txt '+' '.join(f'v({n})' for n in o)],t); d=np.loadtxt(f+'.txt',ndmin=2); return d[:,0],d[:,1::2].T
O=dict(ic30=P('IC30',6),sig=P('J113'),status=P('IC10',5),new=P('IC27',4),hold=P('IC5',10),ramp=P('J112'),keyv=P('J202'),pulse=P('J211'),press=P('J214'),ic29=P('IC29',6),clock=P('IC18',1),gate=P('IC5',12),sel1=P('IC5',6),sel2=P('IC5',4),sel3=P('IC5',8),a0=P('IC18',11),a4=P('IC19',11),top=P('IC29',2),line=P('R112',2)); N.probe=set(O.values())
WIRE=[f"RW {P('R53')} 0 1"] # free end of the trimmer to 0 V, see the document
def scan(tag,line,C,on,off,T,trim=.54,wire=True): # finger of C pF at a key plate between two times (ms); 10 pF of stray capacitance at every plate; 1 Mohm load at the pulse output
    X=[f"CS{k} {P(f'J{300+k}')} 0 10p" for k in range(1,33)]+[f"RL {P('J211')} 0 100k"]+(WIRE if wire else [])
    if C: X+=['.model TS SW(VT=.5 VH=.1 RON=1k ROFF=1e12)',f"ST {P(f'J{300+line}')} tp ct 0 TS",f'CT tp 0 {C}p',f'VT ct 0 PULSE(0 1 {on}m 1u 1u {off-on}m 1)']
    t,v=run(tag,PORTA,X,f'tran .5u {T}m 0 1u uic',list(O.values()),{'R53':trim}); return t*1e3,dict(zip(O,v))
def dac(a,oct_=0,preset=None): # static keyboard voltage for address a; oct_: number of octave resistors that are on
    on=[oct_>=2,oct_>=1,a&1,a&2,a&4,a&24,a&16,(a&24)==24]; keep={'R8','R9','R10','R11','R12','R13','R309','R310','IC2','IC3'}|{f'R{i}' for i in range(14,22)}|{f'Q{i}' for i in range(1,9)}
    X=[f"VB{i} b{i} 0 {3.6 if x else .2}\nRB{i} b{i} {P(f'Q{i+1}',2)} 2k" for i,x in enumerate(on)]+[f"VS {P('SW1',3)} 0 {preset or 0}"]
    return round(float(run(f'dac{a}_{oct_}_{preset}',set(N.lib)-keep,X,'op',[P('J112')]*2)[1][0][0]),3)
def porta(knob,cv): # the held voltage jumps from 2 to 5 V
    t,v=run(f'porta{knob}_{cv}',set(N.lib)-PORTA,[f"VK {P('R331')} 0 PULSE(2 5 1 1m 1m 50 99)",f"VC {P('J5')} 0 {cv}"],'tran 2m 6 0 2m',[P('J201')]*2,{'R38':knob}); y=v[0]; a=y[np.searchsorted(t,.95)]; b=y[-1]; z=(y-a)/3
    c=lambda f:float(t[np.argmax((z>f)&(t>1))]) if (z>f).any() else None; h=c(.9); return dict(before=round(float(a),2),to_90_percent_s=round(h-1,3) if h else 'more than 5',at_the_end=round(float(b),2)),t,y
if __name__=='__main__':
    ex=ThreadPoolExecutor(4); S=ex.submit
    m=S(scan,'press',12,150,1.7,4.2,7.6); sw={k:S(scan,f'switch{k}',29+k,150,1.5,9,3.1) for k in(1,2,3)}; cs={c:S(scan,f'finger{c}',12,c,0,9,2.) for c in(0,20,40,60,100,200,300)}; asd=S(scan,'asdrawn',12,0,0,9,1.,1.,False)
    dv={a:S(dac,a) for a in range(32)}; dx={k:S(dac,1,*k) for k in((1,None),(2,None),(0,5),(0,10))}; pt={k:S(porta,*k) for k in((0.,0),(.02,0),(.05,0),(.1,0),(1.,0),(0.,10))}
    t,v=m.result(); med=lambda x,a,b:float(np.median(x[(t>a)&(t<b)])); edge=lambda x,l=1.5:t[1:][(x[:-1]<l)&(x[1:]>=l)]; e=edge(v['a4']); c=edge(v['clock']); c=c[c>1]
    res['clock']=dict(clock_kHz=round((len(c)-1)/(c[-1]-c[0]),1),one_scan_ms=round(float(np.diff(e).mean()),3),one_line_us=round(float(np.diff(e).mean())/32*1e3,1))
    n=edge(v['new']); n=n[n>.5]; st=edge(v['status']); st=st[st>.5]
    res['key 12, touched 1.7 ms to 4.2 ms']=dict(new_key_pulses=[round(float(x),2) for x in n],new_key_width_us=round(float(np.sum(np.diff(t)*((v['new']>1.5)&(t>.5))[:-1]))*1e3,1),status_seen_in_scans=len(st),signal_idle=round(med(v['sig'],1.,1.6),2),signal_touched=round(float(v['sig'][(t>2.6)&(t<4.1)].max()),1),key_voltage_first=round(med(v['keyv'],n[0]+.05,n[0]+.1),3),key_voltage_one_scan_later=round(med(v['keyv'],n[0]+1.6,n[0]+1.7),3),key_voltage_end=round(med(v['keyv'],7,7.5),3),
        pulse=dict(before=round(med(v['pulse'],1.,1.6),2),peak=round(float(v['pulse'][t>1.7].max()),1),while_held=round(med(v['pulse'],3.3,4.),2),end=round(med(v['pulse'],7.2,7.5),2),falls_at_ms=round(float(t[(t>4.3)&(v['pulse']<2)][0]),2)),pressure=dict(before=round(med(v['press'],1,1.6),2),highest=round(float(v['press'][t>1.7].max()),2)))
    def q(k): T_,x=sw[k].result(); return [round(float(x[s][-1]),1) for s in('sel1','sel2','sel3')]
    res['preset switch touched: select 1, 2, 3']={k:q(k) for k in sw}
    F={}
    for k,j in cs.items(): T_,x=j.result(); h=T_>1; F[k]=[round(float(x['sig'][h].max()),2),round(float(x['press'][h].max()),2),bool((x['status'][h]>1.5).any())]
    res['finger pF: signal, pressure, seen as touched']=F
    T_,x=asd.result(); res['signal at rest with the free end of R53 open and the trimmer at its lowest end']=round(float(np.median(x['sig'][T_>.7])),2)
    res['keyboard voltage by address']={a:j.result() for a,j in dv.items()}; res['address 1 with one octave, two octaves, preset 5 V, preset 10 V']=[j.result() for j in dx.values()]
    d=[res['keyboard voltage by address'][a] for a in range(32)]; g=np.polyfit(range(32),d,1); res['volts per key, largest error from a straight line (mV)']=[round(float(g[0]),4),round(float(np.abs(np.polyval(g,range(32))-d).max()*1e3),1)]
    res['portamento: knob, control voltage']={str(k):j.result()[0] for k,j in pt.items()}
    json.dump(res,open(OUT+'/results.json','w'),indent=1); [print(k,x) for k,x in res.items()]
    fig,ax=plt.subplots(6,1,figsize=(8.6,6.6),sharex=True); L=(('ramp','staircase'),('sig','key signal'),('status','touched'),('new','new key'),('keyv','key voltage'),('pulse','pulse out'))
    for a,(k,nm) in zip(ax,L): a.plot(t,v[k],lw=.9,color='#1f5fa8'); a.set_ylabel(nm+'\nV',fontsize=8); a.axvspan(1.7,4.2,color='k',alpha=.07,lw=0); a.set_xlim(.6,7.6)
    ax[-1].set_xlabel('milliseconds (grey: key 12 is touched)'); fig.tight_layout(); fig.savefig(OUT+'/press.png',dpi=150); plt.close()
    fig,ax=plt.subplots(5,1,figsize=(8.6,5.4),sharex=True); i=st[1]; h=(t>i-.12)&(t<i+.08); u=(t[h]-i)*1e3
    for a,(k,nm) in zip(ax,(('line','key line 12'),('ic29','after IC29'),('gate','sampling, Q9'),('sig','key signal'),('status','touched'))): a.plot(u,v[k][h],lw=1,color='#1f5fa8'); a.set_ylabel(nm+'\nV',fontsize=8)
    ax[-1].set_xlabel('microseconds'); fig.tight_layout(); fig.savefig(OUT+'/line.png',dpi=150); plt.close()
    fig,ax=plt.subplots(1,2,figsize=(8.6,3)); C=sorted(F); ax[0].plot(C,[F[c][0] for c in C],'o-',ms=4,label='key signal'); ax[0].plot(C,[F[c][1] for c in C],'o-',ms=4,label='pressure output (rising)'); ax[0].set_xlabel('finger capacitance, pF'); ax[0].set_ylabel('V'); ax[0].legend(fontsize=8)
    for k,j in pt.items(): _,T_,y=j.result(); ax[1].plot(T_-1,y,lw=1,label=f'knob {k[0]:.0%}'+(f', {k[1]} V in' if k[1] else ''))
    ax[1].set_xlabel('seconds after the new key'); ax[1].set_ylabel('portamento output, V'); ax[1].legend(fontsize=7); ax[1].set_xlim(-.3,5); fig.tight_layout(); fig.savefig(OUT+'/touch.png',dpi=150)
