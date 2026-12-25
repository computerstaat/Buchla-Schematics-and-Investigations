# Hand reading of drawing C2160 with its handwritten changes
import re
N='''Q2.2 IC1.2 R3 R232 C1
Q1.2 R210 R4 C3 @OSC
Q1.1 Q2.1
IC1.3 R1
IC1.6 R210
R232 R4 C2
C1 C2 C3 R6
Q35.2 R111
Q35.1 R112
Q35.3 Q36.2 @COM
Q36.3 R222 Q39.2
Q39.1 R115
Q39.3 R114 R116 R118
Q36.1 R114 R113
R116 J12
R118 R117 R119 Q37.2
Q37.3 R120
R120 R121 Q40.2
Q40.1 R123
Q40.3 R119 R122
R122 J13'''.split('\n')
G='J53 R1 R3 R6 R111 R113 Q37.1 C40.2'; P15='J52 C40.1 R121 R123 IC1.7 IC2.7 IC3.7'; M15='J54 R112 R117 IC1.4 IC2.4 IC3.4'; P24='J51 R222 R115'
osc=''; com=''; a='R193 R194'; b='R202 R203'
def up(t,d): return re.sub(r'\b([A-Z]+)(\d+)',lambda m:m[1]+str(int(m[2])+d.get(m[1],0)),t)
for k in range(8):
    d=dict(R=13*k,C=3*k,D=3*k,Q=4*k); u=lambda t:up(t,d)
    N+=[f'J{k+1} R{211+k} '+u('C4')]+u('''C4 R9 D1.1
R9 R8.2
R8.3 R7
D1.2 C5 R10 Q3.3
Q3.2 R11
R11 R12 Q4.2
Q4.1 R15
Q4.3 C6.1 R14
R14 R13 R16 Q6.2
Q6.3 R17 Q5.2
Q5.3 R16 R18.1 R19.1
R18.2 D2.2
R19.2 D3.2''').split('\n')
    osc+=u(' R8.1'); com+=u(' Q6.1'); b+=u(' D2.1'); a+=u(' D3.1'); G+=f' R{211+k} '+u('R7 C5 R10 Q3.1 C6.2 R13 R18.3 R19.3'); P15+=u(' R12 R15 R17 Q5.1')
for k in range(3):
    d=dict(R=23*k,C=4*k,D=2*k,Q=7*k); u=lambda t:up(t,d); X=f'Q{64+k}'
    N+=[f'J{k+9} R{219+k} '+u('C29')]+u('''C29 R126 D25.1
R126 R125.2
R125.3 R124
D25.2 C28 R127 Q41.3
Q41.2 R128
R128 R129 Q42.2
Q42.1 R131''').split('\n')+[u('Q42.3 C30.1 R130 R134')+f' {X}.2',u('C31.1 R139 R140')+f' {X}.1',u('R139')+f' R{226+k}.1',u('R146.2')+f' R{226+k}.2',u('R146.1')+f' R{229+k}',u('Q47.3 Q45.2')+f' R{223+k}']+u('''R140 Q47.2
Q45.1 R143
Q45.3 R142 R144
Q47.1 R142 R141
R134 R135 R136 Q46.2
Q46.3 R132
R132 R133 Q43.2
Q43.1 R138
Q43.3 R136 R137''').split('\n')+[u('R144')+f' J{18+k}',u('R137')+f' J{21+k}']
    osc+=u(' R125.1'); G+=f' R{219+k} '+u('R124 C28 R127 Q41.1 C30.2 R130 C31.2 R146.3 R141 Q46.1'); P15+=u(' R129 R131 R133 R138')+f' {X}.3 R{229+k}'; M15+=u(' R135'); P24+=u(' R143')+f' R{223+k}'
for d,c,j,e in((0,'C41','J14','R201'),(9,'C42','J15','R233')):
    u=lambda t:up(t,dict(R=d,IC=d//9,Q=d//9,D=d//9)); N+=[u('R194 IC2.2 ')+c,u('IC2.6 R195 ')+c,u('R195 R196 Q62.2'),u('Q62.1 R199 ')+e,u('Q62.3 R200'),u('R200 D31.2 ')+j,u('D31.1 R197 R198'),u('R198 IC2.3')]; M15+=u(' R193 R197'); P24+=u(' R196 R199'); P15+=' '+e
E='\n'.join(N+[a,b,G,P15,M15,P24]).replace('@OSC',osc).replace('@COM',com)
