import re
one='''J_1 R4 R3
R3 C1
R1.2 R2
R4 C1 R2 {1.7}
{1.6} R6 C2 R8.1 R8.2 (9-)
R5 C2
J_4 R5 R6
(9+) R7
R8.3 R9
R9 R10 D1.2 VC1.1
VC1.2 R11
(9o) R11
J_2 S_2 R13 C3
J_5 S_2
C3 R12 (7+)
(7-) R14 R15
(7o) R14 VC1.3
R15 {1.2}
VC1.4 C10_ C4
C4 {2.3}
VC1.5 R16 C5 R26 (8+)
R16 {2.7}
(8-) R25
(8o) R25 {2.2} R27 R28 R29
R27 J_3
R28 J_6
R19 R17 R18 {1.1} {2.8} [ga]
J_7 R19
S_1.1 R18
R20 R21 R22 {2.1} [la]
J_8 R20
S_1.4 R22
[gy] R23
[ly] R24'''
L=['J52 R123','R123 R122 S51.2','R122 D13.2','R124 R125 IC13.6','IC13.7 R125 R126','R126 J51','R30 R60 IC13.2','R90 IC13.3','R60 IC13.1']; g='J54 R124 R30 R90 S51.3 S52.1 D13.1 IC1.5 IC2.5 IC3.5 IC4.5 IC5.7 IC6.7'.split(); p5='J56 S51.1 S52.3 IC5.14 IC6.14'.split(); le=['S52.2']; sb=['IC13.5']
p=['J53']+[f'IC{i}.13' for i in(1,2,3,4)]+[f'IC{i}.8' for i in range(7,14)]; m=['J55']+[f'IC{i}.4' for i in(1,2,3,4,*range(7,14))]
M={2:15,3:14,1:16,7:10,6:11,8:9}
for c in(1,2,3,4):
    k=c-1; h=k%2; pr=k//2; step={'R':30,'C':5,'D':1,'VC':1}
    def f(t):
        t=re.sub(r'(?<![\w{(])(VC|R|C|D)(\d+)(_?)',lambda x:x[0].replace('_',str(c)) if x[3] else x[1]+str(int(x[2])+step[x[1]]*k),t)
        t=re.sub(r'\{(\d)\.(\d)\}',lambda x:f'IC{int(x[1])+2*pr}.{M[int(x[2])] if h else x[2]}',t)
        t=re.sub(r'\((\d)([-+o])\)',lambda x:f"IC{int(x[1])+3*pr}.{({'+':5,'-':6,'o':7} if h else {'+':3,'-':2,'o':1})[x[2]]}",t)
        t=re.sub(r'\[(\w\w)\]',lambda x:f"IC{5+pr}.{({'ga':9,'gy':8,'la':11,'ly':10} if h else {'ga':3,'gy':4,'la':5,'ly':6})[x[1]]}",t)
        return t.replace('_',str(c))
    L+=[f(one).replace(f'IC{5+pr}.{8 if h else 4} {f("R23")}',f'IC{5+pr}.{8 if h else 4} {f("R23")}'),f'{f("R23")} D{3+2*c}.1',f'{f("R24")} D{4+2*c}.1']
    g+=f('R1.3 R7 R10 D1.1 R12 R13 {1.3} C10_ {2.6} C5 R26 R17 R21').split(); p+=f('R1.1').split(); p5+=[f'D{3+2*c}.2',f'D{4+2*c}.2']; le+=f('{1.8} S_1.3').split(); sb+=f('R29').split()
E='\n'.join(L+[' '.join(x) for x in(g,p,m,p5,le,sb)])
