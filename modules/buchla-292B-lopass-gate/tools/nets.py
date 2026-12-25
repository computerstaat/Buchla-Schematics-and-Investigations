import re
one='''J_1 R2
R1.2 R3
R2 R3 R4 C11_ IC1.2
R6 R7 IC1.3
IC1.6 C11_ R13
R13 VT1.2
VT1.1 VT2.2
VT2.1 R4 C1.2 D1.2 R5
J_2 R8
R8 R9 C2
C2 R10 IC2.3
IC2.2 R11 R12
IC2.6 R11 VT1.5
VT1.3 VT2.5 C10_ C3
VT2.3 R14 C4 R15 Q1.G
C3 S_2.2
S_2.1 Q1.S R16 C5
C5 R17 IC3.3
IC3.2 R18 R19
IC3.6 R19 R20 R8_
R20 J_3
R9 S_1.1
R14 S_1.3'''
st={'R':20,'C':5,'IC':3,'VT':2,'Q':1,'D':1}
L=[]; g=['J55','C123','C121.2','C122.1','R87']; p=['R101','C121.1','C123','IC13.7']; m=['R102','C122.2','IC13.4']; n=['J54']
for i in range(9): p.append(f'C{124+i}'); m.append(f'C{124+i}')
for c in(1,2,3,4):
    def f(t): return re.sub(r'\b(IC|VT|R|C|D|Q)(\d+)(_?)',lambda x:x[0].replace('_',str(c)) if x[3] else x[1]+str(int(x[2])+st[x[1]]*(c-1)),t).replace('_',str(c))
    L+=[f(one).replace('Q%d.G'%c,'Q%d.3'%c).replace('Q%d.S'%c,'Q%d.1'%c)]; g+=f('R1.3 IC1.7 C1.1 D1.1 R5 R7 R10 R12 C10_ C4 R15 R17 R18 S_1.2').split(); p+=f('R1.1 R6 Q1.2 IC2.7 IC3.7').split(); m+=f('R16 IC2.4 IC3.4').split(); n+=f('IC1.4').split()
L+=['R81 R82 R83 R84 R85 IC13.2','IC13.6 R85 R86','R86 J51','R87 IC13.3','J52 R101','J53 R102']
E='\n'.join(L+[' '.join(x) for x in(g,p,m,n)])
