"""Buchla 296 (SAModular 296s) analysis from schematic-set sheet 2 values.
Each band = 3 cascaded multiple-feedback (MFB) bandpass stages: Rin, Rsh (+1k trim), Rfb, two equal C.
f0 = 1/(2*pi*C) * sqrt((Rin+Rsh)/(Rin*Rsh*Rfb)),  centre gain = -Rfb/(2*Rin),  Q = 0.5*sqrt(Rfb*(Rin+Rsh)/(Rin*Rsh)).
The trim is solved so each stage sits at its tuning-chart frequency, then the cascade response is plotted."""
import numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt, json
K=1e3;M=1e6;u=1e-6
def v(s):
    s=s.replace('µ','');mult={'K':K,'M':M,'R':1}
    for k,m in mult.items():
        if k in s: a,b=s.split(k); return float(a+'.'+b if b else a)*m
    return float(s)
# band: centre label, [ (Rin,Rsh,Rfb,C,trimHz) x3 ]
B=[('150 Hz',[('91K','680R','430K','.068',105),('15K','470R','390K','.047',185),('10K','220R','62K','.18',138)]),
('250 Hz',[('120K','470R','820K','.033',210),('39K','330R','680K','.022',285),('33K','150R','130K','.068',245)]),
('350 Hz',[('180K','680R','1M','.015',310),('75K','820R','1M2','.01',415),('39K','330R','200K','.033',355)]),
('500 Hz',[('220K','470R','1M2','.01',450),('100K','680R','1M5','.0068',545),('75K','470R','200K','.022',490)]),
('630 Hz',[('240K','680R','1M5','.0068',580),('120K','680R','1M5','.0056',690),('91K','470R','300K','.015',630)]),
('800 Hz',[('240K','470R','1M5','.0056',730),('100K','330R','1M2','.0056',870),('100K','680R','330K','.01',790)]),
('1 kHz',[('220K','330R','1M5','.0047',920),('100K','330R','1M2','.0047',1080),('82K','470R','240K','.01',1000)]),
('1.3 kHz',[('240K','330R','1M5','.0039',1160),('100K','330R','1M5','.0033',1360),('120K','820R','390K','.0056',1250)]),
('1.6 kHz',[('240K','470R','1M2','.0033',1460),('100K','680R','1M5','.0022',1730),('100K','1K','330K','.0047',1600)]),
('2 kHz',[('220K','680R','1M5','.0022',1850),('91K','470R','1M2','.0022',2200),('68K','820R','220K','.0047',2000)]),
('2.6 kHz',[('220K','680R','1M8','.0015',2360),('91K','330R','1M5','.0015',2880),('150K','1K','470K','.0022',2600)]),
('3.5 kHz',[('180K','680R','1M','.0015',3100),('36K','330R','820K','.0015',4100),('47K','680R','180K','.0033',3550)]),
('5 kHz',[('150K','680R','1M','.001',4500),('36K','220R','820K','.001',6100),('47K','680R','180K','.0022',5200)]),
('8 kHz',[('82K','470R','680K','.001',6700),('22K','100R','620K','.001',9700),('24K','330R','120K','.0022',8000)]),
('>10 kHz',[('56K','330R','330K','.001',10600),('8K2','100R','300K','.001',17000),('10K','100R','56K','.0022',13200)])]
f=np.logspace(np.log10(30),np.log10(30000),3000); w=2*np.pi*f
def stage(Rin,Rsh,Rfb,C,s):
    Y=1/Rin+1/Rsh
    return -(s*C/Rin)/(s*s*C*C+s*2*C/Rfb+Y/Rfb)   # MFB bandpass, equal caps
rows=[];H=[]
for name,st in B:
    h=np.ones_like(f,dtype=complex);info=[]
    for Rin,Rsh,Rfb,C,ft in st:
        Rin,Rsh,Rfb,C=v(Rin),v(Rsh),v(Rfb),v(C)*u
        # solve total shunt for the trim target: f0^2 = (1/Rin+1/Rsht)/(Rfb*C^2*(2pi)^2)
        Rpar=1/((2*np.pi*ft*C)**2*Rfb-1/Rin)
        trim=Rpar-Rsh; Rt=Rsh+min(max(trim,0),1000)
        f0=1/(2*np.pi*C)*np.sqrt((1/Rin+1/Rt)/Rfb); Q=0.5*np.sqrt(Rfb*(1/Rin+1/Rt)); G=Rfb/(2*Rin)
        info.append(dict(target=ft,trim_ohm=round(trim),reachable=0<=trim<=1000,f0=round(f0),Q=round(Q,1),gain=round(G,2)))
        h*=stage(Rin,Rt,Rfb,C,1j*w)
    H.append(np.abs(h));rows.append((name,info,float(np.max(np.abs(h)))))
json.dump([dict(band=n,stages=i,peak_gain=round(p,1)) for n,i,p in rows],open('band_table.json','w'),indent=1)
plt.rcParams.update({'font.size':11})
fig,ax=plt.subplots(figsize=(10,4.6))
cm=plt.get_cmap('viridis')
for i,(h,(n,_,p)) in enumerate(zip(H,rows)):
    ax.semilogx(f,20*np.log10(h/p),color=cm(i/15),lw=1.4); k=np.argmax(h); ax.text(f[k],1.2,n,rotation=90,ha='center',va='bottom',fontsize=8,color=cm(i/15))
ax.set_ylim(-40,10);ax.set_xlim(60,25000);ax.set_xlabel('Hz');ax.set_ylabel('dB (each band normalised)');ax.grid(alpha=.3,which='both')
ax.set_title('Bands 2–16: three stagger-tuned MFB stages each, trims at tuning-chart targets',loc='left',fontsize=12,fontweight='bold')
plt.tight_layout();plt.savefig('band_responses.png',dpi=150)
# one band detail
fig,ax=plt.subplots(figsize=(10,4))
n,st=B[6];hs=[];h=np.ones_like(f,dtype=complex)
for Rin,Rsh,Rfb,C,ft in st:
    Rin,Rsh,Rfb,C=v(Rin),v(Rsh),v(Rfb),v(C)*u;Rpar=1/((2*np.pi*ft*C)**2*Rfb-1/Rin);hh=stage(Rin,Rpar,Rfb,C,1j*w);hs.append((ft,hh));h*=hh
for (ft,hh),c in zip(hs,['#1f5fa8','#00865a','#c8321c']): ax.semilogx(f,20*np.log10(np.abs(hh)/np.abs(hh).max()),c,lw=1.2,ls='--',label=f'stage at {ft} Hz')
ax.semilogx(f,20*np.log10(np.abs(h)/np.abs(h).max()),'k',lw=2.2,label='band (product)')
ax.set_xlim(300,3000);ax.set_ylim(-40,3);ax.grid(alpha=.3,which='both');ax.legend(fontsize=9);ax.set_xlabel('Hz');ax.set_ylabel('dB')
ax.set_title('1 kHz band (card 5 F2): how the three stages add up',loc='left',fontsize=12,fontweight='bold')
plt.tight_layout();plt.savefig('one_band.png',dpi=150)
# program window map: band n open when CV1 < th1(n) and CV2 < th2(n); th1 = 8.5-0.5n, th2 = 0.5n
cv=np.linspace(-0.5,8.5,400);n=np.arange(1,17)
th1=8.5-0.5*n; th2=0.5*n
fig,axs=plt.subplots(1,2,figsize=(10,3.8))
for ax,cv2,title in ((axs[0],2.0,'CV2 = 2.0 V, sweep CV1'),(axs[1],None,'CV1 = CV2 sweep (both together)')):
    img=np.array([[1.0 if ((c<th1[k]) and ((cv2 if cv2 is not None else c)<th2[k])) else 0 for c in cv] for k in range(16)])
    ax.imshow(img,aspect='auto',origin='lower',extent=[cv[0],cv[-1],0.5,16.5],cmap='Greens',vmin=0,vmax=1.4)
    ax.set_xlabel('CV1 (V)' if cv2 is not None else 'CV1 = CV2 (V)');ax.set_ylabel('band');ax.set_title(title,loc='left',fontsize=11,fontweight='bold')
plt.tight_layout();plt.savefig('window_map.png',dpi=150)
print(json.dumps([(n,[ (s['target'],s['trim_ohm'],s['Q'],s['gain']) for s in i],p) for n,i,p in rows][:16]))
