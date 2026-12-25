L='''J1 C1|C1 C2 R2|C2 R1 IC1.3|R2 R3 R4 IC1.2|IC1.6 R4 R5|R5 IC2.2 U1.3|IC2.6 U1.5 R6 R7 R14|R6 J2|R7 D1.1 D2.2|D1.2 D3.2 C3.2 U1.2|D2.1 D4.1 C3.1 R8|R8 U2.1|U2.2 U1.1|J3 C4.1|C4.2 R9|R9 R10 U2.3|U2.5 R11 IC3.2|IC3.6 R11 R13|R13 J4|IC3.3 R12|R54 J5'''.split('|')
gnd='R1 R3 IC2.3 D3.1 D4.2 R10 R12 R101 R103 R57 R105 D26.2 R108 R116 R118 C105 R123 R125'.split(); p15='R104 R109 Z1.1 C102 Q8.1 R112 R117 Q10.2'.split(); m15='R110 R111 R122 R124 Z2.2'.split()
for n in range(5):
    r=lambda k:f'R{14+k+8*n}'; q=f'Q{n+1}'; u=f'U{n+3}'; i=f'IC{n+4}'; c=f'C{5+2*n}'; b=f'C{6+2*n}'; d=lambda k:f'D{5+k+4*n}'
    L+=[f'{r(0)} {c} {i}.3',f'{c} {r(1)} {q}.1',f'{r(3)} {q}.3',f'{q}.2 {r(5)} {u}.3',f'{i}.2 {r(2)} {r(4)} {r(5)}',f'{i}.6 {r(4)} {r(6)} '+(f'R{22+8*n}' if n<4 else 'R54 R55'),f'{r(6)} {d(0)}.1 {d(1)}.2',f'{d(0)}.2 {d(2)}.2 {b}.2 {u}.2',f'{d(1)}.1 {d(3)}.1 {b}.1 {r(7)}',f'{r(7)} {u}.1']; gnd+=[r(2),u+'.5',d(2)+'.1',d(3)+'.2']; p15.append(r(3)); m15.append(r(1))
L+='''R55 R56 IC9.3|IC9.2 R101|IC9.6 R56 R102 C15|R102 R103 J6|C15 R104 R57 IC10.2|IC10.3 R105 R106|R106 C101 D26.1|IC10.6 C101 D25.2 C103 D28.1|D25.1 R107|R107 R108 Q71.2|Q71.3 R109 Q6.2|Z1.2 Q6.1|Q71.1 Q72.1 Q6.3 R110|Q72.3 C102 Q8.3 IC11.3|Q8.2 R112 R113|R113 C103|IC11.6 R114|R114 R115 IC12.3 IC13.3|R115 R116 R111 Q72.2|R117 R118 IC12.2|IC12.6 D27.1|D27.2 D28.2 R120 Q9.3|IC13.6 R119 R120|R119 Q9.1|Q9.2 C105 Q10.3|IC13.1 C104|C104 R121|IC13.8 R121 D29.1|D29.2 R122 R123|Q10.1 R124 IC13.2 IC14.3|IC14.6 R127|R127 R126 J7|IC14.2 R125 R126'''.split('|')
for i in range(1,15):
    if i in(11,14): continue
    p15.append(f'IC{i}.7'); m15.append(f'IC{i}.4')
L+=[' '.join(gnd),' '.join(p15),' '.join(m15),'IC11.7 IC14.7','IC11.4 IC14.4 Z2.1']
E='\n'.join(L)
