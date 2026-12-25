# Hand reading of the drawings B2370-1, B2370-2a, B2370-3a and B2370-4, straight from the scans.
# Pin numbers of R129 and PC801 are free (not on the scans). Not from the scans: the inverters IC40 and IC41, pins 6 and 7 of the MC7490P (to 0 V), PC801 to -15 V,
# the supply pins of IC2, and which octave contact goes to which input of IC5 and IC6 (S2 has pin numbers only).
L=[]
# --- B2370-1, keys: diode anode at the moving contact, 12 note lines, octave lines for top and bottom contact
note={k:[] for k in range(12)}; up={k:[] for k in range(4)}; dn={k:[] for k in range(4)}
for i in range(37):
    L.append(f'D{i+1}.2 S{i+1}.2'); note[i%12].append(f'D{i+1}.1'); up[i//12].append(f'S{i+1}.1'); dn[i//12].append(f'S{i+1}.3')
dec=['IC8.13','IC8.12','IC8.11','IC8.10','IC8.9','IC8.3','IC8.4','IC8.5','IC7.13','IC7.12','IC7.11','IC7.10']   # C ... B, as written at IC7 and IC8
for k in range(12): L.append(' '.join(note[k]+[dec[k]]))
for k,(d,u) in enumerate(zip(('IC6.13','IC5.1','IC5.3','IC5.5'),('IC6.5','IC6.3','IC6.1','IC6.9'))): L+= [' '.join(dn[k]+[d]),' '.join(up[k]+[u])]
# --- B2370-2a
L+='''IC6.12 IC9.1
IC5.2 IC9.2
IC5.4 IC9.3
IC5.6 IC9.4
IC5.12 IC9.5
IC5.10 IC9.6
IC5.8 IC9.7
IC6.6 IC10.1
IC6.4 IC10.2
IC6.2 IC10.3
IC6.8 IC10.4
IC6.10 IC10.5
IC3.11 IC10.6
IC4.3 IC7.2
IC9.11 IC10.11 IC12.8 IC12.14 IC40.11
IC9.12 IC10.12 IC12.12 IC11.14 IC40.13
IC9.13 IC10.13 IC11.12 IC41.1
IC11.9 IC7.15 IC8.15 IC18.1 IC40.1
IC11.8 IC7.14 IC8.14 IC12.1 IC18.3 IC40.3
IC12.11 IC7.1 IC8.1 IC40.5
IC12.9 IC8.2 IC4.1 IC4.2 IC40.9
IC11.11 IC13.1 IC18.5
IC13.4 IC18.13
IC13.11 IC18.9
IC13.9 IC18.11
IC13.6 C6
C6 R7 R8 IC4.4 IC4.5
IC4.6 IC11.2 IC11.3 IC12.6 IC12.7 IC17.1
IC18.2 R11
R11 J508
IC18.4 R12
R12 J506
IC18.6 R13
R13 J505
IC18.12 R14
R14 J502
IC18.8 R15
R15 J507
IC18.10 R16
R16 J503
C2 R3 IC2.7
R4 IC2.6 C3
IC2.8 C3 IC3.2 IC3.4
IC1.6 R2
R2 R1 IC1.1 IC1.2
R1 C1
IC1.3 IC1.13
IC1.8 IC1.12
IC1.11 IC1.10 IC1.4 IC1.5 C1 C2 IC11.1 IC3.9 IC3.10 IC15.11 IC16.11
IC2.13 IC1.9
IC2.12 J504
IC9.15 IC3.1 IC4.10 R10 IC15.15 IC107.13 IC307.13 IC507.13
R10 J511
IC3.3 IC4.12 IC17.4 IC17.10
IC15.13 IC4.13 IC3.5
IC3.6 IC4.9
IC4.8 IC2.10
IC4.11 IC2.9 C5
C5 R6 IC2.5
R5 C4 IC2.4
IC2.14 R9
R9 J501
IC17.6 IC17.11
IC17.5 IC17.12
IC10.14 IC15.10
IC15.7 IC15.6 IC14.4
IC15.4 IC15.3 IC14.3
IC15.1 IC16.10 IC14.2
IC16.7 IC16.6 IC14.1
IC16.4 IC16.3 IC14.13
IC16.1 IC16.15 IC14.12
IC16.13 IC14.11
IC14.9 R19 IC106.1 IC113.1 IC313.1 IC513.1
IC14.7 R18 IC106.3 IC113.3 IC313.3 IC513.3
IC14.6 R17 IC106.5 IC113.5 IC313.5 IC513.5
R19 J512
R18 J513
R17 J514
IC15.12 IC16.12 D40.1'''.split('\n')
# --- B2370-3a, common part. The transfer pulse goes to C4 and IC2.11 on the other side
L+='''IC2.3 IC2.11 C4 IC101.1 IC102.2 IC102.3 IC103.2 IC103.3 IC106.2 IC114.13 IC116.4 IC116.5 IC118.12
IC3.8 IC102.1 IC109.1 IC309.1 IC509.1
IC17.9 IC114.9 IC114.10
IC114.8 R134 D101.2
D101.1 Q101.3 J107
IC101.2 R136
R136 R135 Q101.2
IC102.11 IC103.1
IC103.11 IC103.14
IC103.12 C102
C102 R137 R138 IC114.1 IC114.2
IC114.3 IC114.12
IC114.11 IC101.5 IC101.3
IC101.6 R139 Q102.3
IC123.6 R105 R139 Q102.1
Q102.2 R140
R140 C103 IC115.3
IC115.2 R141 R142 R144
IC115.6 R143
R143 R144 J108
IC101.4 R145 Q103.3
IC122.6 R101 R145 Q103.1 R165 Q105.1 R365 Q107.1 R565 Q109.1
Q103.2 R146
R146 C104 IC104.3
IC104.2 R148 R149 R150
IC104.6 R147
R147 R150 J109
IC106.14 R151
IC106.12 R152
IC106.11 R153
R151 R152 R153 R154 R158 IC105.2
R155 R156 IC105.3
IC105.6 D102.2
D102.1 R157 R158 J110
IC116.6 IC117.9 IC117.1 IC117.5 IC117.13
IC118.9 IC117.10 R123 IC116.2
IC118.6 IC117.2 R122 IC116.9 IC116.10
IC118.4 IC117.4 R121 IC116.12 IC116.13
IC118.2 IC117.12 R120
R120 D121.1
R121 D122.1
R122 D123.1
R123 D124.1
IC116.11 IC119.1 SW101.4
IC116.8 IC119.2 SW101.2
IC119.3 IC116.1
IC116.3 IC118.10 SW101.1
R104 R103 IC122.3 IC123.3
IC122.2 R101 R102 R107 R108 R109 R110 R111 R113 R115 R117 R119
IC123.2 R105 R106 R112 R114 R116 R118
R107 Q112.1
R108 Q113.1
R109 Q114.1
R110 Q115.1
R111 Q116.1
R112 R113 Q117.1
R114 R115 Q118.1
R116 R117 Q119.1
R118 R119 Q120.1
IC119.11 Q112.2
IC119.8 Q113.2
IC119.6 Q114.2
IC120.8 Q115.2
IC120.6 Q116.2
IC121.11 Q117.2
IC121.8 Q118.2
IC121.6 Q119.2
IC121.3 Q120.2
IC41.2 IC119.13 IC119.9 IC119.10 IC120.9 IC120.12
IC40.12 IC119.5 IC120.10 IC120.13
IC40.10 IC119.12 IC119.4 IC120.5
IC120.11 IC120.1 IC120.2
IC120.3 IC120.4
IC40.8 IC121.12 IC121.13 IC121.10
IC40.6 IC121.9
IC40.4 IC121.4 IC121.5
IC40.2 IC121.1 IC121.2
IC124.6 R125 R168 R368 R568
IC124.2 R125 R126 R127 R129.1 R131.1 R133
IC124.3 R124 R129.3
R129.2 R128
R128 J104
R130.2 R133
R131.2 R132
R132 C101
C101 J105'''.split('\n')
# --- the three voices: IC7 to IC13, Q4 and Q5, D3 and D4, R59 to R77, C5 and C6
for o,qp,qs,st,(a,b,c) in((0,104,105,'IC117.8',(111,112,113)),(200,106,107,'IC117.3',(114,115,116)),(400,108,109,'IC117.6',(117,118,119))):
    f=lambda s:s.format(**{f'{x}{n}':f'{x.upper()}{100+o+n}' if x!='i' else f'IC{100+o+n}' for x in 'rcdi' for n in range(1,78)},qp=f'Q{qp}',qs=f'Q{qs}',st=st,ja=a,jb=b,jc=c)
    L+=f('''{st} {i7}.1 {i7}.4 {i8}.1 {i9}.2 {i9}.3 {i10}.2 {i10}.3 {i13}.2
{i9}.11 {i10}.1
{i10}.11 {i10}.14
{i10}.12 {c5}
{c5} {r62} {r63} {i8}.3
{i8}.4 {r64} {i7}.2
{i7}.3 {i7}.12 {i8}.13
{i7}.11 {i7}.10
{i7}.6 {i7}.9
{i7}.8 {i7}.5 {r61} {d3}.2
{d3}.1 {qp}.3 J{ja}
{i8}.2 {r60}
{r60} {r59} {qp}.2
{i8}.12 {r65} {qs}.3
{qs}.2 {r66}
{r66} {c6} {i11}.3
{i11}.2 {r68} {r69}
{i11}.6 {r67}
{r67} {r69} J{jb}
{i13}.14 {r70}
{i13}.12 {r71}
{i13}.11 {r72}
{r70} {r71} {r72} {r73} {r76} {i12}.2
{r74} {r75} {i12}.3
{i12}.6 {d4}.2
{d4}.1 {r76} {r77} J{jc}''').split('\n')
# --- B2370-4: five-input gates; inputs in the order the pins cross the six lines
G=[('801','8','9 10 11 12 13'),('801','6','5 4 3 2 1'),('802','8','9 10 11 12 13'),('802','6','5 4 3 2 1'),('803','8','9 10 11 12 13'),('803','6','5 4 3 2 1')]
INV=['5 6','9 8','3 4','1 2','11 10','13 12']; o_={1:2,3:4,5:6,9:8,11:10,13:12}
DRV=[('805',13,1,None),('805',11,5,9),('806',5,3,1),('806',9,13,11),('807',5,3,1),('807',11,13,9)]
sig=[[f'IC{g[0]}.{g[1]}',f'Q{801+k}.3'] for k,g in enumerate(G)]
for k,g in enumerate(G):
    for p,m in zip(g[2].split(),[m for m in range(6) if m!=k]): sig[m].append(f'IC{g[0]}.{p}')
ref75=['IC808.6','R857','R860','IC810.3']; summ=['IC809.2','R858','R859']; allp=['J807']; sw=['R867']; fixo={}
for k in range(6):
    r=lambda n:f'R{800+8*k+n}'; c=lambda n:f'C{800+3*k+n}'; a,b=INV[k].split(); ic,l,p,x=DRV[k]
    L+=[' '.join(sig[k]+[f'IC804.{a}']),' '.join([f'IC804.{b}',f'IC{ic}.{l}',f'IC{ic}.{p}']+([f'IC{ic}.{x}'] if x else [])),
        f'IC{ic}.{o_[l]} {r(3)}',f'{r(3)} LA{801+k}.2',f'IC{ic}.{o_[p]} {r(1)}.3',f'{r(1)}.2 {r(2)}',
        f'SW{801+k}.2 {r(5)} {c(1)} {c(2)}',f'{r(5)} {c(1)} {r(6)} D{801+2*k}.2 D{802+2*k}.2',f'D{801+2*k}.1 J{801+k}',
        f'{r(6)} {r(7)} {c(3)}',f'{c(3)} {r(8)} Q{801+k}.2']
    ref75.append(f'{r(1)}.1'); summ.append(r(2)); allp.append(f'D{802+2*k}.1'); sw.append(f'SW{801+k}.1'); fixo[k]=x and f'IC{ic}.{o_[x]}'
L+=[' '.join(x) for x in(ref75,summ,allp,sw)]
L+=[f'{fixo[1]} R849',f'R849 {fixo[2]} R850',f'{fixo[3]} R851','R850 R851 R852',f'R852 {fixo[4]} R853',f'R853 {fixo[5]} R854']
L+='''R854 R862 R863 IC810.2
IC810.6 D814.2
D814.1 R863 R864 J809
R855 R856 IC808.3
IC808.2 R857
R860 IC809.3
IC809.6 D813.2
D813.1 R859 R861 J808
R865 R866 Q807.2
Q807.1 R867
PC801.2 R868.2
R868.1 R869 IC811.2
R870 IC811.3
IC811.6 R869 D815.2
D815.1 R871 J810
D816.1 LA807.1'''.split('\n')
# --- supplies
j=lambda f,s:' '.join(f.format(i) for i in s)
D14=[1,3,4,5,6,13,17,18,40,41,101,107,108,114,116,117,118,119,120,121,307,308,507,508,*range(801,808)]
D93=[11,12,102,103,109,110,309,310,509,510]; D16=[7,8,9,10,14]; D35=[106,113,313,513]
OA=[104,105,111,112,115,122,123,124,311,312,511,512]; OB=[808,809,810,811]
L.append('J903 IC2.1 D121.2 D122.2 D123.2 D124.2 D816.2 IC17.2 IC15.16 IC16.16 R7 R138 R163 R164 R363 R364 R563 R564 '+' '.join((j('IC{}.14',D14),j('IC{}.5',D93),j('IC{}.16',D16),j('IC{0}.4 IC{0}.6',D35))))
L.append('J902 Q101.1 Q104.1 Q106.1 Q108.1 R102 R104 R106 R134 R135 R142 R149 R154 R155 '+' '.join(j('R{}',[o+n for n in(159,161,173,174)]) for o in(0,200,400))+' R856 R858 R862 R865 '+j('IC{}.7',OB))
L.append('J901 Q807.3 R866 '+j('LA{}.1',range(801,807))+' '+j('IC{}.7',OA))
L.append('D41.1 R157 R177 R377 R577 '+j('IC{}.4',OA))
L.append('J905 D40.2 D41.2 PC801.1 R127 R130.1 R861 R864 '+j('IC{}.4',OB))
L.append(' '.join(['J904 IC2.2 IC9.10 IC10.10 IC14.5 IC17.3 IC118.1 SW101.3 LA807.2 R3 R4 R5 R6 R8 C103 C104 R103 R124 R126 R130.3 R131.3 R137 R141 R148 R156 R855 R870 R871',
 j('Q{}.3',range(112,121)),j('Q{0}.1',range(801,807)),j('R{}',[800+8*k+n for k in range(6) for n in(7,8)]),j('C{}',[802+3*k for k in range(6)]),
 ' '.join(j('R{}',[o+162,o+175])+f' C{o+106}' for o in(0,200,400)),' '.join(j(f'IC{i}.{{}}',(2,5,8,9,14)) for i in(15,16)),
 j('IC{}.7',D14),j('IC{0}.10',D93+D35),j('IC{0}.6 IC{0}.7',(103,110,310,510)),j('IC{}.8',D16)]))
E='\n'.join(L)
