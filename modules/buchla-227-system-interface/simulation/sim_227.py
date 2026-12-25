"""Simulates the 227 section by section from the netlist exported from KiCad."""
import sys,os,json,re
H=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[os.environ.get("KISCH",""),os.path.join(H,"..","tools")]
from netlib import Net,ngspice
from concurrent.futures import ThreadPoolExecutor
import numpy as np, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
plt.rcParams.update({"font.family":"DejaVu Sans","font.size":9,"axes.spines.top":False,"axes.spines.right":False,"axes.grid":True,"grid.alpha":.3})
N=Net(sys.argv[1]); OUT=sys.argv[2]; os.makedirs(OUT,exist_ok=True); N.opto_k=3e3; N.tap_k=20e3; N.opto_tau=.002 # vactrols, assumed: 3k at 1 mA; the tapped ones 20k + 20k at 1 mA, which gives sensible levels
P=lambda r,p=1:N.pin[r,str(p)]; L=lambda n:N.rail[n]
SUP=[f"V1 {P('IC101',11)} 0 15",f"V2 {P('IC101',7)} 0 -15",f"V4 {P('IC404',7)} 0 12"]
bd=lambda r:int(re.sub(r'\D','',r))//100 if r[0]!='J' else -1
c=lambda k:re.sub('[^A-Z0-9]','',k)
def run(tag,boards,X,ctl,o,panel=(),pots={},sw={},skip=()):
    keep={r for r in N.lib if bd(r) in boards}|set(panel); f=f'{OUT}/{tag}'
    log=ngspice(N.spice(pots=pots,switch=sw,skip=(set(N.lib)-keep)|set(skip))+SUP+[f'V{c(k)}_ {L(k)} 0 {v}' for k,v in X.items() if k!='+']+list(X.get('+',())),f+'.cir',['set wr_singlescale',ctl,f'wrdata {f}.txt '+' '.join(f'v({L(n) if n in N.rail else n})' for n in o)],250)
    if not os.path.exists(f+'.txt'): raise SystemExit(tag+log[-1500:])
    d=np.loadtxt(f+'.txt',ndmin=2); return d[:,0],dict(zip(o,d[:,1:].T))
bus=lambda *a:[f'RB{x} {L("PROG BUS "+x)} 0 .01' for x in 'ABCD']
CORN=['1.P','1.NEG X','1.NEG Y','1.HALF A','1.HALF B','1.HALF C','1.HALF D']
CUR=[f'BO{x} o{x} 0 V=i(VB{x})*6800' for x in 'ABCD']; VB=[f'VB{x} {L("PROG BUS "+x)} 0 0' for x in 'ABCD'] # current into each bus times the 6.8k of the program buffer
def assign(trim): # the knob turned slowly from 0.3 V to 15 V, 1 V on the sound path
    t,v=run(f'assign{trim}',(1,),{'ASSIGN':'PWL(0 .3 .1 .3 1.1 15)','X IN':0,'Y IN':0,'TONE OUT':1,'+':VB+CUR},'tran 1m 1.1 .1 1m',CORN+['oA','oB','oC','oD'],['LED701','LED702','LED703','LED704'],pots={'R123':trim}); return .3+14.7*(t-.1),v
def outside(x,y,trim): # knob at zero, voltages at the X and Y jacks
    t,v=run(f'out{x}_{y}',(1,),{'ASSIGN':0,'X IN':x,'Y IN':y,'TONE OUT':1,'+':VB+CUR},'tran 1m .2 0 1m',CORN+['oA','oB','oC','oD','1.OUTSIDE'],['LED701','LED702','LED703','LED704'],pots={'R123':trim}); return {k:round(float(y_[-1]),2) for k,y_ in v.items()}
def tone(b,tr): f,v=run(f'tone{b}_{tr}',(1,),{'ASSIGN':0,'X IN':0,'Y IN':0,'MONO LEVEL':'0 AC 1'},'ac dec 20 10 40k',['TONE OUT','TONE DRIVE'],['R705','R706','R707','R708','R709','R710','R711','C702','C703','C704'],pots={'R707':b,'R711':tr}); return f,v
def acdb(tag,*a,**k): f=f'{OUT}/{tag}'; return run(tag,*a,**k)
def buffer(b,lv,src,out): # gain at 1 kHz from the summing bus (behind 6.8k) to the outputs
    t,v=run(f'buf{b}_{lv}',(b,),{('PROGRAM' if b==4 else 'MONITOR')+' LEVEL':lv,'+':[f'VS s 0 SIN(0 .5 1000)',f'RS s {L(src)} 6.8k']},'tran 10u 60m 50m 10u',[out]); return float(np.ptp(v[out]))
def solo(on): # which monitor is switched on
    pan=['SW701','SW702','SW703','SW704','SW802','R712','R741','R742','R743','R803','LED705','LED706','LED707','LED708','LED801','LED802']
    t,v=run('solo'+(on or 'none'),(1,2,4),{'ASSIGN':5,'X IN':0,'Y IN':0,'MONO LEVEL':0,'PROGRAM LEVEL':10,'REVERB FRONT':0,'REVERB REAR':0},'tran 1m 20m 0 1m',['1.MON ON','2.TAPE 1 ON','2.TAPE 2 ON','2.REVERB ON','4.PROG ON','SOLO BUS','PROG MON LAMP'],pan,sw={on:True} if on else {}); return {k:round(float(y[-1]),1) for k,y in v.items()}
def quad(): t,v=run('quad',(2,4),{'REVERB FRONT':0,'REVERB REAR':0,'PROGRAM LEVEL':10,'QUAD 1A IN':'SIN(0 1 1000)','+':[f'RQ{x} {L("SOLO BUS")} 0 1g' for x in 'A']},'tran 10u 60m 50m 10u',['PROG OUT A','PROG OUT B'],[f'C{n}' for n in range(711,719)]+[f'R{n}' for n in range(721,739)],pots={f'R{n}':1 for n in range(721,729)}); return {k:round(float(np.ptp(y))/2,2) for k,y in v.items()}
def revret(lv): t,v=run(f'revret{lv}',(2,4),{'REVERB FRONT':lv,'REVERB REAR':0,'PROGRAM LEVEL':10,'REVERB B':'SIN(0 1 1000)','REVERB A':'SIN(0 1 1000)','REVERB C':0,'REVERB D':0},'tran 10u 60m 50m 10u',['PROG OUT A','PROG OUT B']); return {k:round(float(np.ptp(y))/2,3) for k,y in v.items()}
def monitor(): # microphone, mono monitor, quad monitor bus
    r={}
    for tag,a in (('mic',[f'VS {L("MIC")} 0 SIN(0 10m 1000)']),('mono',[f'VS s 0 SIN(0 1 1000)',f'RS s m 33k','RM m 0 4.7k',f'RX m {L("MONO MON BUS")} 300']),('quad',['VS s 0 SIN(0 1 1000)','RS s m 33k','RM m 0 4.7k',f'RX m {L("MON BUS A")} 300'])):
        t,v=run('mon'+tag,(5,),{'MONITOR LEVEL':10,'+':a},'tran 10u 60m 50m 10u',['MONITOR OUT A','METER A','5.SA']); r[tag]=round(float(np.ptp(v['MONITOR OUT A']))/(.02 if tag=='mic' else 2),2); r[tag+' meter']=round(float(np.ptp(v['METER A'])/np.ptp(v['5.SA'])) if '5.SA' in v else 0,2)
    return r
def spring(): f,v=run('spring',(6,),{'HEADSET IN A':0,'HEADSET IN B':0,'SPRING PICKUP':0,'+':[f'VS s 0 0 AC 1',f'RS s {L("REVERB BUS")} 33k',f'RL {L("SPRING DRIVE")} 0 100',f'RH1 {L("HEADSET OUT A")} 0 1k',f'RH2 {L("HEADSET OUT B")} 0 1k']},'ac dec 20 20 20k',['REVERB SEND','SPRING DRIVE']); return f,v
def pickup():
    t,v=run('pickup',(6,),{'HEADSET IN A':'SIN(0 .1 1000)','HEADSET IN B':0,'SPRING PICKUP':'SIN(0 5m 1000)','+':[f'RS {L("REVERB BUS")} 0 33k',f'RL {L("SPRING DRIVE")} 0 100',f'CH1 {L("HEADSET OUT A")} ha 1200u ic=6',f'RH1 ha 0 100',f'RH2 {L("HEADSET OUT B")} 0 1k']},'tran 5u 420m 400m 5u',['SPRING OUT','HEADSET OUT A']); return round(float(np.ptp(v['SPRING OUT']))/.01,1),round(float(np.ptp(v['HEADSET OUT A']))/.2,1),round(float(v['HEADSET OUT A'].mean()),1)
if __name__=='__main__':
    with ThreadPoolExecutor(4) as ex:
        T0=.56; F={tr:ex.submit(assign,tr) for tr in(.3,T0,.8)}; fo={(x,y):ex.submit(outside,x,y,T0) for x,y in((0,0),(13.35,0),(0,13.35),(13.35,13.35),(6.7,6.7))}
        ft={k:ex.submit(tone,*k) for k in((.5,.5),(0,.5),(1,.5),(.5,0),(.5,1))}; fs={k:ex.submit(solo,k) for k in(None,'SW701','SW702','SW703','SW704','SW802')}; LV=[0,1,2,3,5,7,10,15]
        fb={(b,l):ex.submit(buffer,b,l,*a) for b,a in((4,('PROG BUS A','PROG OUT A')),(5,('MON BUS A','MONITOR OUT A'))) for l in LV}; fq=ex.submit(quad); fr={l:ex.submit(revret,l) for l in(0,5,10,15)}; fm=ex.submit(monitor); fsp=ex.submit(spring); fp=ex.submit(pickup)
        V,v=F[T0].result(); at=lambda k,x:round(float(np.interp(x,V,v[k])),2); res=dict(corners={k:[at(k,x) for x in(.5,2.5,5,7.5,10,12.5,15)] for k in CORN+['oA','oB','oC','oD']},trims={tr:[round(float(np.interp(10,F[tr].result()[0],F[tr].result()[1][k])),2) for k in('1.HALF A','1.HALF B','1.HALF C','1.HALF D')] for tr in F},
          outside={f'{x},{y}':f.result() for (x,y),f in fo.items()},solo={k or 'none':f.result() for k,f in fs.items()},buffer={f'{b} at {l} V':round(fb[b,l].result(),3) for b,l in fb},quad=fq.result(),reverb_return={l:f.result() for l,f in fr.items()},monitor=fm.result(),pickup=fp.result())
        ff,sv=fsp.result(); g=lambda k,x:round(float(np.interp(x,ff,abs(sv[k]))),3); res['spring']={x:[g('REVERB SEND',x),g('SPRING DRIVE',x)] for x in(50,200,1000,5000,15000)}
        res['tone']={str(k):[round(float(20*np.log10(np.interp(x,f.result()[0],abs(f.result()[1]['TONE OUT'])))),1) for x in(50,1000,10000)] for k,f in ft.items()}
    C=dict(zip('ABCD',('#2a6fb0','#d1622b','#3a8f4d','#8a4fa3')))
    fig,a=plt.subplots(3,1,figsize=(9,8),constrained_layout=True,sharex=True)
    for k,l in(('1.P','P'),('1.NEG X','minus X'),('1.NEG Y','minus Y')): a[0].plot(V,v[k],label=l)
    for x in 'ABCD': a[1].plot(V,v['1.HALF '+x],color=C[x],label=x); a[2].plot(V,np.abs(v['o'+x]),color=C[x],label=x)
    for q,t in zip(a,('Control voltages, V','Lamp drive of each corner, V','Loudness of each corner')): q.set_title(t,loc='left',fontsize=10); q.legend(loc='center left',bbox_to_anchor=(1,.5),frameon=False)
    a[2].set_xlabel('Voltage from the assign knob, V'); fig.savefig(f'{OUT}/assign.png',dpi=130)
    fig,a=plt.subplots(1,3,figsize=(11,3.4),constrained_layout=True)
    for k,l in(((.5,.5),'both in the middle'),((0,.5),'bass down'),((1,.5),'bass up'),((.5,0),'treble down'),((.5,1),'treble up')): q=ft[k].result(); a[0].semilogx(q[0],20*np.log10(abs(q[1]['TONE OUT'])),label=l)
    a[0].set_title('Tone controls, dB',loc='left',fontsize=10); a[0].legend(fontsize=7); a[0].set_xlabel('Hz')
    for b,l in((4,'program'),(5,'monitor')): a[1].plot(LV,[fb[b,x].result() for x in LV],'o-',label=l)
    a[1].set_title('Level knobs: gain',loc='left',fontsize=10); a[1].legend(); a[1].set_xlabel('V from the knob'); a[2].loglog(ff,abs(sv['SPRING DRIVE'])); a[2].set_title('Drive to the reverb spring',loc='left',fontsize=10); a[2].set_xlabel('Hz'); fig.savefig(f'{OUT}/levels.png',dpi=130)
    json.dump(res,open(f'{OUT}/results.json','w'),indent=1); print(json.dumps(res,indent=0)[:9000])
