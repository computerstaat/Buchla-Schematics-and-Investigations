import sys,os,json
H=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[os.environ.get("KISCH",""),os.path.join(H,"..","tools")]
from netlib import Net,ngspice
from concurrent.futures import ThreadPoolExecutor
import re,numpy as np, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
plt.rcParams.update({"font.family":"DejaVu Sans","font.size":9,"axes.spines.top":False,"axes.spines.right":False,"axes.grid":True,"grid.alpha":.3})
N=Net(sys.argv[1]); OUT=sys.argv[2]; os.makedirs(OUT,exist_ok=True); P=lambda r,p=1:N.pin[r,str(p)]; res={}
SUP=[f"V{j} {P(j)} 0 {v}" for j,v in(('J51',24),('J52',15),('J53',-15),('J54',5))]
num=lambda r:int(re.search(r'\d+',r)[0]); BOARD2=[r for r in N.lib if r[0] in 'RCDQ' and 101<=num(r)<=164 or r.startswith('IC') or r[0]=='S' and num(r)>100 or r in('J11','J12','J13','J14','J15')]
def run(tag,T,step,nd,extra=(),pots={},switch={},skip=()):
    f=f'{OUT}/{tag}'; os.path.exists(f+'.txt') and os.remove(f+'.txt')
    log=ngspice(N.spice(skip=skip,pots={'R5':.5,'R4':.0,**pots},switch={'S3':'3',**switch})+SUP+list(extra)+['.option method=gear itl4=200'],f+'.cir',[f'tran {step} {T} 0 {step*2} uic',f'wrdata {f}.txt '+' '.join(f'v({n})' for n in nd)],400)
    d=np.loadtxt(f+'.txt')
    if d[-1,0]<.99*T: raise SystemExit(f'{tag} stopped at {d[-1,0]}\n'+log[-1500:])
    return d[:,0],[d[:,1+2*i] for i in range(len(nd))]
START=f"VST {P('J10')} 0 PULSE(0 10 1m 10u 10u 1m 100)"
def edges(t,v,th=5): i=np.where((v[1:]>th)&(v[:-1]<=th))[0]; return t[i]
def osc(k,T,cv=None,r4=.0,extra=(),tag=''):
    e=[START,*extra]+([f"VCV {P('J2')} 0 {cv}"] if cv is not None else [])
    return run(f'o{tag}{int(k*100)}_{cv}_{int(r4*10)}',T,T/20000,[P('J4'),P('J6'),P('Q202',3),P('Q10',3)],e,{'R1':k,'R4':r4},skip=BOARD2)
def freq(x): t,v=x; e=edges(t,v[1]); e=e[e>t[-1]*.2]; return round(float(1/np.median(np.diff(e))),2) if len(e)>2 else len(e)
def whole(tag,n,rows,T=.24,clk=100,extra=()): # the counter fed with pulses at "a"; n: programmed length; rows: pins per row
    sw={f'S{99+n}':True} if n<12 else {}
    for b,cs in rows.items(): sw.update({f'S{dict(C=125,B=137,A=149)[b]+c}':True for c in cs})
    keep=set(BOARD2)|{'R49','R50','R51','R28'}; nd=[P('R107')]+[P(f'D{110+c}') for c in range(1,13)]+[P(f'J{j}') for j in(11,12,13,14,15)]+[P('D123',2)]
    return run(tag,T,5e-6,nd,[f"VA {P('R107')} 0 PULSE(0 14 5m 3u 3u 50u {1/clk})",*extra],switch=sw,skip=[r for r in N.lib if r not in keep])
if __name__=='__main__':
    J={'k0':lambda:osc(0,.03),'k15':lambda:osc(.15,.1),'k30':lambda:osc(.3,.6),'k45':lambda:osc(.45,5),'cv_a':lambda:osc(.3,.4,5,0),'cv_m':lambda:osc(.3,.4,5,.5),'cv_b':lambda:osc(.3,6,5,1),'t0':lambda:run('t0',.6,3e-5,[P('J4'),P('J6'),P('Q202',3),P('Q10',3)],[START],{'R1':.3,'R5':0},skip=BOARD2),'t1':lambda:run('t1',.6,3e-5,[P('J4'),P('J6'),P('Q202',3),P('Q10',3)],[START],{'R1':.3,'R5':1},skip=BOARD2),
       'button_up':lambda:run('b3',.01,1e-5,[P('J4'),P('J6'),P('Q202',3),P('Q10',3)],[f"VSP {P('J9')} 0 10"],{'R1':.3},{'S3':'3'},BOARD2),'button_down':lambda:run('b1',.01,1e-5,[P('J4'),P('J6'),P('Q202',3),P('Q10',3)],[f"VSP {P('J9')} 0 10"],{'R1':.3},{'S3':'1'},BOARD2),'stop':lambda:osc(.15,.12,extra=[f"VSP {P('J9')} 0 PULSE(0 10 60m 10u 10u 2m 100)"],tag='s'),'n5':lambda:whole('n5',5,dict(A=[1,3],B=[2],C=[1,2,3,4,5])),'n12':lambda:whole('n12',12,dict(A=[1,7],B=[12],C=[4,5]),T=.34)}
    want=sys.argv[3:] or list(J)
    with ThreadPoolExecutor(4) as ex: R=dict(zip(want,ex.map(lambda k:J[k](),want)))
    for k,x in R.items():
        t,v=x
        if k[0]=='n':
            e=edges(t,v[0]); lit=[[c for c in range(1,13) if np.interp(a+5e-3,t,v[c])<1.5] for a in e]; hits=[[q for q,y in zip(('ALT1','ALT2','A','B','C'),v[13:18]) if y[(t>a-1e-5)&(t<a+9e-5)].max()>5] for a in e]
            m=(t>e[-2]-1e-5)&(t<e[-2]+2e-4); res[k]=dict(lit=lit,outputs=hits,out_max=round(float(max(y.max() for y in v[13:18])),1),low_high=[round(float(q),2) for q in(min(np.interp(e[-3]+5e-3,t,v[c]) for c in range(1,13)),max(np.interp(e[-3]+5e-3,t,v[c]) for c in range(1,13)))])
        elif k[0]=='b': res[k]=dict(saw=round(float(v[0][-1]),2),pulse=round(float(v[1][-1]),2))
        else:
            b=t>t[-1]*.25; e=edges(t,v[1]); w=((v[1]>5)[:-1]*np.diff(t)).sum()/max(1,len(e)); res[k]=dict(Hz=freq(x),pulses=len(e),saw=[round(float(f(v[0][b])),2) for f in(min,max)],cap=[round(float(f(v[2][b])),2) for f in(min,max)],pulse_V=round(float(v[1].max()),1),width_us=round(float(w)*1e6,1),last_pulse_ms=round(float(e[-1])*1e3,1) if len(e) else None)
    for k,x in res.items(): print(k,x)
    if not sys.argv[3:]:
        json.dump(res,open(OUT+'/results.json','w'),indent=1)
        fig,A=plt.subplots(3,1,figsize=(8,5),sharex=True); t,v=R['stop']; A[0].plot(t*1e3,v[0],color='#2f6db5'); A[0].set_title('SAWTOOTH OUT',loc='left',fontweight='bold'); A[1].plot(t*1e3,v[1],color='#c0392b',lw=.9); A[1].set_title('PULSE OUT',loc='left',fontweight='bold'); A[2].plot(t*1e3,v[3],color='#27864a'); A[2].set_title('Collector of Q10: high means stopped (start at 1 ms, stop at 60 ms)',loc='left',fontweight='bold'); A[2].set_xlabel('ms'); [a.set_ylabel('V') for a in A]; fig.tight_layout(); fig.savefig(OUT+'/oscillator.png',dpi=150)
        t,v=R['n5']; fig,A=plt.subplots(6,1,figsize=(8,5.6),sharex=True)
        st=np.zeros(len(t))
        for c in range(1,13): st=np.where(v[c]<1.5,c,st)
        for a,y,c,l in zip(A,(v[0],st,v[13],v[14],v[15],v[16]),('#888','#222','#d98c00','#d98c00','#c0392b','#2f6db5'),('Pulse','Step lit','ALT 1','ALT 2','A OUT','B OUT')): a.plot(t*1e3,y,color=c,lw=1); a.set_ylabel(l,rotation=0,ha='right',va='center')
        A[-1].set_xlabel('ms'); A[0].set_title('Length 5; pins for A OUT at steps 1 to 5, for B OUT at step 2',loc='left',fontweight='bold'); fig.tight_layout(); fig.savefig(OUT+'/counter.png',dpi=150)
