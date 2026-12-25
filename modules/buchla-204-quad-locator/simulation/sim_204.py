import sys,os,json,re
H=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[os.environ.get("KISCH",""),os.path.join(H,"..","tools")]
from netlib import Net,ngspice
from concurrent.futures import ThreadPoolExecutor
import numpy as np, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
plt.rcParams.update({"font.family":"DejaVu Sans","font.size":9,"axes.spines.top":False,"axes.spines.right":False,"axes.grid":True,"grid.alpha":.3}); CO=["#2f6db5","#c0392b","#2c9c69","#e08a1e"]
N=Net(sys.argv[1]); OUT=sys.argv[2]; os.makedirs(OUT,exist_ok=True); P=lambda r,p=1:N.pin[r,str(p)]; ON=('upper right','lower right','upper left','lower left')
def one(r): # stage 1 and the shared parts; the stages do not influence each other
    a,n=re.match(r'([A-Z]+)(\d+)',r).groups(); n=int(n)
    return dict(R=n<=18 or 73<=n<=107 or 301<=n<=318 or n>=373,VR=n<=4,IC=n<=2 or 9<=n<=14 or n==301 or n>=305,Q=n<=2 or 9<=n<=13 or 301<=n<=306,VT=n<=4 or 301<=n<=304,D=n<=4,C=n<=2 or n==301 or n>=305,S=n==1,B=n==1,J=True)[a]
SK=[r for r in N.lib if not one(r)]
def deck(sp=0,up=0,rt=0,vr=('40k',)*4,ac='',r315='8.2k'):
    M=Net(sys.argv[1]); M.val.update({f'VR{i+1}':v for i,v in enumerate(vr)}); M.opto_tau=.05; M.val['R315']=r315
    return M.spice(pots={'R73':0},switch={'S1':True},skip=SK)+[f"V{k} {N.rail[k+'V']} 0 {k}" for k in('+15','-15','+24')]+[f"VSP {P('J11')} 0 {sp}",f"VUP {P('J13')} 0 {up}",f"VRT {P('J14')} 0 {rt}",f"VAUD {P('J12')} 0 0 {ac}",f"RJ {P('J15')} 0 100k",f"RK {P('J16')} 0 100k"]
LED=[f'VLVT{i}' for i in range(301,305)]
def pos(tag,cases,vr=('40k',)*4,r315='8.2k'):
    L=deck(vr=vr,r315=r315,ac='AC 1'); ctl=[]; q=[P('J15'),P('J16'),P('IC13',6),P('IC14',6)]
    for u,r in cases: ctl+=[f'alter VUP dc={u}',f'alter VRT dc={r}','op']+[f'print v({n})' for n in q]+[f'print i({x})' for x in LED]+['ac lin 1 1k 1k']+[f'print vdb({P(f"IC{i}",6)})' for i in(305,306,307,308,309)]
    t=ngspice(L,f'{OUT}/{tag}.cir',ctl,60); v=[float(x) for x in re.findall(r'^\S+ = (\S+)',t,re.M)]; n=13; assert len(v)==n*len(cases),(len(v),t[-600:]); return [v[i*n:i*n+n] for i in range(len(cases))]
def osc(a):
    sp,T=a; tag=f'osc_{sp}'; sig=[P('IC10',6),P('IC12',6),P('IC13',6),P('IC14',6),P('VT1',1),P('VT2',1),P('VT3',1)]
    r=ngspice(deck(sp,5,5)+[f".ic v({P('IC10',6)})=3 v({P('IC12',6)})=0"],f'{OUT}/{tag}.cir',[f'tran {T/3000} {T} 0 {T/2500} uic',f'wrdata {OUT}/{tag}.txt '+' '.join(f'v({x})' for x in sig)+' '+' '.join(f'i({x})' for x in LED)],80)
    return np.loadtxt(f'{OUT}/{tag}.txt')
SP=[(0,60),(4,240),(5,80),(6,40),(7.5,15),(10,5),(15,1.5)]; X=np.arange(0,15.1,1)
with ThreadPoolExecutor(4) as ex:
    fo=[ex.submit(osc,a) for a in SP]; f1=ex.submit(pos,'up',[(u,0) for u in X]); f2=ex.submit(pos,'right',[(0,r) for r in X]); f3=ex.submit(pos,'corners',[(0,0),(15,0),(15,15),(0,15),(7.5,7.5)]); f5=[ex.submit(pos,'alt'+r[0],[(0,0),(0,15),(15,0),(15,15)],r315=r) for r in('4.7k','5.6k')]; f4=[ex.submit(pos,f'j{i}',[(0,0)],v) for i,v in enumerate((('40k',)*4,('80k','20k','40k','40k'),('20k','80k','40k','40k')))]
    O=[f.result() for f in fo]; U,Rr,K=f1.result(),f2.result(),f3.result(); JJ=[f.result()[0][0] for f in f4]
ALT=[f.result() for f in f5]
res={'LED mA (UR LR UL LL), R315 4.7k: up/right 0/0, 0/15, 15/0, 15/15':[[round(x*1e3,1) for x in v[4:8]] for v in ALT[0]],'R315 5.6k':[[round(x*1e3,1) for x in v[4:8]] for v in ALT[1]],'joystick centre, 4:1, 1:4':[round(x,2) for x in JJ],'monitor dB':round(K[0][12],2)}
for (u,r),v in zip([(0,0),(15,0),(15,15),(0,15),(7.5,7.5)],K): res[f'up {u}, right {r}']={'followers V':[round(x,2) for x in v[2:4]],'LED mA':[round(x*1e3,2) for x in v[4:8]],'dB':dict(zip(ON,[round(x,1) for x in v[8:12]]))}
per={}
for (sp,T),d in zip(SP,O):
    t,y=d[:,0],d[:,3]; m=t>T*.4; t,y=t[m],y[m]; i=np.where((y[:-1]<0)&(y[1:]>=0))[0]; per[sp]=round(float(np.mean(np.diff(t[i]))),3) if len(i)>1 else None
    res[f'speed CV {sp}']={'period s':per[sp],'triangle V':[round(float(d[m,3].min()),1),round(float(d[m,3].max()),1)],'followers V':[round(float(d[m,5].min()),1),round(float(d[m,5].max()),1)],'lamp VT1, VT2 V':[round(float(d[m,9][-1]),2),round(float(d[m,11][-1]-d[m,9][-1]),2)],'lamps VT3+VT4 V':round(float(15-d[m,13][-1]),1)}
d=O[4]; T=SP[4][1]; m=d[:,0]>T*.4; fig,a=plt.subplots(2,1,figsize=(6.6,4.6),sharex=True); a[0].plot(d[m,0],d[m,3],color=CO[0],label='IC10'); a[0].plot(d[m,0],d[m,1],color=CO[1],label='IC12') if 0 else a[0].plot(d[m,0],d[m,1],color=CO[1],label='IC10'); a[0].lines[0].set_label('IC12'); a[0].legend(frameon=False,ncol=2,fontsize=8); a[0].set_ylabel('V')
for i in range(4): a[1].plot(d[m,0],d[m,15+2*i]*1e3,color=CO[i],label=ON[i])
a[1].legend(frameon=False,ncol=4,fontsize=7); a[1].set(xlabel='s',ylabel='LED current, mA'); fig.tight_layout(); fig.savefig(OUT+'/rotation.png',dpi=150)
fig,a=plt.subplots(1,2,figsize=(7,2.9),sharey=True)
for ax,D,l in((a[0],U,'Up CV, V (right CV 0)'),(a[1],Rr,'Right CV, V (up CV 0)')):
    for i in range(4): ax.plot(X,[v[8+i] for v in D],color=CO[i],label=ON[i])
    ax.set(xlabel=l,ylim=(-70,8))
a[0].set_ylabel('dB at 1 kHz'); a[1].legend(frameon=False,fontsize=7); fig.tight_layout(); fig.savefig(OUT+'/position.png',dpi=150)
json.dump(res,open(OUT+'/results.json','w'),indent=1); [print(k,v) for k,v in res.items()]
