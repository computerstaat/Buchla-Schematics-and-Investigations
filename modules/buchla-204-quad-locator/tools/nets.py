# photoresistor ends (VT pins 3 and 5, VR pins 1 and 2) and lamp ends are interchangeable; pin numbers follow the KiCad symbols
# read from the scan for stage 1, expanded with the number ranges given on the drawing
T='''j5 R8
R8 Q1.3 R3
R3 R1 R2 L1.2 L2.1 I1.3
I1.2 I2.2 R9 R10
I1.6 R5
R5 R4 Q1.2
Q1.1 R6 R7
R13 R11 R12 L3.2 L4.1 I2.3
I2.6 R14
R14 R15 Q2.2
Q2.1 R16 R17
Q2.3 R13 R18
R18 j6
j1 R101
R101 R74 R75 Q9.2
R73.2 R74
Q9.3 R76 Q10.2
Q9.1 R77
Q10.3 V2.1 R93
R77 V2.2 V1.1
R93 Q11.2
Q11.3 V3.1
V3.2 V4.1
I9.3 R87 R78 R82
I9.2 R80
I9.6 R78 R79 V2.3
R79 V2.5 C1 I10.2
I10.3 R81
I10.6 C1 R84 R85
R84 D2.2 Q12.3
D2.1 D1.1
D1.2 R83 R82
R85 I11.2
I11.3 R88 R91
I11.6 R88 R86 V1.3
R86 V1.5 C2 I12.2
I12.3 R89
I12.6 C2 R87 R90
R90 D4.2 Q13.3
D4.1 D3.1
D3.2 R91 R92
Q12.1 R99 V3.3
Q13.1 R100 V4.5
j3 R94
j4 R95
I13.2 R102
I13.6 R102 R103 R104
R104 j7
I14.2 R105
I14.6 R105 R106 R107
R107 j8
j2 S1.1 C301
S1.2 R98
C301 R301 I301.3
I301.2 R302 R303
I301.6 R302 V301.3 V302.3 V303.3 V304.3
V301.5 R304
V302.5 R305
V303.5 R306
V304.5 R308
R307 R309 V301.1 V303.1
V301.2 Q301.3
V302.2 Q302.3
V303.2 Q303.3
V304.2 Q304.3
R103 Q301.2 Q303.2 R309 R312
Q302.2 Q304.2 R310 R313
Q301.1 Q302.1 R311
Q303.1 Q304.1 Q306.3
R311 R314 Q305.3
R106 R314 R315 Q305.2
Q305.1 Q306.1 R316
Q306.2 R317 R318'''
import re
def conv(t,k):
    p,_,n=t.partition('.'); a,b=re.match(r'([A-Za-z]+?)(\d+)$',p).groups(); b=int(b)
    if a=='j': return f'J{10*(k+1)+b}'
    g=2 if b>300 else 0 if (a=='R' and b<73) or (a in'IQ' and b<3) else 1
    x={'R':('R',(18,35,18)),'I':('IC',(2,6,1)),'Q':('Q',(2,5,6)),'V':('VT',(4,4,4)),'L':('VR',(4,4,4)),'D':('D',(4,4,4)),'C':('C',(2,2,1)),'S':('S',(1,1,1)),'B':('B',(1,1,1))}[a]
    return f'{x[0]}{b+x[1][g]*k}'+('.'+n if n else '')
E_=lambda s,ks=range(4):[' '.join(conv(t,k) for t in s.split()) for k in ks]; al=lambda s:' '.join(E_(s))
L=[l for x in T.split('\n') for l in E_(x)]
L+=E_('R94 R97 I13.3 V3.5',(0,1))+E_('R95 R96 I14.3 V4.3',(0,1))+E_('R94 R97 I13.3 V4.3',(2,3))+E_('R95 R96 I14.3 V3.5',(2,3)) # last two units: wires interchanged
for i,rn in enumerate((304,305,306,308)): L+=[al(f'R{rn}')+f' IC{305+i}.2 C{305+i} R{373+3*i}',f'IC{305+i}.3 R{374+3*i}',f'IC{305+i}.6 C{305+i} R{373+3*i} R{375+3*i}',f'R{375+3*i} J{1+i}']
L+=[al('R98')+' R385 C309 IC309.2','IC309.3 R386','IC309.6 R385 C309 R387 R388','R387 J5','R388 J6']
ics=[f'IC{i}' for i in [*range(1,33),*range(301,310)]]
L+=[al('L1.1 R1 L3.1 R11 R7 R17 R9 R73.1 R76 Q10.1 V4.2 Q12.2 Q13.2 V302.1 V304.1 R307 R310')+' '+' '.join(i+'.7' for i in ics),al('R4 R6 R15 R16 B1.2'),al('R97 R96 R99 R100 R312 R315 R316 R318')+' '+' '.join(i+'.4' for i in ics)]
L+=[al('L2.2 R2 L4.2 R12 R10 B1.1 R73.3 R75 Q11.1 V1.2 R80 R81 R83 R89 R92 R301 R303 R313 R317')+' R374 R377 R380 R383 R386']
E='\n'.join(L)
