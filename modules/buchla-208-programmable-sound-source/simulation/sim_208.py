"""Simulates the 208 board by board from the netlist exported from KiCad."""
import sys,os,json,re
H=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[os.environ.get("KISCH",""),os.path.join(H,"..","tools")]
from netlib import Net,ngspice
from concurrent.futures import ThreadPoolExecutor
import numpy as np, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
plt.rcParams.update({"font.family":"DejaVu Sans","font.size":9,"axes.spines.top":False,"axes.spines.right":False,"axes.grid":True,"grid.alpha":.3})
N=Net(sys.argv[1]); N.zener=dict(N.zener,**{'1N5228B':(3.15,8.5),'1N5228':(3.15,8.5)}); # soft knee of this Zener diode fitted to the table on the pulser drawing
assert N; OUT=sys.argv[2]; os.makedirs(OUT,exist_ok=True); res={}
P=lambda r,p=1:N.pin[r,str(p)]; L=lambda n:N.rail[n]
SUP=[f"V1 {P('IC101',14)} 0 15",f"V2 {P('IC301',7)} 0 -15",f"V3 {P('IC109',1)} 0 5",f"V4 {P('C1281',2) if P('C1281',2) in(P('C1282',1),P('C1282',2)) else P('C1281',1)} 0 12"]
bd=lambda r:int(re.sub(r'\D','',r))//100 if r[0]!='J' else -1
c=lambda k:re.sub('[^A-Z0-9]','',k) # '~NAME' and '%NAME' = voltage behind the 120k or 390k resistor of the panel
def run(tag,boards,X,ctl,o,panel=(),pots={},sw={},skip=(),t=250):
    keep={r for r in N.lib if bd(r) in boards}|set(panel); f=f'{OUT}/{tag}'
    log=ngspice([l+' temp=115' if l[:5] in('Q641 ','Q642 ') else l for l in N.spice(pots=pots,switch=sw,skip=(set(N.lib)-keep)|set(skip))]+SUP+[f'V{c(k)}_ {L(k)} 0 {v}' for k,v in X.items() if k[0] not in'+~%']+[z for k,v in X.items() if k[0] in'~%' for z in(f'V{c(k)}_ cv{c(k)} 0 {v}',f'R{c(k)}_ cv{c(k)} {L(k[1:])} {"120k" if k[0]=="~" else "390k"}')]+list(X.get('+',())),f+'.cir',['set wr_singlescale','option method=gear',ctl,f'wrdata {f}.txt '+' '.join(f'v({L(n) if n in N.rail else n})' for n in o)],t)
    if not os.path.exists(f+'.txt'): raise SystemExit(tag+log[-1500:])
    d=np.loadtxt(f+'.txt',ndmin=2); return d[:,0],dict(zip(o,d[:,1:].T))
A=13.5
up=lambda t,y,l:t[1:][(y[:-1]<l)&(y[1:]>=l)]; dn=lambda t,y,l:t[1:][(y[:-1]>=l)&(y[1:]<l)]
def sequencer(pos): # switch: '1', '2' or '4'; a clock pulse every 2 ms
    ss=[f'SEQ {k}A' for k in range(1,6)]
    t,v=run('seq'+pos,(1,),{'NOT EN A':0,'NOT EN B':15,'EN A':A,'STEP PULSES':0,'SEQ PULSE IN':'PULSE(0 10 1m 1u 1u .2m 2m)','+':[f'RP{k} {L(f"SEQ LAMP {k}")} {P("IC109",1)} 1k' for k in range(1,6)]},'tran 2u 24m 0 5u uic',ss+['1.CLOCK','STEPS'],['R2301','R2302','SW2001'],sw={'SW2001':pos})
    return t*1e3,v,[[k+1 for k in range(5) if v[ss[k]][np.searchsorted(t,x*1e-3)]>7] for x in np.arange(2.8,24,2)]
def random_(): # 40 clock pulses
    ch=['2.RAN 1','2.RAN 2','2.RAN 3','2.RAN 4']; t,v=run('random',(2,),{'EN A':A,'EN B':0,'KEY PULSE IN':0,'PRESSURE IN':0,'KEY VOLTS':0,'RANDOM PULSE':'PULSE(0 10 5m 1u 1u .2m 2m)'},'tran 5u 88m 0 20u uic',ch+['RANDOM 1A','2.S1','2.S7','2.CLOCK'],skip={'R'+x for x in()}); return t*1e3,v
def envelope(cv,mode='trans'): # a pulse of 13.5 V through 390k (transient) or 120k (sustain), after the first cycle that starts by itself at power-up
    T={10:.06,8:.4,6:3,4:20,2:50,0:200}[cv]; q='~' if mode=='sustain' else '%'
    t,v=run(f'env{cv}{mode}',(3,),{'EN A':A,'EN B':0,'~ENV ATTACK':cv,'~ENV DURATION':cv,'~ENV DECAY':cv,'SEQ SUM':0,q+'ENV PULSE IN':f'PULSE(0 {A} {T/2} 1u 1u {T/4 if mode=="sustain" else min(T/40,.02)} 9999)'},f'tran {T/20000} {T} 0 {T/2000} uic',['3.ENVELOPE','3.RAMP','ENV PULSE OUT','3.RISING','3.FALLING','ENV CV A'])
    return t-T/2,v
def pulser(cv): # the pulser starts itself: source switch on "pulser", the other on "trig"
    T={10:.02,8:.12,6:1,4:8,2:20,0:50}[cv]
    t,v=run(f'pulser{cv}',(4,),{'EN A':A,'EN B':0,'~PULSER PERIOD':cv,'KEY PULSE':0,'SEQ PULSE':0,'BUFFER IN':0,'INVERTER IN':0,'DETECTOR IN':0,'INVERTER SWITCH IN':0},f'tran {T/20000} {T} 0 {T/2000} uic',['4.RAMP','4.PULSER CV','PULSER PULSE','4.AT END'],['D2001','C2001','R2307','SW2008','SW2009'],sw={'SW2008':'1','SW2009':'2'},skip=['Q401','R421','R422','R423']); return t,v
def modosc(cv,wave,T,pots={}): # wave switch: '1', '2' or '4'
    return run(f'mod{cv}_{wave}',(6,),{'EN A':A,'~MOD FREQ':cv,'MOD KEY SWITCH':-10,'KEY VOLTS':0},f'tran {T/10000} {T} 0 {T/4000} uic',['6.TRIANGLE','MOD OSC','MOD CV OUT','6.BASE','6.PITCH'],['R2333','R2334','SW2017'],pots=dict({'R687':.5},**pots),sw={'SW2017':wave})
def freq(t,y,l): m=t>t[-1]*.3; u=up(t[m],y[m],l); return round(float(1/np.mean(np.diff(u))),3) if len(u)>2 else 0
def steps(): # slow sweep of the number-of-steps input, up and down, behind 120k
    t,v=run('steps',(1,),{'NOT EN A':0,'NOT EN B':15,'EN A':A,'~STEPS':'PWL(0 0 .1 12 .2 0)','STEP PULSES':0,'SEQ PULSE IN':0},'tran 20u .2 0 50u uic',['1.N3','1.N LOW']); V=np.interp(t,[0,.1,.2],[0,12,0]); a,b=v['1.N3']>5,v['1.N LOW']>5
    n=np.where(b,np.where(a,5,4),np.where(a,3,2)); k=np.flatnonzero(np.diff(n)); k=[j for j in k if t[j]>1e-3]; return [(round(float(V[j]),1),int(n[j]),int(n[j+1])) for j in k]
def cosc(cv,T,pots={}): return run(f'osc{cv}_{pots}'.replace(' ','').replace("'",'').replace('{','').replace('}','').replace(':','_'),(7,9),{'EN A':A,'~PITCH':cv,'~KEY CONTROL':0,'KEY VOLTS':0,'TIMBRE':0,'OSC SINE':0,'+':[f'RFM {L("FM")} 0 22k']},f'tran {T/10000} {T} 0 {T/5000} uic',['OSC TRIANGLE','7.BASE'],pots=pots)
def waves(sel): return run('waves'+sel,(7,8,9),{'EN A':A,'~PITCH':9,'~KEY CONTROL':0,'KEY VOLTS':0,'~TIMBRE':0,'~WAVESHAPE':10,'+':[f'RFM {L("FM")} 0 22k']},'tran 2u 30m 20m 4u uic',['OSC TRIANGLE','OSC SINE','OSC SQUARE','8.SPIKES','8.WAVE','8.SHAPED','COMPLEX OSC'],['R2335','R2336','SW2018'],pots={'R842':.2},sw={'SW2018':sel})
def harm(t,y,f,n=7): T=1/f; k=int((t[-1]-t[0])/T+1e-6); u=np.linspace(t[-1]-k*T,t[-1],4096,endpoint=False); F=np.abs(np.fft.rfft(np.interp(u,t,y)))/2048; return [round(float(F[k*i]),3) for i in range(1,n+1)]
def fold(tm,r21):
    M=Net(sys.argv[1]); keep={r for r in M.lib if bd(r)==9}-{'Q901','Q902','Q931','Q932','IC902'}; M.val['R921']=r21; f=f'{OUT}/fold{tm}_{r21}'; o=['FOLDER OUT','9.FOLD BUS']
    ngspice(M.spice(pots={'R981':0},skip=set(M.lib)-keep)+SUP+[f'VT tt 0 {tm}',f'RT tt {L("TIMBRE")} 120k',f'VS {L("OSC SINE")} 0 SIN(0 2 440)',f'VR {L("OSC RATE")} 0 3'],f+'.cir',['set wr_singlescale','tran 2u 420m 400m 2u',f'wrdata {f}.txt '+' '.join(f'v({L(n)})' for n in o)],100); d=np.loadtxt(f+'.txt'); return d[:,0],dict(zip(o,d[:,1:].T))
def transfer(): # slow triangle straight into the folder
    M=Net(sys.argv[1]); b=M.rail['9.FOLD BUS']; keep={r for r in M.lib if bd(r)==9 and r[0]!='Q'}-{'IC902','IC901','C902','R920','R991','R918','R919'}; f=f'{OUT}/transfer'; ls=M.spice(skip=set(M.lib)-keep); ls=[l for l in ls if not re.match(r'RZ\d+ y\d+ '+b+' ',l)]
    ngspice(ls+SUP+[f'VB {b} 0 PULSE(-12 12 0 50m 50m 1n 100m)',f'VF {M.rail["9.FOLD IN"]} 0 0'],f+'.cir',['set wr_singlescale','tran 20u 50m 0 20u',f'wrdata {f}.txt v({b}) v({M.rail["FOLDER OUT"]})'],100); d=np.loadtxt(f+'.txt'); return d[:,1],d[:,2]
N2=Net(sys.argv[1]); N2.zener=N.zener; N2.opto_k=3e3; N2.opto_tau=.003
def modulator(mode,idx,null=.5): # '1' preamp times oscillator, '2' complex oscillator times oscillator, '4' frequency modulation; vactrols 3k at 1 mA, 3 ms (assumed)
    f=f'{OUT}/modul{mode}_{idx}_{null}'; keep={r for r in N.lib if bd(r)==5}|{'R2331','R2332','SW2016'}; o=['GATE 1 IN','GATE 2 IN','FM','5.PRODUCT']
    ngspice(N2.spice(pots={'R518':null},switch={'SW2016':mode},skip=set(N.lib)-keep)+SUP+[f'VA {L("EN A")} 0 {A}',f'VI ii 0 {idx}',f'RI ii {L("MOD INDEX")} 120k',f'VM {L("MOD OSC")} 0 SIN(0 3.75 40)',f'VC {L("COMPLEX OSC")} 0 SIN(0 2 440)',f'VP {L("PREAMP")} 0 SIN(0 2 600)',f'RF {L("FM")} 0 1meg',f'R1G {L("GATE 1 IN")} 0 33k',f'R2G {L("GATE 2 IN")} 0 33k'],f+'.cir',['set wr_singlescale','tran 5u 150m 100m 10u',f'wrdata {f}.txt '+' '.join(f'v({L(n)})' for n in o)],100)
    d=np.loadtxt(f+'.txt'); t=d[:,0]; v=dict(zip(o,d[:,1:].T)); y=v['GATE 2 IN' if mode=='1' else 'GATE 1 IN']; c=600 if mode=='1' else 440; F=np.abs(np.fft.rfft(np.interp(np.linspace(.1,.15,4000,endpoint=False),t,y)))/2000; g=lambda q:round(float(F[int(round(q*.05))]),3)
    return t,v,dict(carrier=g(c),sidebands=[g(c-40),g(c+40)],fm=round(float(np.ptp(v['FM'])),2))
def gate(g,level,mode,f=440): # mode switch '1','2','4'
    b=9+g; a=['R2337','R2338','SW2019'] if g==1 else ['R2339','R2340','SW2020']; X={'EN A':A,f'~GATE {g} LEVEL':level}
    if g==1: X.update({'GATE 1 IN':f'SIN(0 .65 {f})','PREAMP IN':0,'PREAMP GAIN':0})
    else: X.update({'GATE 2 IN':f'SIN(0 .65 {f})','GATE 1 OUT':0,'MOD OSC 120K':0,'ROUTE':10})
    t,v=run(f'gate{g}_{level}_{mode}_{f}',(b,),dict(X,**{'+':[f'RL {L(f"GATE {g} OUT")} 0 10k',f'RLED {L(f"GATE {g} LED")} {P("IC109",1)} 1k']}),f'tran 5u 300m {.3-10/f} {min(1e-5,.02/f)}',[f'GATE {g} OUT'],a,sw={a[2]:mode}); return round(float(np.ptp(v[f'GATE {g} OUT'])),3)
def preamp(pos): # gain switch '1','2','4'
    t,v=run('preamp'+pos,(10,),{'PREAMP IN':'SIN(0 20m 440)','GATE 1 LEVEL':0,'GATE 1 MODE':0,'GATE 1 IN':0,'+':[f'RLED {L("GATE 1 LED")} {P("IC109",1)} 1k']},'tran 5u 600m 580m 10u',['PREAMP','DETECTOR OUT'],['SW2025','R2346'],sw={'SW2025':pos}); return round(float(np.ptp(v['PREAMP']))/.04,1),round(float(v['DETECTOR OUT'].mean()),2)
def outputs():
    t,v=run('outputs',(12,),{'REVERB RETURN':'SIN(0 20m 440)','HEADSET IN':'SIN(0 .3 440)','AUDIO IN':'SIN(0 1 440)','+':[f'VX si 0 SIN(0 1 440)',f'RX si {L("SUM IN")} 33k',f'RR {L("REVERB DRIVE")} 0 8']},'tran 5u 400m 390m 5u',['SUM OUT','REVERB DRIVE','12.HS A','12.HS B','AUDIO OUT A','AUDIO OUT B','REVERB OUT']); g={'SUM OUT':1,'REVERB DRIVE':1,'12.HS A':.3,'12.HS B':.3,'AUDIO OUT A':1,'AUDIO OUT B':1,'REVERB OUT':.02}
    return {k:round(float(np.ptp(x))/2/g[k],2) for k,x in v.items()}
if __name__=='__main__':
    ex=ThreadPoolExecutor(4); S=ex.submit; CV=(0,2,4,6,8,10)
    jr=S(random_); js={p:S(sequencer,p) for p in '124'}; jt=S(steps); je={k:S(envelope,k) for k in CV}; jS=S(envelope,8,'sustain'); jp={k:S(pulser,k) for k in CV}
    jm={c:S(modosc,c,'2',T,{'R687':0}) for c,T in((0,60),(5,4),(10,.6),(13.5,.21))}; jw={w:S(modosc,13.5,w,.2,{'R687':0,'R685':.51}) for w in '124'}
    jo={c:S(cosc,c,T) for c,T in((0,.3),(3,.1),(6,.04),(9,.02),(12,.01))}; jx={p:[S(cosc,c,T,{'R785':p}) for c,T in((3,.1),(9,.02))] for p in(0,1)}; jW={s:S(waves,s) for s in '124'}
    jf={(r,x):S(fold,x,r) for r in('6.8k','68k') for x in(0,3,6,9)}; jT=S(transfer); jM={(m,i):S(modulator,m,i) for m in '124' for i in(0,5,12)}; jN={n:S(modulator,'2',12,n) for n in(0,.25,.75,1)}
    jg={(g,m,l,f):S(gate,g,l,m,f) for g in(1,2) for m in '124' for l,f in((0,440),(2,440),(4,440),(8,440),(8,4000),(2,4000))}; jP={p:S(preamp,p) for p in '124'}; jO=S(outputs)
    res['sequencer, active step at each clock pulse, by switch position']={p:j.result()[2] for p,j in js.items()}; res['steps input: volts behind 120k, steps before, steps after (sweep up, then down)']=jt.result()
    t,v=jr.result(); q=np.arange(6.5,86,2); smp={k:[round(float(x[np.searchsorted(t,z)]),1) for z in q] for k,x in v.items() if 'RAN ' in k}; res['random outputs, 40 clock pulses']=smp; s1=[int(v['2.S1'][np.searchsorted(t,z)]>7) for z in q]; s7=[int(v['2.S7'][np.searchsorted(t,z)]>7) for z in q]; res['register: next bit = NOT(S1 = S7) or inverse, checked over 39 steps']=dict(same=sum(s1[i+1]==(s1[i]^s7[i]) for i in range(39)),inverse=sum(s1[i+1]!=(s1[i]^s7[i]) for i in range(39)))
    E={}
    for k,j in je.items(): t,v=j.result(); y=v['3.ENVELOPE']; m=t>0; a=up(t[m],y[m],1); e=dn(t[m],y[m],.5); E[k]=round(float(e[0]-a[0]),4) if len(a) and len(e) else None
    res['envelope: one cycle in s, by control voltage']=E; t,v=je[8].result(); res['envelope peak']=round(float(v['3.ENVELOPE'].max()),1)
    t,v=jS.result(); y=v['3.ENVELOPE']; m=t>0; res['envelope, sustain at CV 8, pulse of 100 ms: start and end']=[round(float(up(t[m],y[m],1)[0]),3),round(float(dn(t[m],y[m],.5)[0]),3)]
    res['pulser: period in s, by control voltage']={k:(lambda u:round(float(np.mean(np.diff(u[1:]))),4) if len(u)>2 else None)(up(j.result()[0],j.result()[1]['PULSER PULSE'],5)) for k,j in jp.items()}
    res['modulation oscillator: Hz by control voltage']={c:freq(j.result()[0],j.result()[1]['6.TRIANGLE'],3) for c,j in jm.items()}; t,v=jw['2'].result(); m=t>.1; res['modulation oscillator: triangle, output, voltage output, min and max']={k:[round(float(np.percentile(v[k][m],p)),2) for p in(1,99)] for k in('6.TRIANGLE','MOD OSC','MOD CV OUT')}
    fr={c:freq(j.result()[0],j.result()[1]['OSC TRIANGLE'],0) for c,j in jo.items()}; res['complex oscillator: Hz by control voltage']=fr; ov=lambda a,b,d:round(d/float(np.log2(b/a)),2); res['volts per octave, trimmer R785 at 0, middle, 1']=[ov(freq(jx[0][0].result()[0],jx[0][0].result()[1]['OSC TRIANGLE'],0),freq(jx[0][1].result()[0],jx[0][1].result()[1]['OSC TRIANGLE'],0),6),ov(fr[3],fr[9],6),ov(freq(jx[1][0].result()[0],jx[1][0].result()[1]['OSC TRIANGLE'],0),freq(jx[1][1].result()[0],jx[1][1].result()[1]['OSC TRIANGLE'],0),6)]
    t,v=jW['1'].result(); f0=freq(t,v['OSC TRIANGLE'],0); res['sine: harmonics 1 to 7 in V']=harm(t,v['OSC SINE'],f0)
    res['folder output: harmonics 1 to 7 in V, by R21 and timbre voltage']={f'{r}, {x} V':harm(j.result()[0],j.result()[1]['FOLDER OUT'],440) for (r,x),j in jf.items()}; res['folder: peak level before the folders']={f'{r}, {x} V':round(float(j.result()[1]['9.FOLD BUS'].max()),2) for (r,x),j in jf.items()}
    res['modulator: carrier, sidebands, FM output, by switch position and index voltage']={f'{m}, {i} V':j.result()[2] for (m,i),j in jM.items()}; res['carrier null trimmer 0, .25, .5, .75, 1: carrier and sideband']=[[x['carrier'],x['sidebands'][0]] for x in(jN[0].result()[2],jN[.25].result()[2],jM['2',12].result()[2],jN[.75].result()[2],jN[1].result()[2])]
    res['gates: output in V pp, by gate, mode switch, level voltage, frequency']={', '.join(map(str,k)):j.result() for k,j in jg.items()}; res['preamp: gain and detector voltage at 40 mV pp, by switch position']={p:j.result() for p,j in jP.items()}; res['output amplifiers: gain']=jO.result()
    json.dump(res,open(OUT+'/results.json','w'),indent=1); [print(a,b) for a,b in res.items()]
    c=('#1f5fa8','#c0392b','#3a8a5a','#e0a030','#7a5aa8')
    fig,ax=plt.subplots(2,1,figsize=(8.6,3.4)); t,v,_=js['4'].result()
    for k in range(1,6): ax[0].plot(t,v[f'SEQ {k}A']/16+5-k,lw=1,color=c[k-1])
    ax[0].set_yticks([.4,1.4,2.4,3.4,4.4],['5','4','3','2','1']); ax[0].set_ylabel('step on'); ax[0].set_xlabel('ms, a clock pulse every 2 ms'); t,v=jr.result()
    for k in range(1,5): ax[1].plot(t,v[f'2.RAN {k}'],lw=1,color=c[k-1],label=f'output {k}')
    ax[1].set_ylabel('random, V'); ax[1].legend(fontsize=6.5,ncol=4,loc='upper right'); ax[1].set_xlabel('ms'); ax[1].set_ylim(-.5,18); fig.tight_layout(); fig.savefig(OUT+'/clocked.png',dpi=150); plt.close()
    fig,ax=plt.subplots(1,3,figsize=(8.6,2.9)); t,v=je[8].result(); m=t>-.01; ax[0].plot(t[m]*1e3,v['3.ENVELOPE'][m],lw=1.2,color=c[0],label='transient'); t,v=jS.result(); m=t>-.01; ax[0].plot(t[m]*1e3,v['3.ENVELOPE'][m],lw=1.2,color=c[1],label='sustain, 100 ms'); ax[0].set_xlabel('ms, all three knobs at 8 V'); ax[0].set_ylabel('envelope, V'); ax[0].legend(fontsize=6.5)
    ax[1].semilogy(list(E),list(E.values()),'o-',ms=3,color=c[0],label='simulation'); ax[1].semilogy([10,8,6,4,2,0],[.005,.06,.6,4,8,30],'x',color=c[1],label='on the drawing'); ax[1].set_title('envelope, one cycle',fontsize=8); ax[1].set_ylabel('s'); ax[1].set_xlabel('control voltage'); ax[1].legend(fontsize=6.5)
    z=res['pulser: period in s, by control voltage']; ax[2].semilogy(list(z),list(z.values()),'o-',ms=3,color=c[0]); ax[2].semilogy([10,8,6,4,2,0],[.0022,.015,.15,1.3,3,10],'x',color=c[1]); ax[2].set_title('pulser, period',fontsize=8); ax[2].set_xlabel('control voltage'); fig.tight_layout(); fig.savefig(OUT+'/times.png',dpi=150); plt.close()
    fig,ax=plt.subplots(1,3,figsize=(8.6,2.6),sharey=True)
    for a,(w,n) in zip(ax,(('1','saw'),('2','square'),('4','triangle'))): t,v=jw[w].result(); a.plot(t*1e3,v['MOD OSC'],lw=1,color=c[0]); a.set_xlim(100,170); a.set_title(n,fontsize=8); a.set_xlabel('ms')
    ax[0].set_ylabel('modulation oscillator, V'); fig.tight_layout(); fig.savefig(OUT+'/mod.png',dpi=150); plt.close()
    fig,ax=plt.subplots(2,3,figsize=(8.6,3.8)); t,v=jW['1'].result(); m=t>.024; ax[0,0].plot(t[m]*1e3,v['OSC TRIANGLE'][m],lw=1,label='triangle'); ax[0,0].plot(t[m]*1e3,v['OSC SINE'][m],lw=1,label='sine'); ax[0,0].set_title('triangle and sine',fontsize=8); ax[0,0].legend(fontsize=6)
    for a,(w,n) in zip((ax[0,1],ax[0,2],ax[1,0]),(('1','spikes'),('2','square'),('4','triangle'))): t,v=jW[w].result(); m=t>.024; a.plot(t[m]*1e3,v['COMPLEX OSC'][m],lw=1,color=c[1]); a.set_title('waveshape full: '+n,fontsize=8)
    ax[1,1].plot(*jT.result(),lw=1.2,color=c[0]); ax[1,1].set_title('folder: output over input, V',fontsize=8)
    for x,k in((0,0),(3,1),(6,2)): t,v=jf['68k',x].result(); ax[1,2].plot((t-.4)*1e3,v['FOLDER OUT'],lw=1,color=c[k],label=f'timbre {x} V')
    ax[1,2].set_xlim(0,2.5); ax[1,2].legend(fontsize=6); ax[1,2].set_title('folder output with R921 = 68k',fontsize=8); fig.tight_layout(); fig.savefig(OUT+'/complex.png',dpi=150)
