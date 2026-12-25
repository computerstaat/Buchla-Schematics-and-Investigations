# Hand reading of drawings B2850-1A, B2850-2A and B2850-3
import re
N=[]; G='J53'; P15='J51'; M15='J52'; V5='J54'
def m(n,ic,xin,yin,cx,cy,out,ex=''): # three multipliers, resistor numbers in the order of the drawing
    global G; r=lambda i:f'R{n[i]}'
    N.extend(f'''{xin} {cx}.1
{yin} {cy}.1
{cx}.2 {r(1)} {ex}
{cy}.2 {r(2)}
{r(1)} {r(3)} {r(4)}.1 {r(8)} {ic}.10
{r(2)} {r(5)} {r(6)}.1 {r(7)} {ic}.9
{r(7)} {r(9)} {ic}.12
{r(9)} {ic}.11
{r(8)} {r(10)} {ic}.7
{r(10)} {ic}.8
{r(4)}.2 {r(11)}
{r(6)}.2 {r(12)}
{r(11)} {r(13)} {r(15)} {ic}.6
{r(12)} {r(14)} {r(16)} {ic}.13
{r(15)} {r(18)}.2
{r(16)} {r(19)}.2
{r(17)} {r(18)}.3 {r(19)}.3 {ic}.4
{r(17)} {r(18)}.1 {r(19)}.1 {ic}.2
{r(20)} {ic}.1
{out}'''.split('\n')); G+=f' {r(3)} {r(4)}.3 {r(5)} {r(6)}.3 {r(13)} {r(14)} {r(20)} {ic}.3'
m([0]+[*range(1,21)],'IC1','R229','R459','C1','C2','IC1.14 R99 R42 R43.1 R46')
m([0]+[*range(21,41)],'IC2','R429','S1.5','C3','C4','IC2.14 R100 R41 R43.3 R44.3 R50')
m([0]+[*range(58,64),64,65,66,67,68,69,70,71,72,73,74,75,76,77],'IC3','J5','J6 C14 R82','C7','C8','IC3.14 R79 C9 IC7.2','C13')
N+='''R99 J61
R100 J62
R41 R42 R45 R56 C5 IC5.2
R43.2 R45
R46 R47 IC4.2
IC4.3 R48
R47 IC4.6 R44.1 R51
R44.2 R49
R49 R50 R51 R53 C6 IC6.2
IC5.3 R55
IC6.3 R52
R56 C5 IC5.6 R57
R57 J3
R53 C6 IC6.6 R54
R54 J4
C13 C14 R78 IC7.3
R79 C9 IC7.6 R80 R81
R80 J7
R81 VTL1.3
R82 VTL2.3
VTL1.5 VTL2.5 R85 C10 IC8.2
IC8.3 R84
R85 C10 IC8.6 R86
R86 J8
R83 VTL1.1 VTL2.1
VTL1.2 Q1.3
VTL2.2 Q2.3
Q1.1 R89
Q2.1 R90
R89 R90 R92
Q1.2 R87 R88 R94 R95.1
Q2.2 R91 R95.3
R93.2 R94
R95.2 R96
R96 J9'''.split('\n'); G+=' R48 R55 R52 R78 R84 R88 R91 R93.3'
b1p='R97 C11.1 R83 R93.1 IC1.15 IC2.15 IC3.15 '+' '.join(f'IC{i}.7' for i in(4,5,6,7,8)); b1m='R98 C12.2 R87 R92 IC1.5 IC2.5 IC3.5 '+' '.join(f'IC{i}.4' for i in(4,5,6,7,8)); G+=' C11.2 C12.1'; P15+=' R97'; M15+=' R98'
PH='''C1.1 R1 @IN
C1.2 R2
R2 R30 R31 Q1.3 Q7.3
'''
def st(j,p,rs,rd,rt,c,rn,nxt,trim=0): return f'''Q{j}.2 R{rd} Q{p}.2
R{rd} R{rt} Q{p}.1 C{c}{'.1' if c in(2,3,9,10) else ''}
Q{j}.1 R{rs} Q{p}.3 {f'R{trim}.2' if trim else f'R{rn}'}
C{c}{'.2' if c in(2,3,9,10) else ''} R{rn} {nxt}
'''+(f'R{rn} R{trim}.1\n' if trim else '')
PH+=st(1,12,3,4,5,2,6,'Q2.3')+st(2,13,7,8,9,3,10,'Q3.3')+st(3,14,11,12,13,4,14,'Q4.3')+st(4,15,15,16,17,5,18,'Q5.3')+st(5,16,19,20,21,6,22,'Q6.3')+st(6,17,23,24,25,7,26,'C8.2')
PH+=st(7,18,32,33,34,9,36,'Q8.3',35)+st(8,19,37,38,39,10,41,'Q9.3',40)+st(9,20,42,43,44,11,46,'Q10.3',45)+st(10,21,47,48,49,12,51,'Q11.3',50)+st(11,22,52,53,54,13,56,'C14.2',55)
PH+='''C8.1 R27 IC1.3
IC1.2 R28
IC1.6 R28 R29
C14.1 R57 IC9.3
IC9.2 R58 C18
IC9.6 R58 C18 R59 @RAW'''
PP='R5 R9 R13 R17 R21 R25 R34 R39 R44 R49 R54 IC1.7 IC9.7'; PM='R3 R7 R11 R15 R19 R23 R31 R32 R37 R42 R47 R52 IC1.4 IC9.4'; rails={}
for o,inp,raw in((200,'S1.2','R293 R295'),(400,'J2','')):
    up=lambda t:re.sub(r'\b(R|C|Q|IC)(\d+)',lambda x:x[1]+str(int(x[2])+o),t)
    N+=[l.replace('@IN',inp).replace('@RAW',raw) for l in up(PH).split('\n')]; G+=' '+up('R1 R30 R27 R57'); rails[o]=(up(PP),up(PM))
N+=['R459 C2.1','R259 S1.4','J1 S1.1','R291 S1.3','R297 S1.6']; N=[l for l in N if l not in('R459 C2.1','R429 C3.1')]+['R429 C3.1','R459 C2.1']
OS='''J10 R60
R60 R61.2
R61.1 R62 R64.1 R67 R68 IC2.2
R62 R63.2
R61.3 R66 @R301 IC2.3
J11 C15.2
C15.1 R65
R65 R64.2
IC2.6 R67 R69 R71 IC4.2
R69 R70 IC5.2
R71 IC5.3 Q23.2
Q23.3 R73
R73 R74 Q24.3
Q24.2 IC11.8
IC5.6 R70 R75
R75 C16 IC6.2
IC6.3 R76 @R302
IC6.6 C16 IC7.3 R80 R83 R85 R86 D7.1
IC7.2 R77 R78
IC7.8 D3.1 D4.2
IC7.6 IC12.10 IC12.12
IC8.2 R79 R80
IC8.3 R81
IC8.8 D5.1 D6.2
IC8.6 IC12.2 IC12.4
IC4.3 R72 R98
IC4.6 R98 D2.1 R96
IC4.8 D1.1
D2.2 R92 IC12.9 IC12.1 IC11.4 IC11.5
IC11.6 IC12.5 IC12.13
IC12.8 IC12.6 IC11.12
IC12.3 IC12.11 IC11.2
IC11.11 IC11.1
IC11.3 IC11.13 IC11.9 IC11.10
R83 R82 D7.2 D8.2 Q25.3
R85 Q25.2
Q25.1 R84 IC3.3
R86 R87 R89.1 R89.2
R89.3 R88 R90 C17 IC3.2
IC3.6 R90 C17 R91
R93 R94 IC10.2
R95 IC10.3 Q26.2
R96 C19 Q26.3
IC10.6 R94 R97'''
up=lambda t:re.sub(r'(?<!@)\b(R|C|Q|IC|D)(\d+)',lambda x:x[1]+str(int(x[2])+200),t).replace('@','')
N+=up(OS).split('\n'); G+=' '+up('R63.3 R64.3 R66 R68 Q23.1 Q24.1 R76 R77 D3.2 R81 D5.2 R72 D1.2 R82 D8.1 R84 R87 R88 Q26.1 C19 IC11.7 IC12.7'); V5+=' '+up('D4.1 D6.1 R92 IC11.14 IC12.14')
b2p='R303 C303.1 R301 R302 '+up('R63.1 R74 R78 R79 '+' '.join(f'IC{i}.7' for i in(2,3,4,5,6,7,8,10)))+' '+rails[200][0]; b2m='R304 C304.2 '+up(' '.join(f'IC{i}.4' for i in(2,3,4,5,6,7,8,10)))+' '+rails[200][1]
b3p='R503 C503.1 '+rails[400][0]; b3m='R504 C504.2 '+rails[400][1]; G+=' C303.2 C304.1 C503.2 C504.1'; P15+=' R303 R503'; M15+=' R304 R504'
seen=set(); O=[]
for l in N+[b1p,b1m,b2p,b2m,b3p,b3m,G,P15,M15,V5]:
    k=' '.join(sorted(set(l.split())))
    if k not in seen: seen.add(k); O.append(l)
E='\n'.join(O)
