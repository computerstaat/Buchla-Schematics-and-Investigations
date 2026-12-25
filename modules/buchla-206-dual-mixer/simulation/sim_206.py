import sys,os,json
H=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[os.environ.get("KISCH",""),os.path.join(H,"..","tools")]
from netlib import Net,ngspice
import numpy as np, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
plt.rcParams.update({"font.family":"DejaVu Sans","font.size":9,"axes.spines.top":False,"axes.spines.right":False,"axes.grid":True,"grid.alpha":.3}); B,D="#2f6db5","#c0392b"
N=Net(sys.argv[1]); OUT=sys.argv[2]; os.makedirs(OUT,exist_ok=True); P=lambda r,p=1:N.pin[r,str(p)]; res={}

def ac(src,outs,pots,switch,tag):
    L=N.spice(pots=pots,switch=switch)+[f'VS {P("J%d"%src)} 0 AC 1']+[f'RT{j} {P("J%d"%j)} 0 0.01' for j in range(1,7) if j!=src]+[f'RL{j} {P("J%d"%j)} 0 1g' for j in range(7,12)]
    f=f'{OUT}/{tag}'; r=ngspice(L,f+'.cir',['ac dec 20 5 200k',f'wrdata {f}.txt '+' '.join(f'vdb({P("J%d"%o)})' for o in outs)]); d=np.loadtxt(f+'.txt'); return d[:,0],{o:d[:,2*i+1] for i,o in enumerate(outs)}
full={f'R{i}':1 for i in range(21,27)}; on={f'S{i}':'1' for i in range(1,7)}; mon={f'S{i}':True for i in range(7,13)}
at=lambda F,y,x=1e3:round(float(np.interp(np.log(x),np.log(F),y)),2)
for i in range(1,7):
    F,y=ac(i,[7,8,9,10,11],full,{**on,f'S{i+6}':True},'in%d'%i); res[f'in{i}']={n:at(F,y[o]) for o,n in((7,'1-3'),(8,'4-6'),(9,'all'),(10,'L mon'),(11,'R mon'))}; print(i,res[f'in{i}'])
    if i==1:
        fig,a=plt.subplots(figsize=(6,3.1)); a.semilogx(F,y[7],color=B,label='1-3 out'); a.semilogx(F,y[9],'--',color=D,label='all out'); a.set_ylim(-15,3); a.legend(frameon=False); a.set_xlabel('Hz'); a.set_ylabel('dB'); a.set_title('Input 1, level full up',loc='left',fontweight='bold'); fig.tight_layout(); fig.savefig(OUT+'/response.png',dpi=150)
        v=y[7]-at(F,y[7]); m=F<1e3; res['-3dB Hz']=[round(float(np.interp(-3,v[m],F[m])),1),round(float(np.interp(3,-v[~m],F[~m])))]; print(res['-3dB Hz'])
F,y=ac(1,[7,9,10],full,{**on,'S1':'3'},'off'); res['program off']=[at(F,y[7]),at(F,y[9])]; print('off',res['program off'])
F,y=ac(1,[7],{**full,'R21':0},on,'min'); res['pot down']=at(F,y[7]); print('pot down',res['pot down'])
ps=np.linspace(0,1,51); g=[at(*(lambda q:(q[0],q[1][7]))(ac(1,[7],{**full,'R21':p},on,'p'))) for p in ps]
fig,a=plt.subplots(figsize=(6,3.1)); a.plot(ps*100,g,'o-',color=B,ms=4); a.set_ylim(-45,2); a.set_xlabel('Wiper position, % of the track'); a.set_ylabel('Gain, dB'); a.set_title('Level pot R21',loc='left',fontweight='bold'); fig.tight_layout(); fig.savefig(OUT+'/level.png',dpi=150); res['half track']=round(g[25],2); print('half',res['half track'])
json.dump(res,open(OUT+'/results.json','w'),indent=1)
