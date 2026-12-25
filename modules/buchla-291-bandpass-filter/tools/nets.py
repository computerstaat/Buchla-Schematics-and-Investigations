import re
one='''J_1 R47.1 R2 VT1.3
R47.2 R1
R1 R2 VT1.5 R3
R3 R4 C1 R48 IC1.2
R5 IC1.3
IC1.6 R4 C1 R6 C2
R6 R7.2 R7.3
R7.1 C5 C6
C2 R8 C3 Q=1,1.3
Q=1,1.1 R9
R9 Q=1,2.2 R11 VT2.3
Q=1,2.1 R10
R11 VT2.5 R15 IC2.3
R15 C4.1
IC2.2 R12 R13
IC2.6 R13 R14 VT3.3
R14 VT3.5 C6 Q=2,1.3
Q=2,1.1 R16
R16 Q=2,2.2 R18
Q=2,2.1 R17
R18 R49 C7 VT4.3 IC3.2
R19 IC3.3
IC3.6 C7 VT4.5 R8 C3 C5 J_2
VT1.2 VT4.1
VT2.2 VT3.1
VT3.2 R27
VT4.2 R33
R27 Q3.3
R33 Q4.3
J_3 R46.1
R46.2 C8
C8 R45
R45 R20 R38 R40.1 IC4.3
R37.2 R38
J_4 R39
R39 R40.2
R40.3 R21 R22 R26 IC4.2
IC4.6 R25
R25 Q3.2
Q3.1 R26 R23 R24
R24 D1.1
R41.2 R42
R42 R28 R44.1 IC5.3
J_5 R43
R43 R44.2
R44.3 R29 R30 R31 IC5.2
IC5.6 R32
R32 Q4.2
Q4.1 R31 R34 R35 R36
R36 D2.2'''
st={'R':50,'C':10,'IC':5,'VT':4,'Q':4,'D':2}; L=[]; g=['J52']; p=['J51']; m=['J53']
for h in(1,2):
    def f(t):
        t=re.sub(r'Q=(\d),(\d)',lambda x:f'Q#{int(x[1])+4*(h-1)}{x[2]}',t)
        return re.sub(r'\b(IC|VT|R|C|D|Q)(\d+)',lambda x:x[1]+str(int(x[2])+st[x[1]]*(h-1)),t).replace('#','').replace('_',str(h))
    L+=[f(one)]; g+=f('R47.3 R48 R5 C4.2 R12 R19 R49 R46.3 R20 R37.3 R21 R23 D1.2 R41.3 R28 R29 R34 D2.1').split()
    p+=f('VT1.1 VT2.1 Q=1,1.2 Q=2,1.2 R37.1 R41.1 R30 IC1.7 IC2.7 IC3.7 IC4.7 IC5.7').split(); m+=f('R10 Q=1,2.3 R17 Q=2,2.3 R22 R35 IC1.4 IC2.4 IC3.4 IC4.4 IC5.4').split()
E='\n'.join(L+[' '.join(x) for x in(g,p,m)])
