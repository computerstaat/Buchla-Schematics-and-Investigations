import re
a='''J1 R101.1|C1 R101.2|C1 R4 IC1.2|R4 R3.1 R1|R2 R3.2|IC1.1 R5 R6 D1.2 D3.2 C2|IC1.3 D1.1 D2.2 R8|R8 R102.2|D2.1 C3 IC1.5 R102.1
R6 D3.1 R7 R10|IC1.6 R9 R11|IC1.4 C2 R12|R12 R11 R10 J2 S1.2|S1.1 R13|S1.3 C4|R13 C4 R14|IC1.8 R14 R17 C5|IC1.9 R15 R16|IC1.10 R17 C5 R18
IC1.14 R18|IC1.13 R19 R20 C6|C6 R21|IC1.12 R20 R21 R23 R22|R22 C7|R23 C7 R24 D4.2|D4.1 J3 R27|R24 R25 Q1.2|Q1.3 R26|R26 D101.1'''.replace('\n','|').split('|')
gnd='R101.3 R3.3 R5 R7 R9 R16 R19 R27 C3'; N='R25 Q1.1'
def ch(t,c):
    def f(k):
        x,d=k[1],int(k[2]); return x+str(d+{'IC':c,'J':3*c}.get(x,200*c))
    return re.sub(r'\b(IC|[A-Z])(\d+)',f,t)
E='\n'.join([ch(t,c) for c in range(3) for t in a]+[' '.join(ch(t,c) for c in range(3))+x for t,x in((gnd,' C101 C102'),(N,''),('D101.2',''),('R2 R15 IC1.11',' R103 C101'),('R1 IC1.7',' R104 C102'))])
