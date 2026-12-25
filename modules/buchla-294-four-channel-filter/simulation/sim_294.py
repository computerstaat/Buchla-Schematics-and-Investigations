import sys,os,json
H=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[os.environ.get("KISCH",""),os.path.join(H,"..","tools")]
from netlib import Net,ngspice
import numpy as np, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
plt.rcParams.update({"font.family":"DejaVu Sans","font.size":9,"axes.spines.top":False,"axes.spines.right":False,"axes.grid":True,"grid.alpha":.3})
N=Net(sys.argv[1]); OUT=sys.argv[2]; os.makedirs(OUT,exist_ok=True); P=lambda r,p=1:N.pin[r,str(p)]; res={}
K=(16,27,38,41); names=['above 4 kHz','1 to 4 kHz','250 Hz to 1 kHz','below 250 Hz']
def run(tag,lv):
    f=f'{OUT}/{tag}'; o=[P(f'J{i}') for i in(2,3,4,5,6)]+[P('IC1',13)]
    ngspice(N.spice(pots={f'R{k}':v for k,v in zip(K,lv)})+[f"VP {P('J51')} 0 15",f"VN {P('J53')} 0 -15",f"VI {P('J1')} 0 0 AC 1"],f+'.cir',['op','print '+' '.join(f'v({n})' for n in o),'ac dec 100 10 40k',f'wrdata {f}.txt '+' '.join(f'vdb({n})' for n in o)],60)
    d=np.loadtxt(f+'.txt'); return d[:,0],[d[:,1+2*i] for i in range(6)]
f,m=run('all',(1,)*4)
for n,y in zip(names,m): i=np.where(y>y.max()-3)[0]; res[n]=dict(max_dB=round(float(y.max()),1),low_corner_Hz=round(float(f[i[0]])),high_corner_Hz=round(float(f[i[-1]])))
b=(f>30)&(f<15000); res['ALL OUT, all up']=[round(float(g(m[4][b])),1) for g in(np.min,np.max)]; res['input stage']=round(float(m[5].max()),1)
fig,A=plt.subplots(2,1,figsize=(8,5.6),sharex=True)
for n,y,c in zip(names,m,('#8e44ad','#2f6db5','#27864a','#c0392b')): A[0].semilogx(f,y,color=c,label=n)
A[0].set_ylim(-40,8); A[0].legend(frameon=False,fontsize=8,loc='lower center'); A[0].set_title('The four band outputs',loc='left',fontweight='bold')
A[1].semilogx(f,m[4],color='#333',label='all knobs up')
for i,c in((1,'#2f6db5'),):
    _,k=run('one',[1 if j==i else 0 for j in range(4)]); A[1].semilogx(f,k[4],color=c,label='only 1 to 4 kHz up'); res['ALL OUT, one up']=round(float(k[4].max()),1)
A[1].set_ylim(-40,12); A[1].legend(frameon=False,fontsize=8); A[1].set_title('ALL OUT',loc='left',fontweight='bold'); A[1].set_xlabel('Hz'); [a.set_ylabel('dB') for a in A]; fig.tight_layout(); fig.savefig(OUT+'/response.png',dpi=150)
json.dump(res,open(OUT+'/results.json','w'),indent=1); [print(k,v) for k,v in res.items()]
