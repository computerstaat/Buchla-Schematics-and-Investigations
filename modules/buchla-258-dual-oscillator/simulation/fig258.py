import numpy as np, json, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
plt.rcParams.update({'font.size':11})
d=np.load('w_100.npz'); t=d['time']*1e3; t0=t[np.argmax(t>0.9)]
fig,ax=plt.subplots(3,1,figsize=(9,7.5),sharex=True,gridspec_kw={'hspace':.4})
for a,(k,ti,c) in zip(ax,[('A','Timing cap C3 (node A)','#1f5fa8'),('T','Buffered triangle T (Q6 emitter) with switching thresholds at Q8 base (B8)','#1f5fa8'),('SQ','Square SQ (Q9 collector)','#c8321c')]):
    a.plot(t-t0,d[k],c,lw=1.5); a.set_title(ti,loc='left',fontweight='bold',fontsize=11); a.grid(alpha=.3); a.set_ylabel('V')
ax[1].plot(t-t0,d['B8'],'#888',lw=1,ls='--',label='B8 (threshold)'); ax[1].legend(fontsize=9,loc='lower right')
ax[-1].set_xlim(0,1.05); ax[-1].set_xlabel('ms  (expo current 100 µA → 1.87 kHz)')
plt.savefig('core_waveforms.png',dpi=150,bbox_inches='tight')
r=json.load(open('core_results.json')); I=np.array([float(k) for k in r]); f=np.array([r[k]['f'] for k in r])
k=np.polyfit(I,f,1)[0]
fig,ax=plt.subplots(figsize=(8,3.6)); ax.loglog(I*1e6,f,'o',color='#c8321c',ms=8,label='simulated')
ii=np.logspace(-1.5,3.3,50); ax.loglog(ii,k*ii*1e-6,'#1f5fa8',lw=1.4,label=f'f = {k*1e-6:.1f} Hz per µA')
for fx,l in ((5,'5 Hz'),(20000,'20 kHz')): ax.axhline(fx,color='#888',ls=':',lw=1); ax.text(0.04,fx*1.15,l,fontsize=9,color='#555')
ax.set_xlabel('expo tail current (µA)'); ax.set_ylabel('Hz'); ax.grid(alpha=.3,which='both'); ax.legend(fontsize=9)
ax.set_title('Core is linear in current: the expo converter supplies the exponential law',loc='left',fontweight='bold',fontsize=11)
plt.savefig('f_vs_I.png',dpi=150,bbox_inches='tight'); print(k*1e-6)
