import sys,os,json,re
H=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[os.environ.get("KISCH",""),os.path.join(H,"..","tools")]
from netlib import Net,ngspice
from concurrent.futures import ThreadPoolExecutor
import numpy as np, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
plt.rcParams.update({"font.family":"DejaVu Sans","font.size":9,"axes.spines.top":False,"axes.spines.right":False,"axes.grid":True,"grid.alpha":.3})
N=Net(sys.argv[1]); OUT=sys.argv[2]; os.makedirs(OUT,exist_ok=True); P=lambda r,p=1:N.pin[r,str(p)]; res={}
def half(r):
    m=re.match(r'([A-Z]+)(\d+)',r); k,n=m[1],int(m[2])
    if k in 'JS': return 0 if n in(51,52,53,54) and k=='J' else (n-50 if n>50 else (n//10-1)//2+1)
    return 1 if n<200 else 2
def deck(h,knobs,modes,quad,pulse,cv=(0,0)):
    k=200*(h-1); a=2*h-1; b=a+1; skip=[r for r in N.lib if half(r) not in(0,h)]+[f'R{22+k}',f'R{55+k}']
    po=dict(zip((f'R{x+k}' for x in(106,110,114,118)),knobs)); po.update({f'R{14+k}':.5,f'R{47+k}':.5}); m={'cycle':'1','trans':'2','sust':'4'}
    return N.spice(pots=po,switch={f'S{a}1':m[modes[0]],f'S{b}1':m[modes[1]],f'S5{h}':'1' if quad else '3'},skip=skip)+[f"VP {P('J51')} 0 15",f"VN {P('J53')} 0 -15",f"VL {P('J54')} 0 12",f"VI {P(f'J{a}1')} 0 {pulse}",f"VJ {P(f'J{b}1')} 0 0",f"VA {P(f'J{a}2')} 0 {cv[0]}",f"VD {P(f'J{a}3')} 0 {cv[1]}",f"VE {P(f'J{b}2')} 0 0",f"VF {P(f'J{b}3')} 0 0"]+[f"RL{c}{j} {P(f'J{c}{j}')} 0 100k" for c in(a,b) for j in(4,5)]+[f".ic v({P(f'J{a}4')})=0 v({P(f'J{b}4')})=0 v({P(f'IC{4+k}',6)})=0 v({P(f'IC{8+k}',6)})=0"]
BUCHLA=lambda t,w:f'PWL(0 0 {t} 0 {t+.0001} 10 {t+.005} 10 {t+.0052} 5 {t+w} 5 {t+w+.0001} 0)' if w>.0052 else f'PWL(0 0 {t} 0 {t+.0001} 10 {t+w} 10 {t+w+.0001} 0)'
def run(tag,h,knobs,modes,quad,tstop,pulse,cv=(0,0)):
    k=200*(h-1); a=2*h-1; f=f'{OUT}/{tag}'; nodes=[P(f'J{a}4'),P(f'J{a+1}4'),P(f'J{a}5'),P(f'J{a}1'),P(f'IC{1+k}',1),P(f'IC{9+k}',6),P(f'IC{3+k}',4),P(f'J{a+1}5'),P(f'S5{h}',2)]
    ngspice(deck(h,knobs,modes,quad,pulse,cv)+['.option method=gear itl4=200'],f+'.cir',[f'tran {tstop/3000} {tstop} 0 {tstop/1500}',f"wrdata {f}.txt "+' '.join(f'v({n})' for n in nodes)],80); d=np.loadtxt(f+'.txt'); return d[:,0],[d[:,i] for i in range(1,16,2)]
def meas(t,v):
    e=v[0]; pk=e.max(); i=np.argmax(e>.1*pk); j=i+np.argmax(e[i:]>.9*pk); hi=j+np.argmax(e[j:]<.9*pk); lo=hi+np.argmax(e[hi:]<.1*pk); ms=lambda x:round(float(x)*1e3,2)
    pu=t[v[2]>3]; return dict(peak_V=round(float(pk),2),rest_V=round(float(e[-1]),2),attack_ms=ms(t[j]-t[i]),top_ms=ms(t[hi]-t[j]),decay_ms=ms(t[lo]-t[hi]),pulse_peak_V=round(float(v[2].max()),1),pulse_ms=ms((v[2]>3)[:-1]@np.diff(t)),logic_V=round(float(v[5].max()),2))
if __name__=='__main__':
    p=BUCHLA(.02,.005); g=BUCHLA(.02,.15); m=.5; t2=('trans','trans')
    jobs={'middle':(1,(m,)*4,t2,False,.6,p),'fast':(1,(0,0,m,m),t2,False,.04,p),'slow':(1,(1,1,m,m),t2,False,40,p),'knob 25':(1,(.25,.25,m,m),t2,False,.2,p),'knob 75':(1,(.75,.75,m,m),t2,False,6,p),
     'long pulse, trans':(1,(.2,.3,m,m),t2,False,.4,g),'long pulse, sust':(1,(.2,.3,m,m),('sust','sust'),False,.4,g),'cycle':(1,(.3,.3,m,m),('cycle','trans'),False,.6,p),'quadrature, one pulse':(1,(.3,)*4,t2,True,.6,p),'quadrature, cycle':(1,(.3,)*4,('cycle','trans'),True,.3,p),
     'second half':(2,(m,)*4,t2,False,.6,p),'CV 5 V on attack':(1,(m,)*4,t2,False,4,p,(5,0))}
    with ThreadPoolExecutor(4) as ex: R=dict(zip(jobs,ex.map(lambda t:run(re.sub(r'\W','_',t),*jobs[t]),jobs)))
    for k,(t,v) in R.items():
        try: res[k]=meas(t,v)
        except Exception as e: res[k]=repr(e)
    fig,A=plt.subplots(2,2,figsize=(9,5))
    for a,k in zip(A.flat,('long pulse, trans','long pulse, sust','quadrature, one pulse','quadrature, cycle')):
        t,v=R[k]; a.plot(t*1e3,v[3],color='#bbb',label='pulse in'); a.plot(t*1e3,v[0],color='#c0392b',label='function 1')
        if 'quad' in k: a.plot(t*1e3,v[1],color='#2f6db5',label='function 2')
        a.set_title(k,loc='left',fontweight='bold'); a.set_xlabel('ms'); a.set_ylabel('V'); a.legend(frameon=False,fontsize=7,loc='upper right')
    fig.tight_layout(); fig.savefig(OUT+'/modes.png',dpi=150); json.dump(res,open(OUT+'/results.json','w'),indent=1); [print(k,v) for k,v in res.items()]
