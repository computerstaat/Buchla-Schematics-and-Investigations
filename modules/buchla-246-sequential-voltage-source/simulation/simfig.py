import numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from pulser import build,NODES
c=build(period=0.3);T,W=c.tran(0.12,dtmax=50e-6,record=NODES)
t=T*1e3;t0=44.0;tt=t-t0
plt.rcParams.update({'font.size':12})
fig,ax=plt.subplots(5,1,figsize=(8,11),sharex=True,gridspec_kw={'hspace':0.4})
P=[('T','Timing cap C2 (node T)'),('Y','Ramp buffer feedback Y (reset at 0 V, release at ≈7.5 V)'),('REF','REF OUT (falling saw)'),('NINV','IC1 − input vs +7.5 V threshold (gate on while above)'),('OUT','PULSE OUT (100k load): trigger, then gate')]
for a,(k,ti) in zip(ax,P):
    a.plot(tt,W[k],color='#1f6fb2',lw=1.5);a.set_title(ti,loc='left',fontweight='bold',fontsize=11);a.grid(alpha=.3);a.set_ylabel('V')
ax[3].axhline(7.5,color='#d4321c',ls='--',lw=1.2);ax[1].axhline(7.5,color='#d4321c',ls=':',lw=1);ax[1].axhline(0,color='#d4321c',ls=':',lw=1)
ax[-1].set_xlim(-2,42);ax[-1].set_xlabel('ms  (PERIOD knob 0.3 → 19.4 ms period, PULSE LENGTH 0.5)')
m=(tt>0)&(tt<40);r=W['RESET'][m];tm=tt[m]
plt.savefig('pulser_sim.png',dpi=150,bbox_inches='tight')
ed=T[1:][(W['RESET'][1:]>7)&(W['RESET'][:-1]<=7)];print('period ms',np.diff(ed).mean()*1e3)
