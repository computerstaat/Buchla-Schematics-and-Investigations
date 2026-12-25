"""Simulates channel A of the Buchla 257 in ngspice, built from the KiCad netlist itself
(kicad-cli sch export netlist --format kicadsexpr). Usage: python3 sim_257.py netlist.net outdir"""
import sys,re,os,subprocess,json
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','tools')); sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from kisch import parse
import numpy as np
NET,OUT=sys.argv[1:3]; os.makedirs(OUT,exist_ok=True)
t=parse(open(NET).read()); g=lambda x,k:[i for i in x if isinstance(i,list) and i[0]==k]; st=lambda x:x.strip('"')
val={st(g(c,'ref')[0][1]):st(g(c,'value')[0][1]) for c in g(g(t,'components')[0],'comp')}
pin={}
for i,n in enumerate(g(g(t,'nets')[0],'net')):
    nm=st(g(n,'name')[0][1]); nm='0' if nm in('GND','GNDPWR') else 'n%d'%i if not nm.startswith(('+','-')) else {'+15V':'vp','-15V':'vn','+12V':'v12'}[nm]
    for a in g(n,'node'): pin[st(g(a,'ref')[0][1]),st(g(a,'pin')[0][1])]=nm
def num(v):
    v=v.split()[0]; m=re.match(r'([\d.]+)(k|pF|uF)?$',v); return float(m[1])*{'k':1e3,'pF':1e-12,'uF':1e-6,None:1}[m[2]]
def deck(Va=0,Vb=0,Vc=0,K=1.,M=0.,off=0.,trim=.47,mode='tran',cv10=0):
    o=['* 257 ch A','Vp vp 0 15','Vn vn 0 -15','V12 v12 0 12']
    P=lambda r,p:pin[r,str(p)]
    ch=lambda r:int(re.sub(r'\D','',r))<200
    for r in val:
        if re.match(r'R\d',r) and ch(r): o.append(f'{r} {P(r,1)} {P(r,2)} {num(val[r])}')
        elif re.match(r'C\d',r) and ch(r): o.append(f'{r} {P(r,1)} {P(r,2)} {num(val[r])}')
        elif re.match(r'D[123]$',r): o.append(f'{r} {P(r,2)} {P(r,1)} DS')
    o+=[f'DLED {P("D4",2)} {P("D4",1)} DL',f'Q1 {P("Q1",3)} {P("Q1",2)} {P("Q1",1)} QN']
    pot=lambda r,R,f:[f'{r}a {P(r,1)} {P(r,2)} {R*(1-f)+1}',f'{r}b {P(r,2)} {P(r,3)} {R*f+1}'] # f=1: wiper at pin 1
    o+=pot('RV1',10e3,M)+pot('RV3',10e3,off)+pot('RV4',10e3,1-K)+[f'RV2 {P("RV2",1)} {P("RV2",3)} {5e5*trim}']
    # J1 (M CV) left open, Va/Vb/Vc driven
    o+=[f'VA {P("J5",1)} 0 {Va}',f'VB {P("J2",1)} 0 {Vb}',f'VC {P("J3",1)} 0 {Vc}']
    k=0
    def op(p,m,q):
        nonlocal k; k+=1
        o.append(f'BO{k} 0 x{k} I=17u*tanh(188u*(V({p})-V({m}))/17u)-1m*max(0,V(x{k})-13.5)-1m*min(0,V(x{k})+13.5)')
        o.append(f'CO{k} x{k} 0 10p\nRO{k} x{k} 0 500meg\nEO{k} y{k} 0 x{k} 0 1\nRS{k} y{k} {q} 50')
    for ic,secs in(('IC2',[(2,1,3),(5,6,4),(9,8,10),(13,14,12)]),('IC3',[(2,1,3),(5,6,4),(13,14,12)]),('IC5',[(13,14,12)])):
        for a in secs: op(*(P(ic,x) for x in a))
    for a,b,q in((9,8,14),(11,10,13)): 
        o.append(f'SC{q} {P("IC1",q)} 0 {P("IC1",b)} {P("IC1",a)} CMP')
    for a,b,c_ in((1,2,13),(4,3,5),(11,10,12)): o.append(f'SW{c_} {P("IC4",a)} {P("IC4",b)} {P("IC4",c_)} 0 GATE')
    o+=['.model DS D(IS=1e-9 N=1.8 CJO=4p)','.model DL D(IS=1e-18 N=2)','.model QN NPN(BF=100)','.model CMP SW(VT=0 VH=2m RON=100 ROFF=100meg)','.model GATE SW(VT=7.5 VH=.5 RON=300 ROFF=1g)',f'.ic V({P("C1",1)})=4']
    return o,P
def run(name,**kw):
    o,P=deck(**kw); f=f'{OUT}/{name}'
    vs=dict(tri=P('IC2',12),pwm=P('IC1',13),mix=P('R25',1),filt=P('IC3',4),out=P('J4',1),clamp=P('IC5',12),cap=P('C1',1),osc=P('IC1',14),mv=P('IC2',10),led=P('R41',1))
    o+=['.options method=gear reltol=1e-3','.tran 0.2u 4m 2m 0.2u','.control','run',f'wrdata {f}.txt '+' '.join(f'v({v})' for v in vs.values()),'.endc','.end']
    open(f+'.cir','w').write('\n'.join(o)); r=subprocess.run(['ngspice','-b',f+'.cir'],capture_output=True,text=True,timeout=100)
    d=np.loadtxt(f+'.txt'); T=d[:,0]; return T,{n:d[:,2*i+1] for i,n in enumerate(vs)}
if __name__=='__main__':
    C={'zero':{},'Vb10':dict(Vb=10),'Vc10':dict(Vc=10),'Vb10_Mhalf':dict(Vb=10,M=.5),'Vb10_Mfull':dict(Vb=10,M=1.),'Vc10_Mhalf':dict(Vc=10,M=.5),'Vc10_Mfull':dict(Vc=10,M=1.),
       'Va10_Kplus1':dict(Va=10,K=1.),'Va10_Kzero':dict(Va=10,K=.5),'Va5_Kminus1_offhalf':dict(Va=5,K=0.,off=.5),'off_half':dict(off=.5),'off_full':dict(off=1.)}
    for m in range(0,11): C['x%d'%m]=dict(Vb=10,Vc=2,M=m/10)
    with ThreadPoolExecutor(4) as e: R=dict(zip(C,e.map(lambda k:run(k,**C[k]),C)))
    res={}
    for k,(T,v) in R.items():
        u=np.linspace(T[0],T[-1],20001); a=np.interp(u,T,v['out']); tr=np.interp(u,T,v['tri']); pw=np.interp(u,T,v['pwm']); up=np.sum((tr[:-1]<5)&(tr[1:]>=5))
        res[k]=dict(out=round(float(a.mean()),3),ripple_mVpp=round(float(np.ptp(a))*1e3,1),f_kHz=round(float(up/(u[-1]-u[0])/1e3),2),tri=[round(float(tr.min()),2),round(float(tr.max()),2)],duty=round(float((pw>7).mean()),3),clamp=round(float(v['clamp'].mean()),2),led_mA=round(float(v['led'].mean())/.68,2),mv=round(float(v['mv'].mean()),2),cap=[round(float(v['cap'].min()),2),round(float(v['cap'].max()),2)])
        print(k,C[k],res[k])
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
    plt.rcParams.update({'font.family':'DejaVu Sans','font.size':9,'axes.spines.top':False,'axes.spines.right':False,'axes.grid':True,'grid.alpha':.3})
    T,v=R['x3']; T=(T-T[0])*1e6; i=T<140; B='#2f6db5'; D='#c0392b'
    f,a=plt.subplots(4,1,figsize=(7,6.6),sharex=True)
    a[0].plot(T[i],v['tri'][i],B); a[0].plot(T[i],-v['mv'][i],'--',color='#777',lw=1); a[0].set_title('Triangle carrier (IC2 pin 12); dashed: M level it is compared with',loc='left',fontweight='bold')
    a[1].plot(T[i],v['pwm'][i],D); a[1].set_title('PWM at IC1 pin 13: high passes Vb, low passes Vc (M = 0.3)',loc='left',fontweight='bold')
    a[2].plot(T[i],v['mix'][i],B); a[2].set_title('Chopped signal at R23/R24 (Vb = 10 V, Vc = 2 V)',loc='left',fontweight='bold')
    a[3].plot(T[i],v['out'][i],B); a[3].set_ylim(0,10); a[3].set_title('Output, after the carrier filter',loc='left',fontweight='bold'); a[3].set_xlabel('microseconds')
    for x in a: x.set_ylabel('V')
    f.tight_layout(); f.savefig(OUT+'/waveforms.png',dpi=150)
    m=np.arange(11)/10; y=[res['x%d'%k]['out'] for k in range(11)]
    f,a=plt.subplots(figsize=(6,3.2)); a.plot(m,(1-m)*10+m*2,color=B,label='(1-M)*Vb + M*Vc'); a.plot(m,y,'o',color=D,label='simulated'); a.legend(frameon=False); a.set_xlabel('M (knob position)'); a.set_ylabel('Output, V'); a.set_title('Crossfade from Vb = 10 V to Vc = 2 V',loc='left',fontweight='bold'); f.tight_layout(); f.savefig(OUT+'/crossfade.png',dpi=150)
    # carrier filter alone, small signal
    o,P=deck(); o=[l for l in o if l.split()[0] not in('SW13','SW5','SW12')]+[f"VAC sw 0 DC 6 AC 1",f"RAC sw {P('R25',1)} 1.3k",'.control','op','ac dec 200 10 300k',f"wrdata {OUT}/ac.txt vdb({P('IC3',3)})",'.endc','.end']
    open(OUT+'/ac.cir','w').write('\n'.join(o)); subprocess.run(['ngspice','-b',OUT+'/ac.cir'],capture_output=True); d=np.loadtxt(OUT+'/ac.txt'); y=d[:,1]-d[0,1]
    res['filter']=dict(f3dB=round(float(d[np.argmax(y<-3),0])),at22k_dB=round(float(np.interp(22e3,d[:,0],y)),1),null_kHz=round(float(d[np.argmin(np.where(d[:,0]<60e3,y,0)),0])/1e3,1),dc_gain_dB=round(float(d[0,1]),2)); print(res['filter'])
    f,a=plt.subplots(figsize=(6,3.2)); a.semilogx(d[:,0],y,color=B); a.axvline(22e3,color=D,ls='--',lw=1); a.text(23e3,-20,'carrier',color=D); a.set_ylim(-110,5); a.set_xlabel('Hz'); a.set_ylabel('dB'); a.set_title('Carrier filter response, R25 to IC3 pin 3',loc='left',fontweight='bold'); f.tight_layout(); f.savefig(OUT+'/filter.png',dpi=150)
    json.dump(res,open(f'{OUT}/results.json','w'),indent=1)
