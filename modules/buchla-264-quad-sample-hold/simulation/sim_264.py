import sys,os,json,re
H=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[os.environ.get("KISCH",""),os.path.join(H,"..","tools")]
from netlib import Net,ngspice
import numpy as np, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
plt.rcParams.update({"font.family":"DejaVu Sans","font.size":9,"axes.spines.top":False,"axes.spines.right":False,"axes.grid":True,"grid.alpha":.3}); B,D,G="#2f6db5","#c0392b","#3a8a4d"
N=Net(sys.argv[1]); OUT=sys.argv[2]; os.makedirs(OUT,exist_ok=True); P=lambda r,p=1:N.pin[r,str(p)]; res={}
num=lambda r:int(re.sub(r'\D','',r)); adapt=lambda r:num(r)>=500; keep1={'IC1','IC2','IC3','IC4','Q1','Q2','D1','D2','D9','S1','S5','R401','C401','C402'}
sh1=lambda r:r in keep1 or (r[0] in 'RC' and num(r)<100 and not r.startswith('IC'))
rails=[f'V{n} {N.rail[r]} 0 {v}' for n,r,v in(('A','+15V',15),('B','-15V',-15),('C','+5V',5),('D','+24V',24))]
def run(keep,extra,t,sig,tag,dt,pots={},sw={},opt='',start=0):
    L=N.spice(pots=pots,switch=sw,skip=[r for r in N.lib if not keep(r) and r[0]!='J'])+rails+extra+[f'.options method=gear reltol=2e-3 abstol=1n {opt}']; f=f'{OUT}/{tag}'
    r=ngspice(L,f+'.cir',[f'tran {dt} {t} {start} {dt}',f'wrdata {f}.txt '+' '.join(f'v({s})' for s in sig)]); d=np.loadtxt(f+'.txt')
    if d[-1,0]<.99*t: print(tag,'stopped at',d[-1,0],r[-600:])
    return d[:,0],[d[:,2*i+1] for i in range(len(sig))]
# 1. sample and track: pulse (10 V spike, 5 V level, 6 ms long) every 10 ms, slowly swinging input, 0 to 10 V
pul=f'VP {P("J1")} 0 PULSE(0 5 5m 2u 2u 6m 13m)'; vin=f'VI {P("J5")} 0 SIN(5 5 23)'; fm=f'VF {P("J14")} 0 0'; ld=f'RL {P("J9")} 0 100k'
sig=[P('J5'),P('J9'),P('IC2',6),P('J1')];
# find the tuning that makes the offset zero: R1 wiper at 5.13 V
z=5.126/15
fig,a=plt.subplots(3,1,figsize=(6.4,4.6),sharex=True); a[0].set_title('Sample and track',loc='left',fontweight='bold')
for i,(nm,on) in enumerate((('sample',False),('track',True))):
    t,(x,y,g,p)=run(sh1,[pul,vin,fm,ld],.09,sig,nm,5e-6,{'R1':z},{'S1':on,'S5':'3'}); a[i].plot(t*1e3,x,color='#999',lw=1,label='voltage in'); a[i].plot(t*1e3,y,color=(B,G)[i],label=nm+' output'); a[i].legend(frameon=False,ncol=2,loc='upper right',fontsize=8); a[i].set_ylabel('V'); a[i].set_ylim(-.5,14)
    hi=g>0; k=np.flatnonzero(hi[1:]&~hi[:-1]); e=np.flatnonzero(~hi[1:]&hi[:-1]); w=t[e[1]]-t[k[1]]; res[nm]={'gate open us':round(float(w)*1e6,0)}
    err=[]; 
    for j in range(len(e)): q=e[j]; r2=min(len(t)-1,np.searchsorted(t,t[q]+1e-3)); err.append(float(y[r2]-x[q]))
    res[nm]['error after sample mV']=[round(1e3*v) for v in err]
a[2].plot(t*1e3,p,color=D); a[2].set_ylabel('pulse, V'); a[2].set_xlabel('ms'); fig.tight_layout(); fig.savefig(OUT+'/sample_track.png',dpi=150)
# 2. DC accuracy and range in track mode, with the pulse held on
hold=f'VP {P("J1")} 0 PULSE(0 5 1m 2u 2u 1 2)'
xs=[0,1,2.5,5,7.5,10,12,13.5,15]; ys=[]
for x in xs: t,(y,)=run(sh1,[hold,f'VI {P("J5")} 0 {x}',fm,ld],.012,[P('J9')],'dc',2e-5,{'R1':z},{'S1':True,'S5':'3'}); ys.append(round(float(y[-1]),3))
res['dc in']=xs; res['dc out']=ys
tn=[]
for w in(0,.5,1): t,(y,)=run(sh1,[hold,f'VI {P("J5")} 0 5',fm,ld],.012,[P('J9')],'dc',2e-5,{'R1':w},{'S1':True,'S5':'3'}); tn.append(round(float(y[-1])-5,3))
res['tune shift V']=tn; print(res)
t,(y,)=run(sh1,[hold,f'VI {P("J5")} 0 5',f'VF {P("J14")} 0 SIN(0 1 200)',ld],.05,[P('J9')],'fm',2e-5,{'R1':z,'R2':1},{'S1':True,'S5':'3'}); q=t>.03; res['fm gain']=round(float(np.ptp(y[q])/2),3); print(res['fm gain'])
# 3. polyphonic adaptor: 7 notes. 470 pF is added on the shared emitter line for wiring and slow transistors; the last case leaves it out
key=f'VK {P("J15")} 0 PULSE(0 5 1m 2u 2u 2.4m 4m)'
def poly(tag,extra,wire=470):
    s=[P(f'J{16+i}') for i in range(4)]+[P('J15')]+[P(f'Q{508+3*i}',3) for i in range(4)]; return run(adapt,[key]+[f'RL{i} {P("J%d"%(16+i))} 0 100k' for i in range(4)]+extra+[f'CWIRE {P("R518")} 0 {wire}p'],.029,s,tag,5e-7)
for tag,ex,n in(('four voices',[],4),('three voices',[f'VS4 {P("J21")} 0 15'],3),('two voices',[f'VS4 {P("J21")} 0 15',f'VS3 {P("J20")} 0 15'],2),('four voices without wiring capacitance',[],0)):
    t,v=poly(tag.replace(' ','_'),ex,470 if n else 1); seq=[]
    for m in range(7): k=np.searchsorted(t,.0022+.004*m); seq.append([i+1 for i in range(4) if v[i][k]>1.5])
    res[tag]=seq; print(tag,seq)
    if n==4:
        k=np.searchsorted(t,.0062); a0=(t>.0049)&(t<.0055); res['pulse']={'spike V':round(max(float(v[i][a0].max()) for i in range(4)),1),'level V':round(max(float(v[i][k]) for i in range(4)),2)}; print(res['pulse'])
        fig,a=plt.subplots(5,1,figsize=(6.4,4.8),sharex=True); a[0].plot(t*1e3,v[4],color='#555'); a[0].set_ylabel('key')
        for i in range(4): a[i+1].plot(t*1e3,v[i],color=B); a[i+1].set_ylabel(f'out {i+1}'); a[i+1].set_ylim(-1.5,16)
        a[0].set_title('Seven keys played: pulses go round the four outputs',loc='left',fontweight='bold'); a[4].set_xlabel('ms'); fig.tight_layout(); fig.savefig(OUT+'/adaptor.png',dpi=150)
json.dump(res,open(OUT+'/results.json','w'),indent=1)
