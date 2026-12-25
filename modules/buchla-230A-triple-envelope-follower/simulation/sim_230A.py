import sys,os,json
H=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[os.environ.get("KISCH",""),os.path.join(H,"..","tools")]
from netlib import Net,ngspice
import numpy as np, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
plt.rcParams.update({"font.family":"DejaVu Sans","font.size":9,"axes.spines.top":False,"axes.spines.right":False,"axes.grid":True,"grid.alpha":.3}); B,D,G="#2f6db5","#c0392b","#3a8a4d"
N=Net(sys.argv[1]); OUT=sys.argv[2]; os.makedirs(OUT,exist_ok=True); P=lambda r,p=1:N.pin[r,str(p)]; res={}
NEW='IC1' in N.lib and N.lib['IC1']=='RC4136'
import re
other=[r for r in N.lib if r[0] in 'RCDQSL' and int(re.sub(r'\D','',r))>=(201 if NEW else 101) or r in('IC2','IC3')]
DEC='R102' if NEW else 'R6'; CAP=P('C3')  # storage capacitor node
if N.pin['C3','1']=='0': CAP=P('C3',2)
def run(src,t,sig,tag,decay=1.,mode=None,sens=1.,dt=2e-5):
    pots={DEC:decay,'R101' if NEW else 'R1':sens}; sw={'S1':mode or '1'}
    L=N.spice(pots=pots,switch=sw,skip=other)+[f'V{n} {N.rail[r]} 0 {v}' for n,r,v in(('A','+15V',15),('B','-15V',-15),('C','+12V',12),('D','+24V',24)) if r in N.rail]
    L+=[f'BS {P("J1")} 0 V=0.5*sin(6283.19*time)*(time<0.15 ? 1 : 0)' if src=='BURST' else f'BS {P("J1")} 0 V=0.5*min(1,min(time,1.6-time)/0.8)*sin(6283.19*time)' if src=='SWELL' else f'VS {P("J1")} 0 {src}','RL3 %s 0 100k'%P('J3'),'.options method=gear reltol=2e-3']
    f=f'{OUT}/{tag}'; r=ngspice(L,f+'.cir',[f'tran {dt} {t} 0 {dt}',f'wrdata {f}.txt '+' '.join(f'v({s})' for s in sig)]); d=np.loadtxt(f+'.txt'); return d[:,0],[d[:,2*i+1] for i in range(len(sig))]
cv,pl=P('J2'),P('J3')
modes=[('1','')] if NEW else [('1','exp'),('3','lin')]
lev=np.arange(-48,7,3 if NEW else 6); fig,a=plt.subplots(figsize=(6,3.2)); res['curve']={}
for m,nm in modes:
    y=[]
    for db in lev:
        A=.5*10**(db/20); t,(v,)=run(f'SIN(0 {A} 1k)',.35,[cv],'level',mode=m,decay=.97); y.append(round(float(v[t>.33].mean()),2))
    res['curve'][nm or 'cv']=dict(zip([int(x) for x in lev],y)); a.plot(lev,y,'o-',ms=3,color=D if nm=='lin' else B,label={'exp':'exp setting','lin':'lin setting'}.get(nm))
a.set_xlabel('Input level, dB relative to 1 V p-p'); a.set_ylabel('C.V. out, V'); a.set_title('Output against input level',loc='left',fontweight='bold')
if not NEW: a.legend(frameon=False)
fig.tight_layout(); fig.savefig(OUT+'/curve.png',dpi=150); print(res['curve'])
# decay: a 1 kHz burst that stops at 0.15 s, both ends of the decay control
fig,a=plt.subplots(figsize=(6,3.2)); res['decay']={}
for d,nm,c,T in((1,'shortest',G,1.2),(0,'longest',B,24)):
    t,(v,p)=run('BURST',T,[cv,pl],'decay_'+nm,decay=d,dt=2e-5 if T<2 else 2e-4); q=t>.151; pk=v[q][0]
    f=lambda x:float(t[q][np.argmax(v[q]<x)]-.15) if (v[q]<x).any() else None
    res['decay'][nm]={'peak V':round(float(v.max()),2),'to half':f(pk/2),'to 1 V':f(1.),'pulse high V':round(float(p.max()),2),'rests at V':round(float(v[-1]),2)}; a.plot(t-.15,v,color=c,label=nm+' decay')
    if d: td,vd,pd=t,v,p
a.set_xscale('symlog',linthresh=.1); a.set_xlim(-.15,24); a.set_xticks([-.1,0,.1,1,10],['-0.1','0','0.1','1','10']); a.legend(frameon=False); a.set_xlabel('Seconds after the sound stops'); a.set_ylabel('C.V. out, V'); a.set_title('Decay control range',loc='left',fontweight='bold'); fig.tight_layout(); fig.savefig(OUT+'/decay.png',dpi=150)
up=vd>.9*vd.max(); res['rise to 90% ms']=round(float(td[np.argmax(up)])*1e3,1)
# pulse thresholds: a tone that swells and fades over 1.6 s
t,(v,p)=run('SWELL',1.6,[cv,pl],'swell',decay=1); hi=p>2; k=np.argmax(hi); e=len(hi)-1-np.argmax(hi[::-1])
res['pulse']={'on above V':round(float(v[k]),2),'off below V':round(float(v[e]),2),'steady high V':round(float(np.median(p[k:e])),2)}
fig,a=plt.subplots(2,1,figsize=(6,3.8),sharex=True); a[0].plot(td,vd,color=B); a[0].set_ylabel('C.V. out, V'); a[1].plot(td,pd,color=D); a[1].set_ylabel('Pulse out, V'); a[1].set_xlabel('Seconds'); a[0].set_title('Burst from 0 to 0.15 s, shortest decay',loc='left',fontweight='bold'); fig.tight_layout(); fig.savefig(OUT+'/pulse.png',dpi=150)
print(json.dumps(res['decay']),res['rise to 90% ms'],res['pulse'])
json.dump(res,open(OUT+'/results.json','w'),indent=1)
