import sys,os,json
H=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[os.environ.get("KISCH",""),os.path.join(H,"..","tools")]
from netlib import Net,ngspice
import numpy as np, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
plt.rcParams.update({"font.family":"DejaVu Sans","font.size":9,"axes.spines.top":False,"axes.spines.right":False,"axes.grid":True,"grid.alpha":.3}); B,D="#2f6db5","#c0392b"
N=Net(sys.argv[1]); OUT=sys.argv[2]; os.makedirs(OUT,exist_ok=True); P=lambda r,p=1:N.pin[r,str(p)]; res={}

from concurrent.futures import ThreadPoolExecutor
E_=N.rail
def ac(src,pots,switch,tag,ctl='ac lin 1 1k 1k'):
    L=N.spice(pots={**{f'R{i}':0 for i in range(41,81)},**pots},switch=switch)+[f"VS {P('J%d'%src)} 0 AC 1",f"VP {E_['+15V']} 0 15",f"VN {E_['-15V']} 0 -15"]+[f'RT{j} {P("J%d"%j)} 0 0.01' for j in range(1,11) if j!=src]+[f'RL{j} {P("J%d"%j)} 0 1g' for j in range(11,25)]
    f=f'{OUT}/{tag}'; ngspice(L,f+'.cir',[ctl,f'wrdata {f}.txt '+' '.join(f'vdb({P("J%d"%o)})' for o in range(11,25))]); d=np.atleast_2d(np.loadtxt(f+'.txt')); return d[:,0],{o:d[:,2*i+1] for i,o in enumerate(range(11,25))}
# every one of the 40 crosspoints: its own row at 0 dB, all other rows quiet
def cross(q):
    m,k,r=q//20,(q%20)//4,q%4; i=5*m+k+1; F,y=ac(i,{f'R{41+q}':1},{f'S{i}':True},'x%d'%q); own=y[(15 if m else 11)+r][0]; com=y[19+r][0]
    rest=max(v[0] for o,v in y.items() if o not in((15 if m else 11)+r,19+r,23,24)); return own,com,rest,y[23][0]
with ThreadPoolExecutor(4) as e: X=np.array(list(e.map(cross,range(40))))
res['own output dB']=[round(X[:,0].min(),3),round(X[:,0].max(),3)]; res['common output dB']=[round(X[:,1].min(),3),round(X[:,1].max(),3)]; res['worst leak to other rows dB']=round(X[:,2].max(),1); res['monitor dB']=[round(X[:,3].min(),3),round(X[:,3].max(),3)]
F,y=ac(1,{'R41':1},{},'sweep','ac dec 20 5 200k'); res['upper -3 dB kHz']=round(float(np.interp(3,-y[11],F))/1e3,1); res['common upper -3 dB kHz']=round(float(np.interp(3,-y[19],F))/1e3,1)
fig,a=plt.subplots(figsize=(6,3.1)); a.semilogx(F,y[11],color=B,label='mixer A out 1'); a.semilogx(F,y[19],'--',color=D,label='A+B out 1'); a.set_ylim(-15,3); a.legend(frameon=False); a.set_xlabel('Hz'); a.set_ylabel('dB'); a.set_title('Input 1 to row 1, level full up',loc='left',fontweight='bold'); fig.tight_layout(); fig.savefig(OUT+'/response.png',dpi=150)
ps=np.linspace(0,1,51); g=[ac(1,{'R41':p},{},'p')[1][11][0] for p in ps]
rot=ps*100; aud=[float(np.interp(.15*x/.5 if x<.5 else .15+(x-.5)*1.7,ps,g)) for x in ps]
fig,a=plt.subplots(figsize=(6,3.1)); a.plot(rot,aud,'o-',color=B,ms=3,label='audio taper (as fitted, typical 15% at mid travel)'); a.plot(rot,g,'--',color='#888',label='if it were linear'); a.set_ylim(-45,2); a.legend(frameon=False); a.set_xlabel('Knob rotation, %'); a.set_ylabel('Gain, dB'); a.set_title('Crosspoint level against knob position',loc='left',fontweight='bold'); fig.tight_layout(); fig.savefig(OUT+'/level.png',dpi=150)
res['mid travel audio dB']=round(aud[25],1); print(json.dumps(res,indent=1)); json.dump(res,open(OUT+'/results.json','w'),indent=1)
