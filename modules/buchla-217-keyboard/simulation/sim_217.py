import sys,os,json,re
H=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[os.environ.get("KISCH",""),os.path.join(H,"..","tools")]
from netlib import Net,ngspice
from concurrent.futures import ThreadPoolExecutor
import numpy as np, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
plt.rcParams.update({"font.family":"DejaVu Sans","font.size":9,"axes.spines.top":False,"axes.spines.right":False,"axes.grid":True,"grid.alpha":.3})
N=Net(sys.argv[1]); N.ujt_k=.5; N.ujt_c='.3u'; OUT=sys.argv[2]; os.makedirs(OUT,exist_ok=True); P=lambda r,p=1:N.pin[r,str(p)]; res={}; num=lambda r:int(re.sub(r'\D','',r))
SUP=[f"V1 {P('R601',2)} 0 15",f"V2 {P('R602',2)} 0 -15",f"V3 {P('J51')} 0 24",f"V4 {P('J52')} 0 5",f"V5 {P('IC3',4)} 0 -5",'.option method=gear']
CLK={'R131','R132','R133','R134','R135','R136','R137','R140','R141','R142','C33','C34','Q19','Q20','IC13','IC14','IC15','IC16','IC17','IC18'}
STRIP={r for r in N.lib if r not in CLK and r[0]!='J' and num(r)<={'R':65,'C':16,'Q':9,'D':5,'I':6}[r[0]]}|{'R319','R328','R336','C305'}
KEY17=lambda k:{f'R{1001+21*k+i}' for i in range(21)}|{f'C{1001+6*k+i}' for i in range(5)}|{f'Q{1001+7*k+i}' for i in range(7)}|{f'D{1001+6*k+i}' for i in range(6)}|{f'R{1501+k}'}
KEY4=lambda k:{f'R{2001+27*k+i}' for i in range(27)}|{f'C{2001+7*k+i}' for i in(0,1,2,3,4,6)}|{f'Q{2001+7*k+i}' for i in range(7)}|{f'D{2001+7*k+i}' for i in range(7)}|{f'R{2501+k}',f'IC{2001+k}'}
COM17={f'R{i}' for i in range(1358,1369)}|{'Q1120','IC1001','IC1002','C1103','D1103','D1104','D1106'}; STAIR17={f'R{i}' for i in range(1369,1420)}|{f'Q{i}' for i in range(1121,1137)}|{'C1104','IC1003'}; STAIR4={f'R{i}' for i in range(2114,2126)}|{'Q2029','Q2030','Q2031','C2029','IC2006'}
def run(tag,keep,extra,T,step,o,pots={},t0=0):
    keep={r for r in keep if r in N.lib}; f=f'{OUT}/{tag}'; ngspice(N.spice(pots=pots,skip=set(N.lib)-keep)+SUP+extra,f+'.cir',[f'tran {step} {T} {t0} {step}',f'wrdata {f}.txt '+' '.join(f'v({n})' for n in o)],100); d=np.loadtxt(f+'.txt'); return d[:,0],d[:,1::2].T
F=10400; TT=1/F; OUTS=[('IC16',8),('IC16',6),('IC17',6),('IC17',3),('IC16',11),('IC16',3),('IC17',11),('IC17',8)]
PH=[f"VPH{i} {P(*p)} 0 PULSE(0 5 {i*TT/8+TT} 200n 200n {TT/2-2e-7} {TT})" for i,p in enumerate(OUTS)]+[f"VRF {P('IC15',5)} 0 PULSE(5 0 {2*TT/8+TT} 200n 200n {TT/2-2e-7} {TT})"]
HFP={'R134','R135','R136','R137','R140','R141','R142','C34','Q19','IC18'} # the amplifier of the touch signal, driven by an ideal reference phase
O=[P('IC1',6),P('IC3',6),P('Q7',3),P('J19'),P('J17'),P('J18')]
def strip(tag,pos,C,o=O,T=.014,step='.3u',pots={}): # finger at pad 1..8, C in pF; 3 pF of stray capacitance at each pad
    X=[f"CP{k} {P(f'J{k}')} 0 {(max(0,1-abs(pos-k))*C if C else 0)+3}p" for k in range(1,9)]; return run(tag,STRIP,PH+X,T,step,o,{'R2':.12,'R7':.48,**pots})
def keys(tag,parts,touch,T,o,pots={},step='2u'): # touch: jack -> (pF, on, off)
    X=[PH[8],'.model TS SW(VT=.5 VH=.1 RON=1k ROFF=1e12)']
    for i,(j,(c,a,b)) in enumerate(touch.items()): n=P(j); X+=[f'CS{i} {n} 0 8p',f'ST{i} {n} tp{i} ct{i} 0 TS',f'CT{i} tp{i} 0 {c}p',f'VT{i} ct{i} 0 PULSE(0 1 {a} .1m .1m {b-a} 99)']
    return run(tag,parts|HFP,X,T,step,o,pots)
def stair(parts,q,n,j,k,tag): # address voltage with key k selected
    X=[f"VA{i} {N.pin[q(i)]} 0 {14.9 if i==k else 0}" for i in range(n)]; f=f'{OUT}/{tag}{k}'; ngspice(N.spice(skip=set(N.lib)-parts)+SUP+X,f+'.cir',['op',f'wrdata {f}.txt v({P(j)}) v({P(j)})'],60); return round(float(np.loadtxt(f+'.txt').ravel()[1]),2)
if __name__=='__main__':
    ex=ThreadPoolExecutor(4); part=sys.argv[3] if len(sys.argv)>3 else 'all'; S=ex.submit
    ck=S(run,'clock',CLK,[],.6e-3,'.1u',[P('IC13',3),P('IC16',8),P('IC18',6)],{},.1e-3)
    st={(p,c):S(strip,f'strip{p}_{c}',p,c) for p,c in [(p,70) for p in range(1,9)]+[(4,c) for c in(0,10,20,40,150,300)]}; tr={(r,p):S(strip,f'trim{r}{p}',p,70,pots={'R24':r}) for r in(0.,1.) for p in(1,8)}
    wv=S(strip,'wave',3,70,[P('IC1',6),P('Q3',3),P('IC15',5),P('IC2',6)],.0065,'.2u')
    CC=(0,20,40,70,100,150,300); V=[P('Q1001',3),P('J1041'),P('Q1004',3),P('J1021')]; pr={(p,c):S(keys,f'press{p}_{c}',KEY17(0)|COM17,{'J1001':(c,.002,9)},.05,V,{'R1002':p}) for c in CC for p in(.25,.5,.75,1.)}
    p4={c:S(keys,f'four{c}',KEY4(0),{'J2001':(c,.002,9)},.05,[P('J2031'),P('J2021')],{'R2002':.5}) for c in CC}
    sq=S(keys,'seq',KEY17(0)|KEY17(1)|COM17,{'J1001':(100,.03,.09),'J1002':(100,.13,.19)},.23,[P('J1041'),P('J1021'),P('J1022'),P('Q1007',3),P('Q1014',3),P('J1042')],{'R1002':.5,'R1023':.5,'R1021':.7,'R1042':.3})
    s17={k:S(stair,STAIR17,lambda i:(f'R{1415-3*i}','1') ,16,'J1044',k,'st17_') for k in range(17)}; s4={k:S(stair,STAIR4,lambda i:(f'R{2121-3*i}','1'),3,'J2044',k,'st4_') for k in range(4)}
    t,v=ck.result()
    def freq(x): m=(x.max()+x.min())/2; e=np.flatnonzero((x[:-1]<m)&(x[1:]>=m)); return round(float((len(e)-1)/(t[e[-1]]-t[e[0]])))
    res['clock']=dict(clock_Hz=freq(v[0]),phase_Hz=freq(v[1]),touch_signal_V=[round(float(v[2].min()),1),round(float(v[2].max()),1)])
    D={}
    for k,j in st.items(): t,v=j.result(); m=t>.012; D[k]=[round(float(x[m].mean()),2) for x in v[1:]]
    res['strip: finger 70 pF at pad: position, pressure, pulse']={p:[D[p,70][2],D[p,70][3],D[p,70][4]] for p in range(1,9)}; res['strip: finger at pad 4, pF: position, pressure, pulse']={c:[D[4,c][2],D[4,c][3],D[4,c][4]] for c in(0,10,20,40,70,150,300)}
    res['strip: position with R24 at 0 and full, pads 1 and 8']={str(k):round(float(j.result()[1][3][j.result()[0]>.012].mean()),2) for k,j in tr.items()}
    K={}
    for k,j in pr.items(): t,v=j.result(); m=t>.045; K[k]=[round(float(x[m].mean()),2) for x in v]
    for p in(.25,.5,.75,1.): res[f'17 keys, knob {p}: touch pF: pressure, pulse']={c:[K[p,c][1],K[p,c][3]] for c in CC}
    res['4 keys, knob 0.5: touch pF: pressure, pulse']={c:[round(float(x[j.result()[0]>.045].mean()),2) for x in j.result()[1]] for c,j in p4.items()}
    t,v=sq.result(); res['two keys in turn: pressure, pulse 0, pulse 1, key line 0, key line 1, variable voltage']={n:[round(float(x[(t>a)&(t<b)].mean()),2) for x in v] for n,(a,b) in {'key 0 held':(.08,.089),'released':(.12,.129),'key 1 held':(.18,.189),'released again':(.22,.23)}.items()}
    res['address voltage 17']={k:j.result() for k,j in s17.items()}; res['address voltage 4']={k:j.result() for k,j in s4.items()}
    json.dump(res,open(OUT+'/results.json','w'),indent=1); [print(k,v_) for k,v_ in res.items()]
    tw,w=wv.result(); fig,ax=plt.subplots(4,1,figsize=(8.6,4.6),sharex=True); m=(tw>.0062)&(tw<.0065)
    for a,x,n in zip(ax,w,('tone after\nIC1','Q3','reference\nphase','latch IC2')): a.plot(tw[m]*1e6-6200,x[m]); a.set_ylabel(n+', V',fontsize=8)
    ax[3].set_xlabel('microseconds'); fig.tight_layout(); fig.savefig(OUT+'/phase.png',dpi=150)
    fig,ax=plt.subplots(1,2,figsize=(8.6,3)); ax[0].plot(range(1,9),[D[p,70][2] for p in range(1,9)],'o-',ms=4); ax[0].set_xlabel('pad under the finger'); ax[0].set_ylabel('position output, V')
    for p in(.25,.5,.75,1.): ax[1].plot(CC,[K[p,c][1] for c in CC],'o-',ms=3,label=f'trimmer at {p:.0%}')
    ax[1].set_xlabel('touch capacitance on a key, pF'); ax[1].set_ylabel('pressure output, V'); ax[1].legend(fontsize=8); fig.tight_layout(); fig.savefig(OUT+'/touch.png',dpi=150)
    fig,ax=plt.subplots(3,1,figsize=(8.6,4.4),sharex=True); T=t*1e3
    for a,s in zip(ax,(((v[0],'pressure'),(v[5],'variable voltage')),((v[1],'pulse 0'),(v[2],'pulse 1')),((v[3],'key line 0'),(v[4],'key line 1')))): [a.plot(T,x,label=n) for x,n in s]; a.legend(fontsize=8,loc='upper left'); a.set_ylabel('V'); [a.axvspan(x,x+60,color='k',alpha=.07,lw=0) for x in(30,130)]
    ax[2].set_xlabel('milliseconds'); fig.tight_layout(); fig.savefig(OUT+'/keys.png',dpi=150)
