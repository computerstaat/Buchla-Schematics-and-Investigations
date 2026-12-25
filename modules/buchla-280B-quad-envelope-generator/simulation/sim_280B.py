import sys,os,json,re
H=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[os.environ.get("KISCH",""),os.path.join(H,"..","tools")]
from netlib import Net,ngspice
from concurrent.futures import ThreadPoolExecutor
import numpy as np, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
plt.rcParams.update({"font.family":"DejaVu Sans","font.size":9,"axes.spines.top":False,"axes.spines.right":False,"axes.grid":True,"grid.alpha":.3}); B,D,G="#2f6db5","#c0392b","#3a8a4d"
N=Net(sys.argv[1]); OUT=sys.argv[2]; os.makedirs(OUT,exist_ok=True); P=lambda r,p=1:N.pin[r,str(p)]; res={}
VB='S1' in N.lib; PI,CV,PO=(('J1','J2','J3') if VB else ('J3','J1','J2')); ATT,DEC=('R13','R11') if VB else ('R109','R110')
num=lambda r:int(re.sub(r'\D','',r)); other=[r for r in N.lib if num(r)>=200]  # channels 2 to 4 are left out
rails=[f'V{i} {N.rail[r]} 0 {v}' for i,(r,v) in enumerate((('+15V',15),('-15V',-15),('+24V',24),('-5V',-5))) if r in N.rail]
MEM=f'.ic v({P("C3",1)})=0 v({P("C3",2)})=0' if VB else f'.ic v({P("C101",1) if P("C101",1)!="0" else P("C101",2)})=0'
RST=P('IC1',2) if VB else P('IC5',2)  # held low before the key press, so that the memory starts in the decay state
def run(tag,T,a,d,hold,mode='1',t0=None,extra=(),sig=(),drive=True):
    """one key press at t0: 12 V spike for 0.3 ms, then 5 V until t0+hold"""
    t0=t0 or .05*T; h=max(hold,.0004); dt=min(T/6000,2e-3)
    L=N.spice(pots={ATT:a,DEC:d},switch={'S1':mode},skip=other)+rails+[MEM,f'BR {RST} 0 I=time<{.7*t0} ? (V({RST})+2)/100 : 0','RLC %s 0 100k'%P(CV),'RLP %s 0 100k'%P(PO)]+list(extra)
    if drive: L.append(f'VK {P(PI)} 0 PWL(0 0 {t0} 0 {t0+2e-6} 12 {t0+3e-4} 12 {t0+3.02e-4} 5 {t0+h} 5 {t0+h+2e-6} 0)')
    s=[P(CV),P(PO),P(PI)]+list(sig); f=f'{OUT}/{tag}'; r=ngspice(L+['.options method=gear reltol=2e-3 abstol=1n'],f+'.cir',[f'tran {dt} {T} 0 {dt}',f'wrdata {f}.txt '+' '.join(f'v({x})' for x in s)])
    x=np.loadtxt(f+'.txt'); 
    if x[-1,0]<.98*T: print(tag,'stopped at',x[-1,0],r[-300:])
    return x[:,0]-t0,[x[:,2*i+1] for i in range(len(s))]
def times(t,v):
    k=int(np.argmax(v)); pk=float(v[k]); up=t[np.argmax(v>.98*pk)]; q=t>t[k]; low=np.flatnonzero(q&(v<.05*pk)); q2=np.flatnonzero(q&(v<.98*pk)); return pk,float(up),float(t[low[0]]-t[q2[0]]) if len(low) else None
def sweep(p):  # attack and decay at the same control position
    T=.01
    while T<60:
        t,(v,o,k)=run(f'sw{p}',T,p,p,0); pk,a,d=times(t,v)
        if d and pk>5: return p,pk,a,d
        T*=3
    return p,pk,a,None
ps=[1,.98,.95,.9,.8,.7,.6,.5,.4,.3,.2,.1,.05,0] if VB else [1,.99,.97,.9,.7,.5,.3,.1,0]
with ThreadPoolExecutor(4) as ex: R=list(ex.map(sweep,ps))
res['sweep: position, peak V, attack s, decay s']=[[x if x is None else round(x,5) for x in r] for r in R]; print(*res['sweep: position, peak V, attack s, decay s'],sep='\n')
fig,a=plt.subplots(figsize=(6,3.2)); a.semilogy([100*r[0] for r in R],[r[2] for r in R],'o-',ms=3,color=B,label='attack'); a.semilogy([100*r[0] for r in R],[r[3] or np.nan for r in R],'o-',ms=3,color=D,label='decay'); a.legend(frameon=False); a.set_xlabel('Control position, % of the track (100% = fastest)'); a.set_ylabel('Seconds'); a.set_title('Attack and decay time',loc='left',fontweight='bold'); fig.tight_layout(); fig.savefig(OUT+'/times.png',dpi=150)
# one short and one long key press at a medium setting
m=.97 if not VB else .5; base=[r for r in R if r[0]==m][0]; T=(base[2]+base[3])*2.2
modes=(('1','transient'),('3','sustained')) if VB else (('1','envelope'),)
fig,a=plt.subplots(3,1,figsize=(6.4,4.8),sharex=True)
for i,(md,nm) in enumerate(modes):
    for h,c,l in((0,B,'short press'),(T*.42,G,'long press')):
        t,(v,o,k)=run(f'{nm}{int(h>0)}',T,m,m,h,md); a[i].plot(t,v,color=c,label=l); 
        if md==modes[-1][0]: a[2].plot(t,o,color=c)
        if not VB and h: a[1].plot(t,k,color=c)
        res[f'{nm}, {l}']={'peak V':round(float(v.max()),2),'end pulse V':round(float(o.max()),1),'time above 90% of the peak s':round(float(np.diff(t,append=t[-1])[v>.9*v.max()].sum()),4),'rests at V':round(float(v[-1]),2)}
    a[i].legend(frameon=False,fontsize=8,loc='upper right'); a[i].set_ylabel('C.V., V'); a[i].set_title(nm if VB else 'Envelope',loc='left',fontweight='bold')
if not VB: a[1].set_ylabel('key, V')
a[2].set_ylabel('pulse out, V'); a[2].set_xlabel('Seconds'); fig.tight_layout(); fig.savefig(OUT+'/envelopes.png',dpi=150)
# pulse out patched to pulse in: does it repeat?
T*=2; t,(v,o,k)=run('loop',T,m,m,0,extra=[f'RP {P(PO)} {P(PI)} 1',f'VKK kk 0 PWL(0 0 {.05*T} 0 {.05*T+2e-6} 12 {.05*T+3e-4} 12 {.05*T+3.02e-4} 0)',f'DKK kk {P(PI)} DS'],drive=False)
up=np.flatnonzero((v[1:]>5)&(v[:-1]<=5)); res['loop']={'cycles seen':len(up),'peak V':round(float(v.max()),2)}
if len(up)>1: res['loop']['Hz']=round(1/float(np.diff(t[up]).mean()),3)
print(json.dumps({k:v for k,v in res.items() if 'sweep' not in k},indent=0)); json.dump(res,open(OUT+'/results.json','w'),indent=1)
