import re
top='''R106.2 R108 R107
R107 R109 R9 IC2.4
R109 J_2
R110.2 R112 R111
R111 R113 R10 IC2.1
R113 J_3
IC2.3 IC2.2 R8 Q11.2
R12 Q11.1 Q12.1 Q2.2
Q12.2 R13 R15
R13 R14.2
Q12.3 R11 Q2.3
Q2.1 D4.1
Q11.3 R17
R17 IC4.5
R16 IC4.3
IC4.2 R18 R19
IC4.6 C1 R26
R26 IC1.6
R25 IC1.5
IC1.7 C1 R24 IC1.9 R32 J_4
R24 R23 IC1.2
IC1.1 R23 R19 R20
IC1.3 R22 R21
IC2.5 R21 IC3.11 IC3.5
R20 IC3.8
R7 IC3.6 IC3.9
IC3.10 IC3.13
IC1.14 R7
IC1.12 R5 R1 R2
IC1.13 R3 R4
IC1.8 C2 D3.2
IC1.10 R29 R30 R31
C2 R27 R28 D2.2
R32 R33 Q3.2
Q3.1 R34
Q3.3 D103.1
R1 S_1.3 R101
R101 J_1 S_1.4
S_1.1 D101.1
S_1.2 D102.1
D102.2 R102 C101'''
g='R106.3 R110.3 R9 R10 R8 R15 R16 R18 R25 R22 R2 R3 R30 R27 R33 R34 IC2.7 IC3.7'; p='R106.1 R108 R110.1 R112 R12 R14.1 R4 R31 R102 C101 IC1.4 IC4.7'; m='R11 D4.2 R28 IC1.11 IC4.4'
RM={1:35,2:36,3:37,4:38,5:41,7:39,8:40,9:42,10:43,11:44,12:45,13:46,14:47,15:48,16:49,17:50,18:51,19:52,20:53,21:54,22:55,23:56,24:57,25:58,26:59,27:60,28:61,29:62,30:63,31:64,32:65,33:66,34:67,101:104,102:105,106:114,107:115,108:116,109:117,110:118,111:119,112:120,113:121}
def bot(t):
    f=lambda x:{'R':lambda n:RM[n],'C':lambda n:{1:4,2:5,101:102}[n],'D':lambda n:n+3,'IC':lambda n:n+4,'Q':lambda n:{11:41,12:42,2:5,3:6}[n]}[x[1]](int(x[2]))
    return re.sub(r'(?<![\w.])(R|C|D|IC|Q)(\d+)',lambda x:x[1]+str(f(x)),t)
def up(t,h): return re.sub(r'(?<![\w.])(R|C|D|IC|Q)(\d+)',lambda x:x[1]+str(int(x[2])+200*h),t)
E=[]; G=['J52']; Pp=['J51']; M=['J53']; P12=['J54']
for h in(0,1):
    a=2*h+1; b=a+1; L=top.replace('_',str(a)).split('\n')+bot(top).replace('_',str(b)).split('\n')
    L+=[f'D2.1 D101.2 J{a}5',f'D5.1 D104.2 J{b}5','IC3.4 IC3.12 IC2.13 IC3.2','IC7.4 IC7.12 IC6.13',f'IC3.1 IC7.2 R103 S5{h+1}.2','IC3.3 D1.1','D1.2 R5 R6','R6 D6.1 R62','D3.1 R29 IC7.1','IC7.3 R41']
    L=[l for l in L if l not in('IC1.8 C2 D3.2x',)]
    L+=['IC9.3 R68 R69','IC9.2 R70','IC9.6 R70 C3.1 IC2.14 IC3.14 IC6.14 IC7.14','D107.1 D108.2','D108.1 R103']
    E+=[up(l,h) for l in L]; g_=g+' '+bot(g)+' R68 C3.2 '; G+=up(g_,h).split()+[f'S5{h+1}.1']; Pp+=up(p+' '+bot(p)+' R69 IC9.7',h).split()+[f'S5{h+1}.3']; M+=up(m+' '+bot(m)+' IC9.4',h).split(); P12+=up('D103.2 D106.2 D107.2',h).split()
E+=[' '.join(x) for x in(G,Pp,M,P12)]
# in the netlist list, a net that is split over two lines is joined here
def merge(E):
    out=[]
    for l in E: out.append(l)
    return '\n'.join(out)
E=merge(E)
E=E.replace('R17 IC4.5','R17 IC4.5')
