"""Behavioural model of the Buchla 259 timbre wavefolder (B2590-3A, IC36-IC40 + IC31).
Each CA3160 stage: node N fed from the fold bus via Rin, 100k feedback from output to N,
Ro from N to a virtual-ground summing node. While the op-amp is linear N=0 (no current
reaches the summer); once its output hits the rail (+-Vsat) N leaves 0 and current flows.
Group A (IC36-38) sums into IC31a; group B (IC39, IC40, plus R220 direct) is inverted by
IC31b (24.9k/24.9k) and enters IC31a with opposite sign. IC31a feedback = diode pairs
(+ R245 1.2M) -> logarithmic soft limit."""
import numpy as np, json
VSAT=5.8; RF=100e3
A=[('IC36',10e3,100e3),('IC37',49.9e3,43.2e3),('IC38',91e3,56e3)]
B=[('IC39',30e3,68e3),('IC40',68e3,33e3)]
def stage(v,rin,ro):
    vo=-RF*v/rin
    sat=np.abs(vo)>VSAT
    vs=-VSAT*np.sign(v)
    n=(v/rin+vs/RF)/(1/rin+1/RF+1/ro)
    return np.where(sat,n/ro,0.0)
def currents(v):
    ia=sum(stage(v,r1,r2) for _,r1,r2 in A)
    ib=sum(stage(v,r1,r2) for _,r1,r2 in B)+v/240e3
    return ia-ib
n=1.9; VT=0.02585; IS=4e-9
def out(i):   # two diodes in series each way, R245 in parallel (negligible)
    return -2*n*VT*np.arcsinh(i/(2*IS))
v=np.linspace(-6,6,2401); i=currents(v); y=out(i)
th={nm:VSAT*r1/RF for nm,r1,_ in A+B}
json.dump({'thresholds_V':th,'Vsat':VSAT},open('fold_results.json','w'),indent=1)
print(th)
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
fig,ax=plt.subplots(1,2,figsize=(11,3.8))
ax[0].plot(v,i*1e6,color='#1f5fa8'); ax[0].set_xlabel('fold-bus input (V)'); ax[0].set_ylabel('net current into IC31a (µA)'); ax[0].grid(alpha=.3)
for nm,tv in th.items():
    ax[0].axvline(tv,color='#c0392b',lw=.6,ls=':'); ax[0].text(tv,ax[0].get_ylim()[1]*0.9,nm,rotation=90,fontsize=7,color='#c0392b')
ax[0].set_title('Breakpoint current (before IC31a limiting)')
ax[1].plot(v,-1.2e6*i,color='#bbbbbb',label='R245 1.2M only'); ax[1].plot(v,y,color='#1a1a1a',label='with diode pairs'); ax[1].legend(fontsize=7); ax[1].set_xlabel('fold-bus input (V)'); ax[1].set_ylabel('IC31a out (V)'); ax[1].grid(alpha=.3); ax[1].set_title('Transfer curve after diode feedback')
plt.tight_layout(); plt.savefig('fold_transfer.png',dpi=140)
t=np.linspace(0,2,1000)
fig,ax=plt.subplots(1,3,figsize=(11,3.2),sharey=True)
for a,amp in zip(ax,(1.0,3.0,6.0)):
    s=amp*np.sin(2*np.pi*t); a.plot(t,s/amp*0.8,color='#bbbbbb',lw=1,label='input (scaled)'); a.plot(t,-1.2e6*currents(s)/4,color='#9bb7d9',lw=1,label='R245 only (÷4)'); a.plot(t,out(currents(s)),color='#1f5fa8',label='with diodes'); a.set_title('timbre bus %.0f V peak'%amp); a.set_xlabel('cycles'); a.grid(alpha=.3)
ax[0].set_ylabel('V'); ax[0].legend(fontsize=7)
plt.tight_layout(); plt.savefig('fold_waves.png',dpi=140)
