# matrix from its rule (row r, column k), amplifiers typed off the scan
L=[]; gnd=['R91']; mon=['R136','C13','IC13.2']
for m in(0,1):
    for k in range(5):
        i=5*m+k; b=20*m+4*k; L.append(f'J{i+1} S{i+1} '+' '.join(f'R{b+r+1}' for r in range(4))); L.append(f'S{i+1} R{81+i}'); mon.append(f'R{81+i}')
        for r in range(4): L.append(f'R{b+r+1} R{b+r+41}.2'); gnd.append(f'R{b+r+41}.3')
amps={1:('R92','R93'),2:('R94','R95'),3:('R96','R97'),4:('R98','R99'),5:('R104','R105'),6:('R112','R113'),7:('R120','R121'),8:('R128','R129')}
for n,(f,p) in amps.items():
    m=(n-1)//4; r=(n-1)%4; L.append(f'IC{n}.2 {f} C{n} '+' '.join(f'R{41+20*m+4*k+r}.1' for k in range(5))); L.append(f'IC{n}.3 {p}'); gnd.append(p)
L+='''IC1.6 R92 C1 R100 R107|IC2.6 R94 C2 R101 R115|IC3.6 R96 C3 R102 R123|IC4.6 R98 C4 R103 R131
R100 J11|R101 J12|R102 J13|R103 J14|R106 J15|R114 J16|R122 J17|R130 J18|R111 J19|R119 J20|R127 J21|R135 J22
IC5.6 R104 C5 R106 R108|IC6.6 R112 C6 R114 R116|IC7.6 R120 C7 R122 R124|IC8.6 R128 C8 R130 R132
IC9.2 R107 R108 R110 C9|IC10.2 R115 R116 R118 C10|IC11.2 R123 R124 R126 C11|IC12.2 R131 R132 R134 C12
IC9.6 R110 C9 R111|IC10.6 R118 C10 R119|IC11.6 R126 C11 R127|IC12.6 R134 C12 R135
IC9.3 R109|IC10.3 R117|IC11.3 R125|IC12.3 R133|IC13.3 R137|IC13.6 R136 C13 R138 R139|R138 J23|R139 J24'''.replace('\n','|').split('|')
gnd+='R109 R117 R125 R133 R137'.split(); D=[f'C{i}' for i in range(14,27)]
L+=[' '.join(gnd),' '.join(mon),' '.join(['R140']+D+[f'IC{i}.7' for i in range(1,14)]),' '.join(['R141']+D+[f'IC{i}.4' for i in range(1,14)])]
E='\n'.join(L)
