import sys,os,json
H=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[os.environ.get("KISCH",""),os.path.join(H,"..","tools")]
from netlib import Net,ngspice
import numpy as np, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
plt.rcParams.update({"font.family":"DejaVu Sans","font.size":9,"axes.spines.top":False,"axes.spines.right":False,"axes.grid":True,"grid.alpha":.3}); B,D="#2f6db5","#c0392b"
N=Net(sys.argv[1]); OUT=sys.argv[2]; os.makedirs(OUT,exist_ok=True); P=lambda r,p=1:N.pin[r,str(p)]; res={}; SUP=[f'V{n} {N.rail[r]} 0 {v}' for n,r,v in(('PP','+15V',15),('NN','-15V',-15))]
full={**{f'R{i}':1 for i in range(27,33)},'R1':.5,'R10':1}; sw={**{f'S{i}':'1' for i in range(1,7)},**{f'S{i}':'3' for i in range(7,13)},'S13':'1','S14':'1','S15':'2'}
at=lambda F,y,x=1e3:round(float(np.interp(np.log(x),np.log(F),y)),2)
def ac(src,outs,pots={},switch={},cv=(0,0),tag='x',dc=None):
    L=N.spice(pots={**full,**pots},switch={**sw,**switch})+SUP+[f'VS {P(src)} 0 AC 1',f'VC1 {P("J13")} 0 {cv[0]}',f'VC6 {P("J14")} 0 {cv[1]}',f'RB {P("J2")} 0 0.01']+[f'RT{j} {P(f"J{j}")} 0 0.01' for j in(5,6,7,8,9,10,11,12) if f'J{j}'!=src]+[f'RL{j} {P(f"J{j}")} 0 1g' for j in(4,15,16,17,18)]
    if src!='J1': L.append(f'RA {P("J1")} 0 1k')
    f=f'{OUT}/{tag}'; r=ngspice(L,f+'.cir',['op',f'print v({P("IC1",7)})','ac dec 10 5 200k',f'wrdata {f}.txt '+' '.join(f'vdb({P(o)})' for o in outs)]); d=np.loadtxt(f+'.txt'); return d[:,0],[d[:,2*i+1] for i in range(len(outs))]
# preamplifier
fig,a=plt.subplots(figsize=(6,3.1))
for t,s in(('low gain','1'),('middle gain','2'),('high gain','4')):
    F,(y1,y)=ac('J1',['IC1','J4'],switch={'S15':s}); res['preamp '+t]=[at(F,y1),at(F,y)]; a.semilogx(F,y,label=t)
    m=F>1e3; res['preamp '+t].append(round(float(np.interp(3,at(F,y)-y[m],F[m]))) if (at(F,y)-y[m]).max()>3 else None)
    F,(y,)=ac('J1',['J4'],switch={'S15':s,'S13':'3','S14':'3'}); res['preamp '+t].append(at(F,y))
a.legend(frameon=False); a.set(xlabel='Hz',ylabel='dB'); a.set_title('Preamp, HI input, level full up',loc='left',fontweight='bold'); fig.tight_layout(); fig.savefig(OUT+'/preamp.png',dpi=150)
LR=['J15','J16','J17','J18']
for i in range(2,6):
    r=[]
    for p in(0,.5,1): F,y=ac(f'J{4+i}',LR,{f'R{41+i}':p},{f'S{6+i}':'1'}); r.append([at(F,v) for v in y])
    res[f'in{i}']=r
ps=np.linspace(0,1,21); g=np.array([[at(F,v) for v in y] for F,y in(ac('J6',LR[:2],{'R43':p}) for p in ps)])
fig,ax=plt.subplots(1,2,figsize=(8,3.1),sharey=True); ax[0].plot(ps*100,g[:,0],color=B,label='left out'); ax[0].plot(ps*100,g[:,1],color=D,label='right out'); ax[0].set(xlabel='Location pot R43, % of the track',ylabel='dB',ylim=(-50,5)); ax[0].set_title('Input 2, by hand',loc='left',fontweight='bold'); ax[0].legend(frameon=False)
cvs=np.linspace(0,15,31)
for n,j in((1,'J5'),(6,'J10')):
    h=np.array([[at(F,v) for v in y] for F,y in(ac(j,LR[:2],cv=(c,c)) for c in cvs)]); res[f'cv{n}']=dict(zip(['0','5','7.5','10','15'],[h[int(c*2)].tolist() for c in(0,5,7.5,10,15)])); k=np.argmin(abs(h[:,0]-h[:,1])); res[f'cv{n} centre']=[cvs[k],*h[k].tolist()]
    if n==1: ax[1].plot(cvs,h[:,0],color=B); ax[1].plot(cvs,h[:,1],color=D); ax[1].set(xlabel='Location control voltage, V'); ax[1].set_title('Input 1, by voltage',loc='left',fontweight='bold')
fig.tight_layout(); fig.savefig(OUT+'/location.png',dpi=150)
F,y=ac('J11',LR[:2]); res['cascade left']=[at(F,v) for v in y]; F,y=ac('J12',LR[:2]); res['cascade right']=[at(F,v) for v in y]
F,y=ac('J6',LR,switch={'S2':'3','S8':'1'}); res['prog off mon on']=[at(F,v) for v in y]
# LED currents against control voltage
L=N.spice(pots=full,switch=sw)+SUP+[f'VC1 {P("J13")} 0 0',f'VC6 {P("J14")} 0 0']+[f'RT{j} {P(f"J{j}")} 0 1' for j in(1,2,5,6,7,8,9,10,11,12)]
f=OUT+'/led'; ngspice(L,f+'.cir',['dc VC1 0 15 1',f'wrdata {f}.txt i(VLU101) i(VLU102)']); d=np.loadtxt(f+'.txt'); res['led mA']={int(v):[round(a*1e3,2),round(b*1e3,2)] for v,a,b in d[:,[0,1,3]]}
json.dump(res,open(OUT+'/results.json','w'),indent=1)
for k,v in res.items(): print(k,v)
