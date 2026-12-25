# Hand reading of drawings B2170-1a, -2a and -3a
import re
N=[]; S={k:[] for k in('0','+15','-15','+24','-5','+5')}; BUS={}
def rn(t,f): # apply the numbering rule f(letter, number) to every part of a line
    return re.sub(r'\b([A-Z]+)(\d+)(?=\.|\b)',lambda m:f(m[1],int(m[2])),t)
def add(txt,f):
    for l in txt.strip().split('\n'):
        l=l.strip()
        if not l: continue
        m=re.match(r'(\S+) = (.*)',l)
        if m and m[1] in S: S[m[1]].append(rn(m[2],f))
        elif m: BUS.setdefault(m[1],[]).append(rn(m[2],f))
        else: N.append(rn(l,f))
# --- strips
ST='''PHI1 = R2.1 R2.2
PHI2 = R4
PHI3 = R7.1 R7.2
PHI4 = R9
PHI5 = R11
PHI6 = R13
PHI7 = R15
PHI8 = R17
R2.3 R1
R1 R3 J1
R4 R5 J2
R7.3 R6
R6 R8 J3
R9 R10 J4
R11 R12 J5
R13 R14 J6
R15 R16 J7
R17 R18 J8
R3 R5 R8 R10 R12 R14 R16 R18 R319
R319 C1
C1 R19 R20 C2
R20 C3 IC1.3
C2 IC1.2 R21 R22
R21 C4
IC1.6 R22 R23 C8
R23 C305 R24.1 R24.2
R24.3 C5 Q1.2
Q1.1 Q2.1 R26
Q2.3 R25 Q3.2
Q3.3 R27 R29
Q2.2 R27 R28 R328
R29 R30 Q4.2
Q4.3 R31 C6
C6 R32 R34 IC2.5
PHIREF = C15
C15 R33 R35 IC2.1
IC2.3 R336 IC2.4
IC2.6 IC2.2 R36 R38 R37
R37 C7 R43
0 = R19 C3 C4 C305 C5 R28 R30 Q4.1 R34 R35 C7 R38 D1.2 C9 R50 C11 R49 C13 R61 R64 R65
+5 = Q1.3 R25 Q3.1 R31 R32 R33 R336
-15 = R26 R39 R59 R62 R54 R55
+15 = R36 R41 R48 R57 Q6.3 R60 Q7.1
+15 = IC1.7
-15 = IC1.4
+24 = IC3.7 IC4.7 IC5.7 IC6.7 R53
-5 = IC3.4 IC4.4 IC5.4 IC6.4
C8 D1.1 D2.2
D2.1 R39 C9 IC3.3
IC3.2 R41 R42
IC3.6 R42 R328 R46 R56 D4.2
D4.1 R50 J17
R56 R58 Q5.2
Q5.3 R57 Q7.2
Q5.1 Q6.1 R59
Q6.2 R60 R61
Q7.3 R58 R62 R63 C14 R52
R63 C14 R64 D5.2
D5.1 R65 J18
R43 C10 R44
R44 C11 IC4.3
IC4.2 R45
IC4.6 R45 C10 R47
R47 R46 R51 IC5.2
IC5.3 R48 R49
IC5.6 Q8.2
Q8.3 R52
Q8.1 C13 Q9.3
Q9.2 R53
Q9.1 R54 IC6.3
IC6.6 IC6.2 D3.2
D3.1 R55 R51 J19'''
add(ST,lambda a,n:f'{a}{n}')
add(ST,lambda a,n:'PHI'+str(n) if a=='PHI' else f'{a}{n+(100 if n>300 else dict(R=65,C=16,Q=9,D=5,IC=6,J=3 if n>8 else 8)[a])}')
# --- occurs once
add('''R133 C33 Q20.2
Q20.1 R132 R131 IC13.1 IC13.2
IC13.3 IC14.1 IC15.1
IC13.6 IC14.2
IC14.6 IC14.11 IC16.12 IC16.13
IC14.5 IC14.12 IC16.9 IC16.10
IC14.8 IC15.3 IC16.1 IC16.2
IC14.9 IC15.2 IC16.4 IC16.5
IC15.6 IC15.11 IC17.12 IC17.13
PHIREF = IC15.5 IC15.12 IC17.4 IC17.5 IC13.4 R134
IC15.9 IC14.3 IC13.5 IC17.1 IC17.2
IC15.8 IC17.9 IC17.10
PHI1 = IC16.8
PHI2 = IC16.6
PHI3 = IC17.6
PHI4 = IC17.3
PHI5 = IC16.11
PHI6 = IC16.3
PHI7 = IC17.11
PHI8 = IC17.8
R134 R135 Q19.2
Q19.3 R136 R140 IC18.3
IC18.2 R137 R141 R142
R142 C34
HF = IC18.6 R141
+15 = R133 R132 R136 R137 R601 C601.1 R1601 C1601.1
-15 = C33 Q20.3 R135 R602 C602.2 R1602 C1602.2
+5 = R131 J52 IC2.14 IC8.14 IC13.14 IC14.14 IC15.14 IC16.14 IC17.14
0 = Q19.1 R140 C34 J53 IC2.7 IC8.7 IC13.7 IC14.7 IC15.7 IC16.7 IC17.7 C601.2 C602.1 C603.1 C1601.2 C1602.1 C1603.1
+15 = IC18.7
-15 = IC18.4
+24 = J51
-5 = D11.1 C603.2 D1105.1 C1603.2
J54 R601 R1601
J55 R602 D11.2 R1602 D1105.2''',lambda a,n:f'{a}{n}')
# --- keys; X = the added number for R16A
K17='''HF = R2.1
R2.3 R1
R2.2 R5
R5 R6 C2 D1.1
C2 C1 R4
C1 R3 J1
D1.2 C3 R7 Q1.3
Q1.2 R8 C4 D2.1
17P = D2.2
R8 R9 Q2.2
Q2.1 Q3.1 R10
Q3.3 R11 Q4.2
Q3.2 R12 R13
Q4.3 R15 C5
R15 C5 R14 R13 D3.2 D4.2 X1
D3.1 J21
17AP = D4.1
X1 R16 Q5.2
Q5.3 Q6.3 R18 Q7.2
17E = Q5.1 Q6.1
17A = Q7.3 R19 R20 R21.1
R19 R17 Q6.2
R20 D5.2
R21.2 D6.2
17V = D6.1
+15 = R6 R9 Q2.3 R11 R12 Q4.1 R18 Q7.1
-15 = R10
0 = R1 R3 R4 C3 R7 Q1.1 C4 R14 R16 R17 D5.1 R21.3'''
K4='''HF = R2.1
R2.3 R1
R2.2 R5
R5 R6 C2 D1.1
C2 C1 R4
C1 R3 J1
D1.2 C3 R7 Q1.3
Q1.2 R8 C4 R10
R8 R9 Q2.2
Q2.1 Q3.1 R11
Q3.3 R12 Q4.2
Q3.2 R15 R13 R14
Q4.3 R17 C5
R17 C5 R16 R14 D2.2 D3.2 X1
D2.1 J21
4AP = D3.1
X1 R18 Q5.2
Q5.3 Q6.3 R21 Q7.2
4E = Q5.1 Q6.1
4A = Q7.3 R20 R22 R23.1
R20 R19 Q6.2
R22 D6.2
R23.2 D7.2
4V = D7.1
R10 IC1.2 R26 C7
IC1.3 R25 R24
IC1.6 D4.2 D5.2
4PALL = D5.1
D4.1 R26 C7 R27 J31
+15 = R6 R9 Q2.3 R12 R15 Q4.1 R21 Q7.1 R25
-15 = R11
-5 = R27 IC1.4
+24 = IC1.7
0 = R1 R3 R4 C3 R7 Q1.1 C4 R13 R16 R18 R19 R24 D6.1 R23.3'''
def keys(txt,tag,cnt,b,step):
    for k in range(cnt):
        f=lambda a,n:f'R{b+500+k+1}' if a=='X' else a+str(n) if a in('PHI',) else f'{a}{b+n+(step.get(a,1))*k}'
        add(re.sub(rf'^{tag}A =',f'{tag}A{k} =',txt,flags=re.M),f)
keys(K17,'17',17,1000,dict(R=21,C=6,Q=7,D=6)); keys(K4,'4',4,2000,dict(R=27,C=7,Q=7,D=7))
def stairs(tag,b,n,r0,q0,rs): # r0: the end resistor; switches from the highest key to key 0
    s=[f'R{b+rs}']; top=f'R{b+r0}'
    for i in range(n):
        k=n-1-i; q=f'Q{b+q0+i}'; r=b+r0+1+3*i; BUS.setdefault(f'{tag}A{k}',[]).append(f'R{r}'); N.append(f'R{r} R{r+1} {q}.3'); S['-15'].append(f'R{r+1}'); s.append(q+'.1')
        if k: N.append(f'{top} {q}.2 R{r+2}'); top=f'R{r+2}'
        else: N.append(f'{top} {q}.2 R{b+rs+1}')
    return ' '.join(s)+f' R{b+r0}'
s17=stairs('17',1000,16,369,121,417); N.append(s17+' IC1003.2 C1104')
for i in range(3): pass
s4=stairs('4',2000,3,114,29,124)
# the 4 key board numbers the output resistor 123 and the one to -15 V 124
N[:]=[l.replace('Q2031.2 R2125','Q2031.2 R2123') for l in N]; N.append(s4+' IC2006.2 C2029')
one=lambda a,n:f'{a}{n}'
add('''17P = R1360 Q1120.2
Q1120.1 R1358 R1362
R1362 IC1001.2 R1363 C1103
IC1001.3 R1361 R1359
IC1001.6 D1103.2
D1103.1 R1363 C1103 R1364 J1041
17V = R1365 IC1002.3
IC1002.2 R1366 D1104.1
IC1002.6 D1106.2
D1106.1 D1104.2 R1367 J1042
17E = R1368
17AP = J1043
R1418 C1104 IC1003.6 J1044
IC1003.3 R1419
4V = R2111 IC2005.3
IC2005.2 R2112 D2029.1
IC2005.6 D2030.2
D2030.1 D2029.2 R2113 J2043
4E = R2110
4AP = J2042
4PALL = R2109 J2041
R2123 C2029 IC2006.6 J2044
IC2006.3 R2125
0 = R1359 R1419 R2125
+15 = R1361
+24 = R1360 Q1120.3 IC1001.7 IC1002.7 IC1003.7 IC2005.7 IC2006.7
-5 = IC1001.4 IC1002.4 IC1003.4 IC2005.4 IC2006.4 R2109
-15 = R1358 R1364 R1365 R1366 R1367 R1368 R1417 R2110 R2111 R2112 R2113 R2124''',one)
E='\n'.join(N+[' '.join(v) for v in BUS.values()]+[' '.join(v) for v in S.values()])
