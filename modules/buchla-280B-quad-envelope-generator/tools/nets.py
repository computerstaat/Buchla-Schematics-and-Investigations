import re
a='''J1 S1.3 C1 R4|S1.1 D1.1|S1.2 R1 D2.1|D2.2 C1 R3|D1.2 R5 C2|R1 R2 IC1.2|IC1.3 R6 R7 R9|IC1.6 R7 R8|R8 D3.2 D4.1|R9 R10 Q1.3|R10 D4.2 R13.1|D3.1 R11.1|R11.2 R12 D5.1 R101|R13.2 R14 D6.2 R16|R11.3 R13.3 R12 R14 R15
D5.2 R101 D6.1 R16 IC2.2 C3|Q1.2 R19|IC2.3 R17|IC2.6 C3 Q1.1 D7.2 IC3.2 Q2.2|D7.1 R18 J2|IC3.3 R20 R102|IC3.6 R102 C4|C4 R21 R22 D8.2|D8.1 J3|Q2.3 R25 Q3.2|Q2.1 R23 R24|Q3.3 R24 LA1.1'''.replace('\n','|').split('|')
r=[('R2 R3 R4 C2 R6 R15 R17 R18 R20 R21 R23 LA1.2',' C103'),('R5 R19 IC1.7 IC3.7',' R103 C101'),('R22 IC1.4 IC3.4',' R104 C102 D102.2'),('R25 Q3.1 IC2.7',''),('IC2.4',' D102.1 C103')]
def ch(t,c): return re.sub(r'\b(IC|LA|[A-Z])(\d+)',lambda m:m[1]+str(int(m[2])+(3*c if m[1]=='J' else 200*c)),t)
E='\n'.join([ch(t,c) for c in range(4) for t in a]+[' '.join(ch(t,c) for c in range(4))+x for t,x in r]+['C101 C102'])
