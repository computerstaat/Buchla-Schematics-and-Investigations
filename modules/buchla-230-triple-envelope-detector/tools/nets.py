import re
a='''J1 R1.1|R1.2 C1|C1 R2 R3|R3 IC1.3|IC1.2 C2 R4 D1.2 R26 D3.2 R7|IC1.1 R23.3|IC1.5 R23.1|IC1.6 D1.1 D2.2 R5|D2.1 R8|R8 R9 C3 R6.2 R6.3|R5 R6.1
R9 Q1.2|Q1.3 R11 Q2.2|R13 Q2.1|Q1.1 R10 R12|Q2.3 R12 C2 R14 R17|R14 J2 R26 R24|R24 R15 S1.2|S1.1 D3.1|S1.3 R7
R17 R16 R18 Q3.2|Q3.3 R19|R19 R20 Q4.2|Q4.3 R18 R22 R21 C4|R22 LA1.1|R21 C4 R25 D4.2|D4.1 J3'''.replace('\n','|').split('|')
r=['R1.3 R15','R2 R4 C3 R10 Q3.1 R25 LA1.2','R11 R13 R20 Q4.1','R23.2 R16 IC1.4','IC1.7']
def ch(t,c):
    def f(k):
        x,d=k[1],int(k[2]); return x+str(d+{'IC':c,'J':3*c}.get(x,100*c))
    return re.sub(r'\b(IC|LA|[A-Z])(\d+)',f,t)
E='\n'.join([ch(t,c) for c in range(3) for t in a]+[' '.join(ch(t,c) for c in range(3)) for t in r])
