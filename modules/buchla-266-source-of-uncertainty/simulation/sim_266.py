import sys,os,json
H=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[os.environ.get("KISCH",""),os.path.join(H,"..","tools")]
from netlib import Net,ngspice
from concurrent.futures import ThreadPoolExecutor
import re,numpy as np, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
plt.rcParams.update({"font.family":"DejaVu Sans","font.size":9,"axes.spines.top":False,"axes.spines.right":False,"axes.grid":True,"grid.alpha":.3})
N=Net(sys.argv[1]); OUT=sys.argv[2]; os.makedirs(OUT,exist_ok=True); P=lambda r,p=1:N.pin[r,str(p)]; res={}
SUP=[f"VP {P('J51')} 0 15",f"VN {P('J53')} 0 -15",f"VL {P('J54')} 0 12"]
# noise chip: a 17 stage shift register clocked at 80 kHz (typical), seeded, 0.6 s long
def bits(n,s=0x1ACE5):
    o=[]
    for _ in range(n): o.append(s&1); s=(s>>1)|(((s^(s>>3))&1)<<16)
    return np.array(o)
def pwl(name,node,t,v): return f'{name} {node} 0 PWL('+'\n+ '.join(f'{x:.7f} {y:.3f}' for x,y in zip(t,v))+')'
TB=1/80e3; _b=bits(48000); _t=np.arange(48000)*TB; NOISE='PWL('+'\n+ '.join(f'{a:.7f} {13.5*x} {a+TB-3e-7:.7f} {13.5*x}' for a,x in zip(_t,_b))+')'
def nodes_of(r): return {n for (q,p),n in N.pin.items() if q==r}
def keep(*pat): # keep the parts named by the ranges
    k=set()
    for x in ' '.join(pat).split():
        m=re.match(r'([A-Z]+)(\d+)(?:-(\d+))?$',x); a=int(m[2]); b=int(m[3] or a); k|={f'{m[1]}{i}' for i in range(a,b+1)}
    return [r for r in N.lib if r not in k]
SUPPLY='R127-128 C11-12 R55-58 C5 '
QUANT=SUPPLY+'IC1-8 R1-54 R403 R120-123 C1-4 D2-6 Q1-2 D7-8'
STORED=SUPPLY+'IC1 IC3 IC8-12 R59-119 R513 R516 R124-132 C6-10 D10-20 Q3-4'
NOISEP=SUPPLY+'IC21-22 IC24 R201-226 R612 C201-209 C228 R319-322'
FL={1:SUPPLY+'IC23 IC25-27 R227-244 R631 R636 R638 C210-215 C611-612 VT1-2 D201-202 D205 Q21 R314 R318',2:SUPPLY+'IC23 IC25-26 IC28 R245-264 R653 C216-221 C617-618 VT3-4 D203-204 D206 Q22 R315'}
SH=SUPPLY+'IC29-33 IC35 R265-299 R300-302 R313 C222-226 C623 C626 D207-208 IC34 R312 C227'
INT=SUPPLY+'IC34-35 R300-317 C227 Q231-232 Q24 D209'
def run(tag,parts,T,step,nd,extra=(),opt='',uic=True,**kw):
    f=f'{OUT}/{tag}'
    if os.path.exists(f+'.txt'): os.remove(f+'.txt')
    log=ngspice(N.spice(skip=keep(parts),**kw)+SUP+list(extra)+['.option method=gear itl4=200 '+opt],f+'.cir',[f'tran {step} {T} 0 {step*2}'+(' uic' if uic else ''),f'wrdata {f}.txt '+' '.join(f'v({n})' for n in nd)],400)
    d=np.loadtxt(f+'.txt')
    if d[-1,0]<.99*T: raise SystemExit(f'{tag} stopped at {d[-1,0]}\n'+log[-1500:])
    return d[:,0],[d[:,1+2*i] for i in range(len(nd))]
def pulses(j,per,t0=.05): return f'VPU {P(j)} 0 PULSE(0 10 {t0} 10u 10u 5m {per})'
def at(t,v,per,n0,n,t0=.05): return np.interp(t0+per*np.arange(n0,n0+n)+.7*per,t,v)
def quant(k,cv=None): # knob k: 0 = few states, 1 = many
    n=300; per=.02; t,v=run(f'q{int(k*100)}',QUANT,per*n+.1,1e-4,[P('J3'),P('J4'),P('IC3',10)],[pulses('J1',per)],pots={'R121':k}); a,b=(at(t,x,per,20,n-20) for x in v[:2]); uni=lambda x:sorted(set(np.round(x*20).astype(int)/20))
    def cl(x):
        x=np.sort(x); g=np.split(x,np.where(np.diff(x)>.08)[0]+1); return [(round(float(i.mean()),2),len(i)) for i in g]
    return dict(control=round(float(v[2][-1]),2),two_n=cl(a),n_plus_1=cl(b),t=t,v=v)
def stored(k):
    n=300; per=.02; t,v=run(f's{int(k*100)}',STORED,per*n+.1,1e-4,[P('J8'),P('J7'),P('IC12',3),P('IC12',12)],[pulses('J5',per)],pots={'R124':k}); return t,v,at(t,v[0],per,20,n-20),at(t,v[1],per,20,n-20)
def noise():
    N.noise=NOISE; o=[P('IC21',3),P('IC21',4),P('IC21',10)]; T=.55; t,v=run('noise',NOISEP,T,2e-6,o+[P('IC22',4),P('IC22',10)]); g=np.arange(.05,T,1e-5); w=[np.interp(g,t,x) for x in v]; np.save(OUT+'/tri.npy',w[3]); return g,w
def ac():
    N.noise='dc 6.75 ac 1'; o=[P('IC21',3),P('IC21',4),P('IC21',10)]; f=OUT+'/ac'; ngspice(N.spice(skip=keep(SUPPLY+'IC1 IC21 R201-216 R612 C201-208 C228 IC24'))+SUP,f+'.cir',['ac dec 30 10 30k',f'wrdata {f}.txt '+' '.join(f'vdb({n})' for n in o)],60); d=np.loadtxt(f+'.txt'); return d[:,0],[d[:,1+2*i] for i in range(3)]
def flux(h,k,T,cv=0):
    tri=np.load(OUT+'/tri.npy')[::10]; n=int(T/1e-4); v=np.resize(tri,n); tr=P('IC22',4); b=20*(h>1); ic=25; j=14 if h==1 else 18
    nd=[P('IC25',5 if h==1 else 9),P('IC23',10 if h==1 else 4),P(f'IC{26+h}',3),P(f'J{j+1}'),P(f'VT{2*h}',1)]
    return run(f'f{h}_{int(k*100)}',FL[h],T,2e-4,nd,[pwl('VTR',tr,np.arange(n)*1e-4,v),f'VCV {P(f"J{j}")} 0 {cv}'],pots={f'R{313+h}':k})
def sh():
    T=.9; t,v=run('sh',SH,T,2e-5,[P(x) for x in('J23','J24','J25','J27','J28','J26')]+[P('IC32',12)],[f'VIN {P("J22")} 0 SIN(5 4 2.3)',pulses('J26',.1)]); return t,v
def integ(k,cv=0):
    T={0:.2,.5:.2,1:4}.get(k,1); T=dict(((0,.4),(.5,1),(1,12)))[k]; t,v=run(f'i{int(k*100)}',INT,T,T/8000,[P('J31'),P('IC34',5)],[f'VIN {P("J30")} 0 PULSE(0 5 {T*.1} 1u 1u {T*.4} {T*2})',f'VT {P("J29")} 0 {cv}'],pots={'R317':k,'R316':.5}); return t,v
if __name__=='__main__':
    J={**{f'q{i}':(lambda i=i:quant(i/100)) for i in(2,18,35,53,71,95)},**{f's{i}':(lambda i=i:stored(i/100)) for i in(0,25,50,75,100)},'noise':noise,'ac':ac,'sh':sh,**{f'i{i}':(lambda i=i:integ(i/100)) for i in(0,50,100)},**{f'f{h}_{i}':(lambda h=h,i=i:flux(h,i/100,T)) for h,i,T in((1,0,30),(1,50,8),(1,100,4),(2,50,8))}}
    want=sys.argv[3:] or list(J); n0=[k for k in want if k in('noise','ac')]; R={k:J[k]() for k in n0}
    with ThreadPoolExecutor(4) as ex: R.update(zip([k for k in want if k not in n0],ex.map(lambda k:J[k](),[k for k in want if k not in n0])))
    for k,x in R.items():
        if k[0]=='q': res[k]={a:b for a,b in x.items() if a not in 'tv'}
        elif k[0]=='s' and k!='sh': res[k]=dict(out1=[round(float(q),2) for q in np.percentile(x[2],[0,10,25,50,75,90,100])],levels1=len(set(np.round(x[2]*50))),out2=[round(float(q),2) for q in np.percentile(x[3],[0,10,25,50,75,90,100])])
        elif k=='noise':
            g,w=x; res[k]=dict(rms=[round(float(q.std()),2) for q in w[:3]],triangle=[round(float(q),2) for q in np.percentile(w[3],[1,50,99])],tri_Hz=round(float(((w[4][1:]>0)&(w[4][:-1]<=0)).sum()/(g[-1]-g[0]))))
        elif k=='ac': F,Y=x; res[k]={n:{q:round(float(np.interp(q,F,y)),1) for q in(20,100,1000,5000,10000)} for n,y in zip(('+3','-3','flat'),Y)}
        elif k=='sh':
            t,v=x; q=.05+.1*np.arange(8)+.05; res[k]={n:[round(float(np.interp(a,t,y)),2) for a in q] for n,y in zip(('in-ish','x'),[5+4*np.sin(2*np.pi*2.3*(t-.047+.0))]*1)}; res[k].update({n:[round(float(np.interp(a,t,y)),2) for a in q] for n,y in zip(('out1','out2','alt'),v)}); res[k]['pulse2 max, width ms']=[round(float(v[3].max()),1),[round(float(((v[i]>4)[:-1]*np.diff(t)).sum()/4*1e3),2) for i in(3,4)]]; res[k]['oneshot ms']=round(float(((v[6]<5)[:-1]*np.diff(t)).sum()/9*1e3),2)
        elif k[0]=='i':
            t,v=x; T=t[-1]; b=t>=T*.1; tt=t[b]-T*.1; y=v[0][b]; e=y[tt<T*.4][-1]; res[k]=dict(final=round(float(e),2),ms_to_63=round(float(tt[np.argmax(y>=.632*5)]*1e3),2) if y.max()>3.2 else None,bias_uA=None)
        else:
            t,v=x; b=t>t[-1]*.3; e=t[1:][(v[0][1:]>7)&(v[0][:-1]<=7)]; res[k]=dict(clock_Hz=round(float(1/np.median(np.diff(e))),2) if len(e)>2 else len(e),sampled=[round(float(f(v[1][b])),2) for f in(min,max)],smooth=[round(float(f(v[2][b])),2) for f in(min,max)],out=[round(float(f(v[3][b])),2) for f in(min,max)])
    for k,x in res.items(): print(k,x)
    if not sys.argv[3:]:
        json.dump(res,open(OUT+'/results.json','w'),indent=1)
        fig,A=plt.subplots(2,1,figsize=(8,4.6),sharex=True)
        for a,k in zip(A,('q18','q95')):
            t,v=R[k]['t'],R[k]['v']; b=(t>1)&(t<2.2); a.plot(t[b],v[0][b],color='#c0392b',label='2ⁿ output'); a.plot(t[b],v[1][b],color='#2f6db5',label='n+1 output'); a.legend(frameon=False,fontsize=7,loc='upper right'); a.set_ylabel('V'); a.set_title({'q18':'Quantized random, states knob at 2','q95':'States knob at 6'}[k],loc='left',fontweight='bold')
        A[1].set_xlabel('s'); fig.tight_layout(); fig.savefig(OUT+'/quantized.png',dpi=150)
        fig,A=plt.subplots(1,4,figsize=(8,2.6),sharex=True); bb=np.arange(0,11,.5)
        for a,(x,l) in zip(A,((R['s50'][2],'Output 1'),(R['s0'][3],'Output 2, knob low'),(R['s50'][3],'Output 2, middle'),(R['s100'][3],'Output 2, high'))): a.hist(x,bb,color='#2f6db5'); a.set_title(l,loc='left',fontsize=8,fontweight='bold'); a.set_xlabel('V')
        A[0].set_ylabel('times'); fig.tight_layout(); fig.savefig(OUT+'/stored.png',dpi=150)
        fig,A=plt.subplots(2,1,figsize=(8,5)); F,Y=R['ac']; r=np.argmin(abs(F-1000))
        for y,c,l in zip(Y,('#c0392b','#2f6db5','#27864a'),('+3 dB/oct','−3 dB/oct','flat')): A[0].semilogx(F,y-y[r],color=c,label=l)
        A[0].set_xlabel('Hz'); A[0].set_ylabel('dB against 1 kHz'); A[0].legend(frameon=False,fontsize=7); A[0].set_title('Noise outputs: response from the noise chip',loc='left',fontweight='bold')
        for k,c,l in(('f1_100','#c0392b','rate knob full'),('f1_50','#27864a','rate knob in the middle')): t,v=R[k]; b=t<4; A[1].plot(t[b],v[3][b],color=c,label=l)
        A[1].legend(frameon=False,fontsize=7); A[1].set_ylabel('V'); A[1].set_xlabel('s'); A[1].set_title('Fluctuating voltage, output 1',loc='left',fontweight='bold'); fig.tight_layout(); fig.savefig(OUT+'/noise.png',dpi=150)
        t,v=R['sh']; fig,A=plt.subplots(2,1,figsize=(8,4.6),sharex=True); A[0].plot(t,5+4*np.sin(2*np.pi*2.3*t),color='#999',label='input')
        for i,c,l in((0,'#c0392b','out 1'),(1,'#2f6db5','out 2')): A[0].plot(t,v[i],color=c,label=l)
        A[0].legend(frameon=False,fontsize=7); A[1].plot(t,v[2],color='#27864a',label='alternating out'); A[1].plot(t,v[3],color='#d98c00',lw=.8,label='pulse out 2'); A[1].plot(t,v[4],color='#888',lw=.8,label='pulse out 1'); A[1].legend(frameon=False,fontsize=7); A[0].set_title('Sample and hold, a pulse every 0.1 s',loc='left',fontweight='bold'); A[1].set_xlabel('s'); [a.set_ylabel('V') for a in A]; fig.tight_layout(); fig.savefig(OUT+'/hold.png',dpi=150)
