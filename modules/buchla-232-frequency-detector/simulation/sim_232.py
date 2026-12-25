import sys,os,json,re
H=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[os.environ.get("KISCH",""),os.path.join(H,"..","tools")]
from netlib import Net,ngspice
from concurrent.futures import ThreadPoolExecutor
import numpy as np, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
plt.rcParams.update({"font.family":"DejaVu Sans","font.size":9,"axes.spines.top":False,"axes.spines.right":False,"axes.grid":True,"grid.alpha":.3}); B,D="#2f6db5","#c0392b"
N=Net(sys.argv[1]); OUT=sys.argv[2]; os.makedirs(OUT,exist_ok=True); P=lambda r,p=1:N.pin[r,str(p)]; res={}
N.val['C103']='2200p' # no value on the original
num=lambda r:int(re.sub(r'\D','',r) or 0)
rear={r for r in N.lib if (r[0]=='R' and (num(r)>=101 or num(r) in(55,56,57))) or r in('C15','Z1','Q6','Q71','Q72','Q8','Q9','Q10') or (r[0]=='C' and num(r)>=101) or (r[0]=='D' and num(r)>=25) or (r[:2]=='IC' and num(r)>=9)}
SUP=[f"V1 {N.rail['+15V']} 0 15",f"V2 {N.rail['-15V']} 0 -15",f"V3 {N.rail['+24V']} 0 24",f"V4 {N.rail['-5V']} 0 -5"]
def back(f): # frequency to voltage, driven by a clean 4 V sine in place of the filter
    T=max(6/f,.012); fn=f'{OUT}/b{f}'; ngspice(N.spice(skip=(set(N.lib)-rear)|{'Z2'})+SUP+[f"VS {P('R55')} 0 SIN(0 4 {f})"],fn+'.cir',[f'tran .3u {T} 0 .3u',f"wrdata {fn}.txt v({P('J7')}) v({P('IC11',3)}) v({P('IC10',6)}) v({P('R55')}) v({P('IC9',6)})"],160); return f,np.loadtxt(fn+'.txt')[:,[0,1,3,5,7,9]]
def front(a): # level control and filter, with a strong second and third harmonic
    f,amp=a; N.opto_k=10e3; fn=f'{OUT}/f{f}_{amp}'; T=2; L=N.spice(skip=rear|{'Z2'})+SUP+[f"VT {P('J3')} 0 0",f"BS {P('J1')} 0 V={amp}*(sin(2*pi*{f}*time)+0.8*sin(4*pi*{f}*time+1)+0.6*sin(6*pi*{f}*time))"]
    ngspice(L,fn+'.cir',[f'tran {1/f/80} {T} {T-.3} {1/f/80}',f"wrdata {fn}.txt v({P('J1')}) "+' '.join(f'v({P(f"IC{i}",6)})' for i in(2,4,5,6,7,8))],160); d=np.loadtxt(fn+'.txt')
    n=4096; t=np.linspace(T-10/f,T,n,False); R=[]
    for c in range(7): y=np.interp(t,d[:,0],d[:,1+2*c]); Y=abs(np.fft.rfft(y)); R.append([round(float(Y[10])*2/n,2),round(100*float(Y[20]/Y[10]),1),round(100*float(Y[30]/Y[10]),1)])
    return a,R,d
with ThreadPoolExecutor(4) as ex: b=ex.map(back,[50,100,200,400,800,1600,3200]); fr=ex.map(front,[(200,.5),(200,.05),(800,.5),(1600,.5)]); b=list(b); fr=list(fr)
fs=[];vs=[]
for f,d in b:
    e=np.flatnonzero(np.diff((d[:,3]>0).astype(int))==1); g=np.flatnonzero(np.diff((d[:,3]>0).astype(int))==-1); v=d[e[-1],1]; fs.append(f); vs.append(v); res[f'{f} Hz']=[round(float(v),2),'settled '+str(abs(v-d[e[-2],1])<.02)]
    if f==400:
        res['pulse us']=round(float((d[g[g>e[2]][0],0]-d[e[2],0])*1e6)); m=(d[:,0]>.0065)&(d[:,0]<.0125); fig,a=plt.subplots(4,1,figsize=(7,5.2),sharex=True)
        for x,c,n in zip(a,(4,5,3,2),('IC8 out','IC9 out','IC10 out','IC11 in')): x.plot(d[m,0]*1e3-6.5,d[m,c],color=B); x.set_ylabel(n)
        a[-1].plot(d[m,0]*1e3-6.5,d[m,1],color=D); a[-1].set_xlabel('ms    (bottom: blue ramp, red output voltage)'); fig.tight_layout(); fig.savefig(OUT+'/ramp.png',dpi=140)
res['V per octave']=[round(float(y-x),2) for x,y in zip(vs,vs[1:])]
fig,a=plt.subplots(figsize=(6,3.1)); a.semilogx(fs,vs,'o-',color=B); a.set(xlabel='Hz',ylabel='V'); a.set_title('Frequency voltage output',loc='left',fontweight='bold'); fig.tight_layout(); fig.savefig(OUT+'/voltage.png',dpi=150)
for a,R,d in fr: res['filter %d Hz, %g V'%a]=R
d=fr[0][2]; m=d[:,0]>d[-1,0]-.015; t=(d[m,0]-d[m,0][0])*1e3; fig,a=plt.subplots(4,1,figsize=(7,5),sharex=True)
for x,c,n in zip(a,(1,3,5,13),('input','IC2 out','IC4 out','IC8 out')): x.plot(t,d[m,c],color=B); x.set_ylabel(n)
a[-1].set_xlabel('ms'); fig.tight_layout(); fig.savefig(OUT+'/filter.png',dpi=140)
json.dump(res,open(OUT+'/results.json','w'),indent=1); [print(k,v) for k,v in res.items()]
