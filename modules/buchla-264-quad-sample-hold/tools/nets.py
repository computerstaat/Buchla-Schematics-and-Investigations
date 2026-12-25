import re
sec='''J1 R8 C2 S1|C2 S1 R9|R9 R12 R12A IC2.3|R11 R10 IC2.2|R12A C3|C3 IC2.6 R19|R19 Q1.3|S5.1 COM|S5.3 J5|S5.2 R13|R13 R14 IC3.3|R15 IC3.2|IC3.6 R18|C4 IC3.1|C4 R16|R16 IC3.8 D1.1|D1.2 R17 R20
R18 Q1.@|Q1.@ C5 Q2.3|R22 Q2.2|Q2.1 R21 R15 IC4.3|IC4.2 R23 R25|R23 OFF|IC4.6 R24|R24 D2.2|D2.1 R25 R26 J9'''.replace('\n','|').split('|')
def sh(t,c):
    def f(m):
        x,d=m[1],int(m[2]); return x+str(d+{'IC':3*c,'J':c,'S':c,'Q':2*c,'D':2*c}.get(x,100*c))
    return re.sub(r'\b(IC|[RCJSQD])(\d+)',f,t)
L=[sh(t,c) for c in range(4) for t in sec]
i=[k for k,t in enumerate(L) if '@' in t]
for k in i: L[k]=L[k].replace('@','1' if L[k].startswith('R') else '2')   # source/drain of the switch FET are interchangeable
com=[t for t in L if ' COM' in t]; off=[t for t in L if ' OFF' in t]; L=[t for t in L if t not in com+off]
L+=[' '.join(t.replace(' COM','') for t in com)+' J13',' '.join(t.replace(' OFF','') for t in off)+' IC1.6 R6',
 'R1.2 R3','R3 R6 C1 IC1.2','C1 R4','R4 R2.2','R2.1 J14','R5 R7 IC1.3','R401 C401 C402 IC4.7 IC7.7 IC10.7 IC13.7','C402 D9.1 IC4.4 IC7.4 IC10.4 IC13.4']
P15=['R1.1','R7','IC1.7']; N15=['D9.2','IC1.4']; G=['R1.3','R2.3','R5','C401']
for c in range(4): P15+=sh('R11 R22 IC2.7 IC3.7',c).split(); N15+=sh('R20 R21 R26 IC2.4 IC3.4',c).split(); G+=sh('R8 R10 R12 R14 R17 C5',c).split()
# adaptor, numbers as on the drawing; the offset of 500 is applied below
a=['J15 R7 R1','R7 R8 C1','C1 R9 R10 Q3.2','Q3.3 R11 C2','C2 R12 R13 Q5.2','R13 Q4.3','Q4.1 R14','Q4.2 R15 R16 C3','Q5.3 C3 R17','R1 R2 Q1.2','Q1.3 R3 R4','R4 R5 Q2.2']
em='R17 R18'; su='R6 Q2.3'; P5=['R3','R6','IC1.14','IC2.14']; N=['R8','R10','Q3.1','R14','R15','IC1.7','IC2.7']; aN15=['R9','R16','R18']; aP15=['R11','R12','Q5.1']; aG=['R2','R5','Q1.1','Q2.1']
g=[('IC1.11 IC1.10','IC1.13','IC1.9','IC1.8 IC1.12'),('IC1.3 IC1.4','IC1.1','IC1.5','IC1.6 IC1.2')]; g+=[tuple(x.replace('IC1','IC2') for x in t) for t in g]
S=[dict(r=dict(zip((30,31,32,34,35,36,37,38,39,40),(20,21,22,23,24,25,26,27,28,29))),q=(6,7,8),c=(4,5),d=(1,2,9),x=(63,67))]
for v in(0,1,2): S.append(dict(r={k:k+11*v for k in range(30,41)},q=(9+3*v,10+3*v,11+3*v),c=(7+3*v,8+3*v),d=(3+2*v,4+2*v,10+v),x=(64+v,68+v)))
for v,s in enumerate(S):
    r=lambda k:f"R{s['r'][k]}"; q=s['q']; c=s['c']; d=s['d']; x=s['x']; out,su1,rc,fb=g[v]
    a+=[f"Q{q[0]}.2 {r(30)} "+(f"R19" if v==0 else f"{r(33)} C{3*v+3}"),f"Q{q[0]}.3 {r(32)}",f"{r(31)} {r(32)} Q{q[1]}.2"+(f' J{18+v}' if v>1 else ''),f"Q{q[1]}.3 C{c[0]} R{x[1]} {r(35)}"+(f' {r(33)}' if v else ''),
        f"C{c[0]} {r(34)} D{d[0]}.2",f"{r(35)} {r(36)} Q{q[2]}.2",f"Q{q[2]}.3 {r(37)} {r(38)} C{c[1]}"+(f' C{3*v+6}' if v<3 else ''),f"{r(38)} D{d[2]}.1",f"C{c[1]} {r(39)} {rc}",out,f"{fb} {r(40)} D{d[1]}.2",f"D{d[0]}.1 D{d[1]}.1 R{x[0]} J{16+v}"]
    em+=f" Q{q[0]}.1"; su+=f" {su1}"; P5+=[r(37),r(39),f"D{d[2]}.2"]; N+=[r(30),r(34),f"R{x[1]}",f"Q{q[2]}.1"]; aN15+=[r(36),f"R{x[0]}"]; aP15+=[r(31),r(40),f"Q{q[1]}.1"]+(['R19'] if v==0 else [])
up=lambda t:re.sub(r'\b(IC|[RCQD])(\d+)',lambda m:m[1]+str(int(m[2])+500),t)
L+=[up(t) for t in a+[em,su,' '.join(P5),' '.join(N)]]+[' '.join(P15)+' '+up(' '.join(aP15)),' '.join(N15)+' '+up(' '.join(aN15)),' '.join(G)+' '+up(' '.join(aG))]
E='\n'.join(L)
