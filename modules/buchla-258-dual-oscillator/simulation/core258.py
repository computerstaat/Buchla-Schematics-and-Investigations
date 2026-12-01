"""Buchla 258 oscillator core (B2580C), from the redraw. Tail current from the expo
converter is modelled as a current sink I (a resistor to a far-negative node)."""
from spice import Circuit
def build(I=100e-6, vp=-1.2, idss=1.0e-3):
    c=Circuit(); r=lambda V:(lambda t:V*min(t/2e-5,1.0))
    c.fix('0',0); c.fix('V15',r(15)); c.fix('VN15',r(-15)); c.fix('VBIG',-1e4)
    c.R('V15','N',1e3); c.C('V15','N',0.05e-6)                    # R26, C2
    c.R('N','E4a',2.49e3); c.R('N','E4b',2.49e3)                  # R25, R28
    c.Q('A','B4','E4a',pnp=True); c.Q('B4','B4','E4b',pnp=True)   # Q4 mirror (b-side diode)
    c.R('V15','B2',33e3); c.R('B2','0',4.99e3)                    # R24, R23
    c.Q('A','B2','E23'); c.Q('B4','B3','E23')                     # Q2, Q3
    c.R('E23','VBIG',1e4/I)                                       # expo tail current I
    c.C('A','0',4.7e-9)                                           # C3 timing cap
    c.J('V15','A','S5',vp=vp,idss=idss)                           # Q5 follower
    c.R('S5','B6',10e3); c.R('B6','VN15',33e3)                    # R31, R32
    c.Q('V15','B6','T'); c.R('T','VN15',6.8e3)                    # Q6, R33
    c.Q('V15','T','E78'); c.Q('C8','B8','E78'); c.R('E78','VN15',15e3)  # Q7, Q8, R35
    c.R('V15','C8',3.3e3)                                         # R36
    c.Q('SQ','C8','V15',pnp=True)                                 # Q9
    c.R('SQ','B8',6.81e3); c.R('B8','0',2.49e3); c.R('B8','VN15',15e3)  # R27, R38, R39
    c.R('SQ','B3',68e3); c.R('B3','0',15e3)                       # R29, R30
    return c
