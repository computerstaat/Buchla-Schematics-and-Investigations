import re
one='''J_1 R3
R1.2 R2
R2 R3 R6 R8 R11 IC1.2
R7 IC1.3
IC1.6 R11 R12 D1.2
J_2 R4
R4 R5 R8 R9
R9 R13.2 IC2.2
R10 IC2.3
R12 R13.1
R13.3 R14
IC2.6 R14 D6.1
D1.1 D2.2 C1
C2 D6.2 D5.1
D2.1 D3.2 C3.2
D3.1 D4.2 C5 R17 R16 IC3.3
D4.1 D5.2 C4.1
C3.1 C4.2 C6 S_2.4
R16 R15.2
R17 S_1.1
R5 S_1.2 S_1.4
IC3.6 C6 R18 S_2.3
R18 R19 C7 IC4.2
R20 IC4.3
IC4.6 R19 C7 R21
R21 J_3
R22 R6 R15.1 IC1.7 IC2.7 IC3.7 IC4.7
R23 R15.3 IC1.4 IC2.4 IC3.4 IC4.4'''
L=[]; g=['J52','R24']; p=['J51']; m=['J53']; w=['R24']
for c in(1,2,3,4):
    f=lambda t:re.sub(r'\b(IC|R|C|D)(\d+)',lambda x:x[1]+str(int(x[2])+100*(c-1)),t).replace('_',str(c))
    L+=[f(one)]; g+=f('R1.3 R7 R10 C1 C2 C5 R20').split(); p+=f('R1.1 R22').split(); m+=f('R23').split(); w+=f('S_1.3').split()
E='\n'.join(L+[' '.join(x) for x in(g,p,m,w)])
