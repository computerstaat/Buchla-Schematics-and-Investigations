import sys,os,json
H=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[os.environ.get("KISCH",""),os.path.join(H,"..","tools")]
from netlib import Net,ngspice
from concurrent.futures import ThreadPoolExecutor
import numpy as np, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
plt.rcParams.update({"font.family":"DejaVu Sans","font.size":9,"axes.spines.top":False,"axes.spines.right":False,"axes.grid":True,"grid.alpha":.3})
N=Net(sys.argv[1]); OUT=sys.argv[2]; os.makedirs(OUT,exist_ok=True); P=lambda r,p=1:N.pin[r,str(p)]; res={}
BP=dict(b=(12,14,200),d=(19,20,500),f=(25,26,1000),h=(31,32,2000),i=(46,47,3500),g=(53,54,1400),e=(59,60,700),c=(65,66,350)); LV=dict(zip('abcdefghij',(76,78,80,82,84,86,88,90,92,95)))
def run(tag,trims,levels):
    po={f'R{LV[b]}':levels.get(b,0) for b in LV}
    for b,(t,q,_) in BP.items(): po[f'R{t}'],po[f'R{q}']=trims[b]
    f=f'{OUT}/{tag}'; o=[P(f'J{i+2}') for i in range(10)]+[P('J12')]
    ngspice(N.spice(pots=po)+[f"VP {P('J51')} 0 15",f"VN {P('J53')} 0 -15",f"VI {P('J1')} 0 0 AC 1"],f+'.cir',['ac dec 120 10 40k',f'wrdata {f}.txt '+' '.join(f'vdb({n})' for n in o)],60)
    d=np.loadtxt(f+'.txt'); return d[:,0],{k:d[:,1+2*i] for i,k in enumerate([*'abcdefghij','sum'])}
if __name__=='__main__':
    T={b:(.5,.5) for b in BP}; full={b:1 for b in LV}
    f,m=run('ends',T,full); res['trimmers in the middle']={b:[round(float(f[m[b].argmax()])),round(float(m[b].max()),1)] for b in BP}
    # trimming as on a bench: frequency with the 100k trimmer, peak level with the 20k trimmer
    ex=ThreadPoolExecutor(4); G=[(x,y) for x in(0,.25,.5,.75,1) for y in(0.02,.1,.25,.5,1)]
    R=list(ex.map(lambda g:run(f'g{g[0]}_{g[1]}',{b:g for b in BP},full),G)); rng={}
    for b,(t,q,f0) in BP.items():
        pk={g:(float(f[r[1][b].argmax()]),float(r[1][b].max())) for g,r in zip(G,R)}; rng[b]=pk
    res['ranges']={b:dict(freq_at_mid_Q=[round(rng[b][x,.5][0]) for x in(0,1)],level_at_mid_freq=[round(rng[b][.5,y][1],1) for y in(.02,1)]) for b in BP}
    # coordinate search, all bands at once
    T={b:[.5,.5] for b in BP}
    for it in range(60):
        f,m=run('it',{b:tuple(T[b]) for b in BP},full)
        for b,(t,q,f0) in BP.items():
            fp,lv=float(f[m[b].argmax()]),float(m[b].max()); T[b][0]=float(np.clip(T[b][0]+.4*np.log2(f0/fp),0,1)); T[b][1]=float(np.clip(T[b][1]+np.clip(2-lv,-4,4)*.012,.005,1))
    f,m=run('trim',{b:tuple(T[b]) for b in BP},full); res['after trimming to the printed frequency and +2 dB']={b:dict(peak_Hz=round(float(f[m[b].argmax()])),peak_dB=round(float(m[b].max()),1),trims=[round(x,2) for x in T[b]],Q=round(float(f[m[b].argmax()]/np.ptp(f[m[b]>m[b].max()-3])),1)) for b in BP}
    i=np.argmin(abs(m['a']-(m['a'][30]-3))); res['a_minus3']=round(float(f[np.where(m['a']>m['a'].max()-3)[0][-1]])); res['j_minus3']=round(float(f[np.where(m['j']>m['j'].max()-3)[0][0]])); res['a_j_max']=[round(float(m[k].max()),1) for k in'aj']; res['sum_dB_min_max_40_15k']=[round(float(fn(m['sum'][(f>40)&(f<15000)])),1) for fn in(np.min,np.max)]
    f1,m1=run('one',{b:tuple(T[b]) for b in BP},{'f':1}); res['one band only, ALL OUT']=round(float(m1['sum'].max()),1)
    fig,A=plt.subplots(2,1,figsize=(8,6),sharex=True); cm=plt.cm.viridis(np.linspace(0,.9,10))
    for k,c in zip('abcdefghij',cm): A[0].semilogx(f,m[k],color=c,label=k)
    A[0].set_ylim(-40,18); A[0].legend(frameon=False,ncol=5,fontsize=8,loc='upper right'); A[0].set_title('Ten band outputs',loc='left',fontweight='bold'); A[0].set_ylabel('dB')
    A[1].semilogx(f,m['sum'],color='#c0392b',label='all knobs up'); A[1].semilogx(f,m1['sum'],color='#2f6db5',label='only 1 kHz up'); A[1].set_ylim(-40,15); A[1].set_title('ALL OUT',loc='left',fontweight='bold'); A[1].set_xlabel('Hz'); A[1].set_ylabel('dB'); A[1].legend(frameon=False); fig.tight_layout(); fig.savefig(OUT+'/response.png',dpi=150)
    json.dump(res,open(OUT+'/results.json','w'),indent=1); [print(k,v) for k,v in res.items()]
