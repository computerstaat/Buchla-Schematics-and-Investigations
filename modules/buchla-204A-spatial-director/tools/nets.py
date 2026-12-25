# photoresistor ends (VT pins 3 and 5, VR pins 1 and 2) are interchangeable; pin numbers follow the KiCad symbols
# read from the scan for stage 1; {r}, {i}, {v}... add the stage offsets given on the drawing
T='''j1 R3 D1.1 R4
j2 R7 D2.1 R8
R3 I1.2 L1.2 L2.1
I1.3 R1 R2
I1.6 D1.2
R7 I2.2 L3.2 L4.1
I2.3 R5 R6
I2.6 D2.2
j3 R9
R9 R10 R12 I3.2
R10 R11.2
R12 R13 D3.2 T1.1
I3.6 R15
R15 T1.2
I3.3 R14
j4 C1.1 S1.1
S1.2 R16
C1.2 T1.5 CA
T1.3 R17
R17 I6.2 C2 R19
CA I6.3 R18
I6.6 C2 R19 T2.3 T3.3
j5 R20
R20 j6 R21
R21 R23 I4.2
I4.3 R22
R23 R24 R25 T2.1
I4.6 R24 T3.1
T2.2 T3.2 R26
T2.5 R27
R27 R28 I7.2
I7.3 R29
I7.6 R28 T4.3 T5.3
T3.5 R30
R30 R31 I8.2
I8.3 R32
I8.6 R31 T6.5 T7.5
j7 R33
R33 j8 R34
R34 R36 I5.2
I5.3 R35
R36 R37 R38 T4.1
I5.6 R37 T5.1
T4.2 T6.1
T5.2 T7.1
T6.2 T7.2 R43
T4.5 R39
T5.5 R40
T6.3 R41
T7.3 R42'''
import re
def conv(t,k):
    p,_,n=t.partition('.'); a,b=re.match(r'([A-Za-z]+?)(\d*)$',p).groups(); b=int(b or 0)
    x={'R':('R',43),'I':('IC',8),'T':('VT',7),'L':('VR',4),'D':('D',3),'C':('C',2),'S':('S',1),'B':('B',1)}
    o=f'J{10*(k+1)+b}' if a=='j' else f'C{1+2*k}A' if a=='CA' else f'{x[a][0]}{b+x[a][1]*k}'
    return o+('.'+n if n else '')
st=lambda s:[' '.join(conv(t,k) for t in s.split()) for k in range(4)]
L=[l for x in T.split('\n') for l in st(x)]; al=lambda s:' '.join(st(s))
L+=[al('R39')+' IC34.2 C10 R176 R194',al('R40')+' IC35.2 C11 R179 R193',al('R41')+' IC36.2 C12 R182 R192',al('R42')+' IC37.2 C13 R185 R191']
for i,(rf,ro,rp,c,j) in enumerate(((176,177,178,10,1),(179,180,181,11,2),(182,183,184,12,3),(185,186,187,13,4))): L+=[f'IC{34+i}.6 R{rf} C{c} R{ro}',f'R{ro} J{j}',f'IC{34+i}.3 R{rp}']
L+=[al('R16')+' R173 C9 IC33.2','IC33.6 R173 C9 R175','R175 J6','IC33.3 R174','J5 C14.1','C14.2 R188','R188 R189 IC38.2','IC38.3 R190','IC38.6 R189 R191 R192 R193 R194']
q=[f'IC{n+8*k}' for k in range(4) for n in(6,7,8)]+[f'IC{n}' for n in range(33,39)]; m=[f'IC{n+8*k}' for k in range(4) for n in(3,4,5)]; lo=[f'IC{n+8*k}' for k in range(4) for n in(1,2)]
L+=[' '.join(x+'.7' for x in lo),' '.join(x+'.4' for x in lo)+' D13.1',' '.join(x+'.7' for x in m)]
L+=[al('L1.1 R1 L3.1 R5 R11.1')+' '+' '.join(x+'.7' for x in q), al('R4 R8 B1.2 R26 R43')+' D13.2 '+' '.join(x+'.4' for x in q+m), al('L2.2 R2 L4.2 R6 B1.1 R11.3 R14 R13 D3.1 R18 R22 R25 R29 R32 R35 R38')+' '+' '.join(f'R{n}' for n in(178,181,184,187,174,190))]
E='\n'.join(L)
