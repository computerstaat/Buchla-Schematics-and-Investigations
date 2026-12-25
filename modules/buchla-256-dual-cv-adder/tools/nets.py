a='''J1 R5|J2 R6|J3 R7|J4 R8|R5 R1.2|R6 R2.2|R7 R3.2|R8 R4.2|R1.1 R2.1 R3.1 R4.1 R10 R11 IC1.2|R1.3 R2.3 R3.3 R4.3 R12 R14 IC2.3|R9.2 R10|IC1.3 R13|R11 R12 IC1.6|IC2.2 R18|IC2.6 R19|R19 R15 Q1.2|R16 R17 Q1.1|Q1.3 R21 R14 R20 D1.2|R20 J5'''
import re
m=lambda t:re.sub(r'\b(R|IC|J|Q|D)(\d+)',lambda k:k[1]+str(int(k[2])+{'R':21,'IC':2,'J':5,'Q':1,'D':1}[k[1]]),t)
rails={'g':'R9.3 R13 R18','p':'R9.1 R17 D1.1 IC1.7 IC2.7 C101 C102','n':'R21 IC1.4 IC2.4 C101 C102','v':'R15 R16'}
E='\n'.join(a.split('|')+m(a).split('|')+[r+' '+m(r).replace('C101','C103').replace('C102','C104') for r in rails.values()])
