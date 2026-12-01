"""Scale factors of the 259 principal-oscillator expo converter, from the values as read."""
import json
VT=0.02585; ln2=0.6931
par=lambda *r:1/sum(1/x for x in r)
Rth=par(1e3,68e3,68e3,121e3)            # base node: R122 || R123 || R116 || R123A
k_ic18=Rth/68e3                           # V at Q5a base per V at IC18a out (via R123)
res={'R_base_thevenin_ohm':Rth,'mV_per_V_at_IC18_out':1e3*k_ic18,
 'octaves_per_V_at_IC18_out':k_ic18/(VT*ln2),
 'freq_cv_pin21_gain':100/150,'octave_pin17_gain':100/56,
 'V_per_oct_pin21':1/((100/150)*k_ic18/(VT*ln2)),'V_per_oct_pin17':1/((100/56)*k_ic18/(VT*ln2)),
 'Iref_uA':15/330e3*1e6,
 'offset_from_R116_R123A_mV':1e3*Rth*(15/121e3-15/68e3)}
json.dump(res,open('expo_results.json','w'),indent=1); print(json.dumps(res,indent=1))
