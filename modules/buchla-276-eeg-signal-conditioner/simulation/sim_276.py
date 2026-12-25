import sys,os,json
H=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[os.environ.get("KISCH",""),os.path.join(H,"..","tools")]
from netlib import Net,ngspice
from concurrent.futures import ThreadPoolExecutor
import numpy as np, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
plt.rcParams.update({"font.family":"DejaVu Sans","font.size":9,"axes.spines.top":False,"axes.spines.right":False,"axes.grid":True,"grid.alpha":.3})
N=Net(sys.argv[1]); OUT=sys.argv[2]; os.makedirs(OUT,exist_ok=True); P=lambda r,p=1:N.pin[r,str(p)]; res={}
SUP=[f"VP {P('J51')} 0 15",f"VN {P('J52')} 0 -15",f"V5 {P('J54')} 0 5"]
def ac(k):
    pos=dict(S1='124'[k],S2='124'[k]); f=f'{OUT}/ac{k}'; o=[P('J11'),P('J13'),P('J15'),P('J12'),P('IC1',7),P('IC2',1),P('IC2',7),P('IC3',1),P('IC3',7),P('IC1',1)]
    ngspice(N.spice(pots=dict(R55=1,R56=1,R57=1),switch=pos)+SUP+[f"VI {P('J1')} 0 0 AC 1"],f+'.cir',['ac dec 100 .1 1k',f'wrdata {f}.txt '+' '.join(f'vdb({n})' for n in o)],100)
    d=np.loadtxt(f+'.txt'); return d[:,0],d[:,1::2].T
def tran(tag,src,T,pulse='16',mode='1',decay=0):
    f=f'{OUT}/{tag}'; o=[P('J11'),P('J121'),P('IC102',1),P('IC102',7),P('J122'),P('Q101',3)]
    ngspice(N.spice(pots=dict(R55=1,R56=0,R57=0,R126=decay),switch=dict(S1='1',S111=mode,S112=pulse))+SUP+[f"VI {P('J1')} 0 {src}"],f+'.cir',[f'tran .5m {T} 0 .5m',f'wrdata {f}.txt '+' '.join(f'v({n})' for n in o)],300)
    d=np.loadtxt(f+'.txt'); return d[:,0],d[:,1::2].T
edge=lambda f,m:[round(float(x),1) for x in (f[np.where(m>m.max()-3)[0][0]],f[np.where(m>m.max()-3)[0][-1]])]
if __name__=='__main__':

    ex=ThreadPoolExecutor(4); A=[ex.submit(ac,k) for k in range(3)]
    def gated(a,on,off,T): # a sine wave that is on between two times
        t=np.arange(0,T,.001); v=a*np.sin(2*np.pi*20*(t-on))*((t>=on)&(t<off)); return 'PWL('+' '.join(f'{x:.4f} {y:.5f}' for x,y in zip(t,v))+')'
    g=gated(.5,1,3,7); J={n:ex.submit(tran,n,g,7,p,m,d) for n,p,m,d in(('both','16','1',0),('end','14','1',0),('start','36','1',0),('slow','16','1',.2),('signal','36','3',0),('signalboth','16','3',0))}
    R=[a.result() for a in A]; J={k:v.result() for k,v in J.items()}
    for i,k in enumerate(('100','50','25')): f,m=R[i]; res[f'band 1, {k} Hz']=dict(edges=edge(f,m[0]),peak_dB=round(float(m[0].max()),1),peak_Hz=round(float(f[m[0].argmax()]),1))
    f,m=R[0]; res['band 2']=dict(edges=edge(f,m[1]),peak_dB=round(float(m[1].max()),1)); res['input gain dB at 20 Hz']=round(float(np.interp(20,f,m[9])),1); res['signal out vs cv dB']=round(float(m[3].max()-m[0].max()),1); res['C1 edge']=round(float(f[np.where(m[9]>m[9].max()-3)[0][0]]),1)
    for i,k in enumerate(('7 LP','2 HP','4 HP')): f,m=R[i]; res[f'band 3, {k}']=dict(edges=edge(f,m[2]),peak_dB=round(float(m[2].max()),1))
    f,m=R[0]; res['lowpass -3 dB relative to input amp']={n:round(float(f[np.where(m[4+i]-m[9]>-3)[0][-1]]),1) for i,n in enumerate(('100','50','25','13','7'))}
    for n,(t,v) in J.items():
        hi=(v[4]>5)&(t>.5); e=np.flatnonzero(np.diff(hi.astype(int))); res[f'pulse {n}']=dict(cv_peak=round(float(v[0].max()),2),env_max=round(float(v[1].max()),2),env_after_4s=round(float(np.interp(4,t,v[1])),2),pulse=[round(float(np.percentile(v[4],1)),1),round(float(v[4].max()),1)],edges=[(round(float(t[x]),3),'up' if not hi[x] else 'down') for x in e[:8]],n=len(e),det=[round(float(t[x]),3) for x in np.flatnonzero(np.diff(((v[2]>0)&(t>.5)).astype(int)))][:6],det_v=[round(float(v[2].min()),1),round(float(v[2].max()),1)])
    res['filter gains alone, dB']={n:round(float((R[i][1][j]-R[i][1][9]).max()),1) for n,i,j in(('band 1 a',0,0),('band 1 b',1,0),('band 1 c',2,0),('band 2',0,1),('band 3, 7 LP',0,2),('band 3, 2 HP',1,2),('band 3, 4 HP',2,2))}
    json.dump(res,open(OUT+'/results.json','w'),indent=1); [print(k,v) for k,v in res.items()]
    fig,X=plt.subplots(1,1,figsize=(8,3.6)); f=R[0][0]
    for i,k,c in((0,'band 1, 14 to 100 Hz','#c0392b'),(1,'band 1, 14 to 50 Hz','#e08a3c'),(2,'band 1, 14 to 25 Hz','#c9a400')): X.semilogx(f,R[i][1][0],color=c,label=k)
    X.semilogx(f,R[0][1][1],color='#2e8b57',label='band 2, 8 to 13 Hz')
    for i,k,c in((0,'band 3, 1 to 7 Hz','#2f6db5'),(1,'band 3, 2 to 7 Hz','#6a51a3'),(2,'band 3, 4 to 7 Hz','#8c8c8c')): X.semilogx(f,R[i][1][2],color=c,label=k)
    X.set_ylim(-30,45); X.set_xlim(.3,400); X.set_xlabel('Hz'); X.set_ylabel('gain, dB'); X.set_title('The three bands, level knobs fully up',loc='left',fontweight='bold'); X.legend(frameon=False,fontsize=8,ncol=2,loc='upper right'); plt.tight_layout(); plt.savefig(OUT+'/bands.png',dpi=170); plt.close()
    fig,X=plt.subplots(4,1,figsize=(8,6.4),sharex=True); t,v=J['both']
    X[0].plot(t,v[0],color='#444',lw=.6); X[0].set_title('CV OUT 1: a 20 Hz wave arrives for two seconds',loc='left',fontweight='bold'); X[1].plot(t,v[1],color='#2f6db5',label='decay knob at minimum'); X[1].plot(J['slow'][0],J['slow'][1][1],color='#e08a3c',label='decay knob at 200k'); X[1].legend(frameon=False,fontsize=8); X[1].set_title('ENVELOPE OUT',loc='left',fontweight='bold')
    X[2].plot(t,v[2],color='#2e8b57'); X[2].set_title('Level detector, IC102 pin 1',loc='left',fontweight='bold')
    for n,c,o,l in(('start','#c0392b',0,'start only'),('end','#6a51a3',0,'end only')): X[3].plot(J[n][0],J[n][1][4],color=c,lw=1,label=l)
    X[3].legend(frameon=False,fontsize=8); X[3].set_title('PULSE OUT, switch at ENV',loc='left',fontweight='bold'); X[3].set_xlabel('seconds'); [a.set_ylabel('V') for a in X]; plt.tight_layout(); plt.savefig(OUT+'/envelope.png',dpi=170)
