import sys,os,json,re
H=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[os.environ.get("KISCH",""),os.path.join(H,"..","tools")]
from netlib import Net,ngspice
from concurrent.futures import ThreadPoolExecutor
import numpy as np, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
plt.rcParams.update({"font.family":"DejaVu Sans","font.size":9,"axes.spines.top":False,"axes.spines.right":False,"axes.grid":True,"grid.alpha":.3}); CO=dict(A="#2f6db5",B="#c0392b",C="#2c9c69",D="#e08a1e")
N=Net(sys.argv[1]); OUT=sys.argv[2]; os.makedirs(OUT,exist_ok=True); P=lambda r,p=1:N.pin[r,str(p)]
O=dict(C=P('IC34',6),B=P('IC35',6),D=P('IC36',6),A=P('IC37',6)); PRE=P('IC6',6)
def run(tag,cases,lvl=None,r21='56k',r34='68k',vr=('40k','40k','40k','40k')):
    """cases: (level CV, up CV, right CV); returns node voltages and gains at 1 kHz from the audio input"""
    N2=Net(sys.argv[1]); N2.val.update({'R21':r21,'R34':r34}); N2.val.update({f'VR{i+1}':v for i,v in enumerate(vr)}); N2.val.update({f'VR{i}':'40k' for i in range(5,17)})
    L=N2.spice(pots={'R11':0,'R54':0,'R97':0,'R140':0},switch={'S1':True})+[f"V{k} {N.rail[k+'V']} 0 {k}" for k in('+15','-15','+24','+5')]+[f"RL5 {N.rail['-5V']} 0 1.2k",f"VAUD {P('J14')} 0 0 AC 1",f"VLEV {P('J13')} 0 0",f"VUP {P('J15')} 0 0",f"VRI {P('J17')} 0 0"]
    ctl=[]; q={'xl':P('R38',1),'xh':P('IC5',6),'ul':P('VT2',1),'uh':P('IC4',6),'uk':P('VT2',2),'lev':P('VT1',1),'j_up':P('J11'),'j_right':P('J12'),'m5':N.rail['-5V']}
    for l,u,r in cases:
        ctl+=[f'alter VLEV dc={l}',f'alter VUP dc={u}',f'alter VRI dc={r}','op']+[f'print v({n})' for n in q.values()]+[f'print i(VLVT{i})' for i in range(1,8)]+['ac lin 1 1k 1k']+[f'print vdb({n})' for n in(PRE,*O.values(),P('J6'))]
    t=ngspice(L,f'{OUT}/{tag}.cir',ctl,100); v=[float(x) for x in re.findall(r'^\S+ = (\S+)',t,re.M)]; K=[*q]+[f'i{i}' for i in range(1,8)]+['pre',*O,'mon']
    assert len(v)==len(K)*len(cases),(len(v),t[-900:]); return [dict(zip(K,v[i*len(K):])) for i in range(len(cases))]
LV=[0,.5,1,2,3,4,6,8,10,12,14,15]; X=[0,1,2,3,4,5,6,7,8,9,10,11,12,13,14,15,16,17,18]; TAB=[68,51,47,43,27]
jobs=dict(level=lambda:run('level',[(l,0,0) for l in LV]),up=lambda:run('up',[(15,u,0) for u in X]),right=lambda:run('right',[(15,0,r) for r in X]),up27=lambda:run('up27',[(15,u,0) for u in X],r21='27k',r34='27k'),corners=lambda:run('corners',[(15,a,b) for a,b in((0,0),(10,0),(10,10),(0,10),(5,5))],r21='27k',r34='27k'),
 j1=lambda:run('j1',[(15,0,0)],vr=('20k','80k','40k','40k')),j2=lambda:run('j2',[(15,0,0)],vr=('60k','25k','40k','40k')),**{f't{k}':(lambda k=k:run(f't{k}',[(15,u,0) for u in np.arange(9,19.01,.25)],r21=f'{k}k')) for k in TAB})
with ThreadPoolExecutor(4) as ex: R=dict(zip(jobs,ex.map(lambda f:f(),jobs.values())))
rd=lambda d:{k:round(x*(1e3 if re.match(r'i\d',k) else 1),2) for k,x in d.items()}
res={'level dB (pre)':{l:round(d['pre'],1) for l,d in zip(LV,R['level'])},'level LED mA':{l:round(d['i1']*1e3,2) for l,d in zip(LV,R['level'])},'corners, 27k':[rd(d) for d in R['corners']],'up at 0, 10, 14, 16 V, 56k':[rd(R['up'][i]) for i in(0,10,14,16)],'right 10, 16, 18 V, 68k':[rd(R['right'][i]) for i in(10,16,18)],'joystick centre, both ways':[round(R['level'][0]['j_up'],2),round(R['j1'][0]['j_up'],2),round(R['j2'][0]['j_up'],2)],'reverse V on VT3 at up CV 12, 15 V, 27k':[round(R['up27'][i]['uk']-R['up27'][i]['uh'],1) for i in(12,15)],'IC4 output at 10, 12, 15 V, 27k':[round(R['up27'][i]['uh'],1) for i in(10,12,15)],'monitor dB':round(R['level'][0]['mon'],2)}
u=np.arange(9,19.01,.25); res['CV for -40 dB']={}
for k in TAB:
    g=np.array([max(d['D'],d['A'])-max(d['C'],d['B']) for d in R[f't{k}']]); i=np.argmax(g<-40); res['CV for -40 dB'][k]=round(float(np.interp(-40,[g[i],g[i-1]],[u[i],u[i-1]])),2) if (g<-40).any() else None
fig,a=plt.subplots(1,3,figsize=(9.6,3),sharey=True)
a[0].plot(LV,[d['pre'] for d in R['level']],color='#444'); a[0].set(xlabel='Level CV, V',ylabel='dB at 1 kHz',title='Level (IC6)',ylim=(-70,15))
for ax,k,t in((a[1],'up','Up CV, 1971 values'),(a[2],'up27','Up CV, 27k as in 1984')):
    for o in 'BA': ax.plot(X,[d[o] for d in R[k]],color=CO[o],label='output '+o)
    ax.set(xlabel='Up CV, V',title=t); ax.legend(frameon=False,fontsize=8)
fig.tight_layout(); fig.savefig(OUT+'/gains.png',dpi=150)
json.dump(res,open(OUT+'/results.json','w'),indent=1); [print(k,v) for k,v in res.items()]
