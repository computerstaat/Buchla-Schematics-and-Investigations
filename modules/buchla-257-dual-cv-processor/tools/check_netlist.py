# Compares the KiCad netlist with a net list read separately, by hand, off the scan.
import sys,re; sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from kisch import parse
t=parse(open(sys.argv[1]).read()); nets={}
def g(x,k): return [i for i in x if isinstance(i,list) and i[0]==k]
loose=re.compile(r'(R\d|C\d|J|S\d)')
for n in g(g(t,'nets')[0],'net'):
    nets[g(n,'name')[0][1].strip('"')]=sorted(g(a,'ref')[0][1].strip('"')+('' if re.match(r'(R\d|C\d|J\d|S\d)',g(a,'ref')[0][1].strip('"')) else '.'+g(a,'pin')[0][1].strip('"')) for a in g(n,'node'))
E='''GND: C1 R1 R112 D1.1 IC1.12 IC4.7 IC7.7 | R8 R11 C101 RV1.3 R15 R19 IC4.11 C4 R104 R105 R32 R36 R40 RV3.1
+15V: R2 R110 R111 R115 R116 IC1.3 IC4.14 IC7.14 IC2.11 IC3.11 IC5.11 IC6.11 | RV1.1 R12 S1 R22 RV2.1 RV2.2
-15V: IC2.7 IC3.7 IC5.7 IC6.7 | R16 R20 RV3.3
+12V: | D4.2
GNDPWR: | R41
: C1 R3 IC2.13
: R1 R2 R109 IC2.14
: R109 R4 IC2.12 | R10
: R4 D2.1 IC1.8
: R3 R110 R113 IC1.14
: R111 R112 R113 IC1.9
: D2.2 R114 IC5.12 | D3.2
: R114 R115 IC5.14
: R116 D1.2 IC5.13
: | J1 R101
: | RV1.2 R102
: | R101 R102 C2 R7 IC2.8
: | R8 IC2.9
: | R7 C2 IC2.10 R9
: | R9 R10 D3.1 IC1.11
: | C101 R11 IC1.10
: | IC1.13 R12 R13
: | R13 IC4.12 IC4.13
: | IC4.10 R22 IC4.5
: | J2 R103 R14
: | S1 R103
: | R14 R15 IC2.5
: | R16 R17 IC2.6
: | R17 IC2.4 IC4.1
: | J3 R18
: | R18 R19 IC2.2
: | R20 R21 IC2.1
: | R21 IC2.3 IC4.4
: | IC4.2 R24
: | IC4.3 R23
: | R23 R24 R25
: | R25 R26 C3
: | R26 C4 IC3.5
: | R27 IC3.6
: | R27 C3 IC3.4 R28
: | R28 R29 C102
: | R29 R30 C103
: | C102 C103 C104 R104 R105
: | R30 C104 R33 C7 R34 IC3.1 R107 RV4.3
: | RV2.3 R34
: | IC3.2 R32
: | R33 C7 IC3.3 R35
: | R35 C8 R37 IC3.14 RV4.1
: | IC3.13 R36
: | IC3.12 R38
: | R38 R37 C8 R39 J4
: | R39 R40 Q1.2
: | Q1.1 R41
: | Q1.3 D4.1
: | RV3.2 R107
: | RV4.2 R108
: | R108 J5'''
def toB(p):
    r,_,n=p.partition('.')
    m={'IC2':'IC5','IC3':'IC6','IC4':'IC7'}
    if r=='IC1': return 'IC1.'+{'11':'5','10':'4','13':'2'}[n]
    r=m.get(r) or re.sub(r'\d+',lambda k:str(int(k[0])+200),r)
    return r+('.'+n if n else '')
exp=set()
for l in E.splitlines():
    c,_,a=l.split(':',1)[1].partition('|'); c,a=c.split(),a.split(); b=[toB(p) for p in a]
    if c or l[0]!=':': exp.add(tuple(sorted(c+a+b)))
    else: exp.add(tuple(sorted(a))); exp.add(tuple(sorted(b)))
got={tuple(v) for k,v in nets.items() if not k.startswith('unconnected')}
print(len(got),'nets in KiCad,',len(exp),'expected; components',len(g(g(t,'components')[0],'comp')))
print('only KiCad:',*sorted(got-exp),sep='\n ');print('only expected:',*sorted(exp-got),sep='\n ')
print('unconnected pins:',sum(k.startswith('unconnected') for k in nets))
