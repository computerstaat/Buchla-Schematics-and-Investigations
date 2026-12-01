"""Buchla 245/246 pulser analog core (drawing B2460-2A), netlisted from the redraw."""
from spice import Circuit

def pot(c, wiper, top, bot, R, frac):
    """frac = 0 at bottom, 1 at top."""
    frac = min(max(frac, 1e-3), 1 - 1e-3)
    c.R(top, wiper, R * (1 - frac)); c.R(wiper, bot, R * frac)

def build(v24=24.0, period=0.35, trim=0.5, plen=0.5, timemod=0.5, cv=0.0, pwcv=0.0,
          runstop=0.2, load=100e3, vp=-0.8, idss=0.5e-3):
    c = Circuit(); ramp = lambda V: (lambda t: V * min(t / 2e-4, 1.0))
    c.fix('0', 0); c.fix('V15', ramp(15)); c.fix('VN15', ramp(-15)); c.fix('V24', ramp(v24))
    c.fix('CVIN', cv); c.fix('PWCV', pwcv); c.fix('RUNSTOP', runstop)
    # --- period CV network + expo pair Q1 ---
    pot(c, 'W5', 'V15', '0', 100e3, trim); c.R('W5', 'A', 330e3)            # R5 trim, R7
    pot(c, 'W1', 'V15', '0', 10e3, period); c.R('W1', 'A', 68e3)           # R1 period, R2
    c.R('A', '0', 1.5e3); c.R('B', '0', 1.5e3)                             # R6, R10
    c.R('A', 'W4', 10e3 * (1 - timemod) + 1); c.R('W4', 'B', 10e3 * timemod + 1)  # R4
    c.R('CVIN', 'W4', 68e3)                                                # R3
    c.Q('V15', 'A', 'E1'); c.Q('T', 'B', 'E1'); c.R('E1', 'VN15', 6.8e3)   # Q1a, Q1b, R8
    # --- timing cap, reset path, JFET follower ---
    c.C('V15', 'T', 0.15e-6)                                               # C2
    c.D('RESET', 'D1K'); c.R('D1K', 'T', 220)                              # D1, R9
    c.J('V15', 'T', 'S2', vp=vp, idss=idss)                                # Q2
    c.R('S2', 'Q3B', 15e3); c.R('Q3B', 'VN15', 68e3)                       # R12, R11
    # --- x2 buffer Q3/Q4/Q5 ---
    c.Q('P', 'Q3B', 'E3'); c.Q('V24', 'Y', 'E3'); c.R('E3', 'VN15', 22e3)  # Q3, Q4, R13
    c.R('V24', 'P', 4.7e3)                                                 # R14
    c.Q('X', 'P', 'E5', pnp=True); c.R('V24', 'E5', 470)                   # Q5, R18
    c.R('X', 'Y', 15e3); c.C('X', 'Y', 100e-12)                            # R17, C3
    c.R('Y', '0', 15e3); c.R('Y', 'VN15', 1e6); c.R('Y', 'RUNSTOP', 68e3)  # R15, R16, R20
    c.R('X', 'D2A', 220); c.D('D2A', 'REF'); c.R('REF', 'VN15', 100e3)     # R19, D2, R45
    # --- reset one-shot Q6/Q7/Q8 ---
    c.Q('V15', 'Y', 'E6'); c.Q('W', 'Z', 'E6'); c.R('E6', 'VN15', 22e3)    # Q6, Q7, R21
    c.R('V15', 'W', 4.7e3)                                                 # R22
    c.Q('RESET', 'W', 'V15', pnp=True); c.C('W', 'RESET', 100e-12)         # Q8, C4
    c.R('RESET', 'Z', 15e3); c.R('Z', '0', 15e3)                           # R24, R23
    # --- pulse-length comparator IC1 ---
    c.R('REF', 'NINV', 180e3); c.R('PW', 'NINV', 150e3)                    # R25, R26
    pot(c, 'WPL', 'V15', '0', 10e3, plen); c.D('WPL', 'PW'); c.D('PWCV', 'PW')  # D5, D6
    c.R('PW', 'VN15', 100e3)                                               # R46
    c.R('V15', 'PLUS', 150e3); c.R('PLUS', '0', 150e3)                     # R28, R27
    c.OA('PLUS', 'NINV', 'OA')                                             # IC1
    # --- output ---
    c.R('OA', 'B9', 15e3); c.R('V15', 'B9', 1.5e3)                         # R29, R30
    c.Q('C9', 'B9', 'V15', pnp=True)                                       # Q9
    c.R('C9', 'G', 6.8e3); c.R('G', '0', 6.8e3); c.D('G', 'OUT')           # R33, R34, D4
    c.R('RESET', 'TRIG', 470); c.D('TRIG', 'OUT'); c.D('TRIG', 'NINV')     # R32, D3, D8
    c.R('OUT', 'VN15', 100e3)                                              # R31
    if load: c.R('OUT', '0', load)
    return c

NODES = ('T', 'S2', 'Q3B', 'Y', 'X', 'REF', 'Z', 'W', 'RESET', 'NINV', 'PLUS', 'OA', 'G', 'OUT', 'E1', 'A', 'B', 'PW', 'TRIG')
