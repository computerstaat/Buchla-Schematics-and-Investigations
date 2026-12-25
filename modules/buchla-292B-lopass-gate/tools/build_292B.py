import sys,os; sys.path.insert(0,os.environ.get('KISCH',os.path.dirname(os.path.abspath(__file__))))
from kisch import *
unsure({
 'C101 C102 C103 C104': 'Marked C6 on the drawing, a number used twice. Renamed.',
 'VT1 VT2 VT3 VT4 VT5 VT6 VT7 VT8': 'Vactrol resistance and speed are assumed in the simulation.',
 'IC1 IC2 IC3 IC4 IC5 IC6 IC7 IC8 IC9 IC10 IC11 IC12 IC13': 'Supply and output pins are not on the drawing. The usual ones are used.',
})
P='buchla-292B'; OUT=sys.argv[1]; os.makedirs(OUT,exist_ok=True); rid=str(uuid.uuid5(NS,P)); UN='not numbered on the original'
SH=[(f'Stage {c}',f'stage{c}') for c in(1,2,3,4)]+[('Sum output and supply','sum')]; sid={f:str(uuid.uuid5(NS,P+f)) for _,f in SH}
CM=['Buchla drawing B2920B, 10/12/70, revised 5/71 and 7-76','Scan via fluxmonkey.com']; A,OP='Buchla200:uA741','Buchla200:OPTO'
def new(f,t):
    global s,W,V,G,R,C,CP,Z; s=Sheet(P,f'/{rid}/{sid[f]}','"A3"',f'Buchla 292B Quad Lopass Gate: {t}',CM,'2026-12-24'); W=s.w; V=s.pwr; G=lambda t,x,y,a=0:s.glabel(t,x,y,a,'passive'); R,C,CP,Z=[(lambda r,v,p,q,_k=k,**kw:s.two(_k,r,v,p,q,**kw)) for k in('R','C','CP','Z')]
def quiet(x,y): V('GND',x,y); s.text('(Q)',x+3,y+1,1.2)
def noisy(x,y): V('GND',x,y); s.text('(N)',x+3,y+1,1.2)
def stage(c):
    k=c-1; r=lambda n:f'R{n+20*k}'; q=lambda n:f'C{n+5*k}'; ic=lambda n:f'IC{n+3*k}'; vt=lambda n:f'VT{n+2*k}'
    new(f'stage{c}',f'stage {c}'); s.text('A  CONTROL VOLTAGE TO LED CURRENT',14,18,1.7,True); s.text('B  AUDIO INPUT',14,100,1.7,True); s.text('C  FILTER / GATE',160,60,1.7,True); s.text('D  OUTPUT',240,60,1.7,True); s.text(f'E  MODE SWITCH S{c} (one switch, two poles)',76,184,1.7,True)
    s.jack(f'J{c}1','CV IN',18,36); W((18,36),(24,36)); R(r(2),'62k',(24,36),(38,36)); W((38,36),(46,36),(46,60)); s.pot(r(1),'10k',28,60,'R'); V('+15V',28,57); V('GND',28,63); W((31,60),(32,60)); R(r(3),'62k',(32,60),(46,60)); W((46,60),(62,60)); s.op(A,ic(1),'741',68,62,inv=True)
    W((54,60),(54,32),(66,32)); C(f'C{110+c}','910pF',(66,32),(80,32),note='added 7-76, '+UN); W((80,32),(84,32),(84,62)); W((54,44),(66,44)); R(r(4),'15k',(66,44),(80,44)); W((80,44),(150,44),(150,62),(144,62)); W((74,62),(88,62)); R(r(13),'1k',(88,62),(102,62)); W((102,62),(104,62))
    CP(q(1),'1uF',(100,28),(100,42)); Z(f'D{c}','1N5228B',(114,42),(114,28)); R(r(5),'4.7k',(130,28),(130,42)); W((100,28),(100,24),(142,24),(142,28)); noisy(142,28)
    for x in(114,130): W((x,28),(x,24))
    for x in(100,114,130): W((x,42),(x,44))
    W((62,64),(58,64),(58,68)); R(r(7),'10k',(58,68),(58,82)); quiet(58,82); W((58,66),(46,66),(46,68)); R(r(6),'1M',(46,68),(46,82),left=True,note='10M on the original, changed to 1M in 7-76'); V('+15V',46,82,180)
    for i,x in((1,112),(2,136)): s.place(OP,vt(i),'VTL2C3',x,66,rot=180,rp=(x,76,'c'),vp=(x,78,'c'))
    W((120,62),(128,62)); W((120,70),(128,70))
    s.jack(f'J{c}2','AUDIO IN',18,110); W((18,110),(24,110)); R(r(8),'15k',(24,110),(38,110)); W((38,110),(54,110)); C(q(2),'.47uF',(54,110),(68,110)); W((68,110),(82,110)); W((46,110),(46,114)); R(r(9),'12k',(46,114),(46,128)); W((46,128),(46,158),(56,158)); W((74,110),(74,114)); R(r(10),'47k',(74,114),(74,128),left=True); quiet(74,128)
    s.op(A,ic(2),'N5556V',88,112,inv=False); W((82,114),(80,114),(80,124),(82,124)); R(r(11),'33k',(82,124),(96,124)); W((96,124),(98,124),(98,70),(104,70)); W((94,112),(98,112)); W((80,124),(80,128)); R(r(12),'68k',(80,128),(80,142)); quiet(80,142)
    W((124,70),(124,90)); C(f'C{100+c}','220pF',(124,90),(124,104),left=True,note='labelled C6 on the original, a number that stage 2 also uses'); quiet(124,104); W((124,86),(130,86)); C(q(3),'.0047uF',(130,86),(144,86)); W((144,86),(148,86),(148,150),(176,150))
    W((144,70),(204,70)); W((160,70),(160,74)); R(r(14),'15k',(160,74),(160,88)); W((160,88),(160,172),(52,172),(52,162),(56,162)); W((172,70),(172,74)); C(q(4),'910pF',(172,74),(172,88)); quiet(172,88); W((184,70),(184,74)); R(r(15),'22M',(184,74),(184,88)); quiet(184,88)
    s.place('Device:Q_NJFET_SDG',f'Q{c}','ITE4339',208,70); W((210,66),(210,62)); V('+15V',210,62); W((210,74),(210,84)); R(r(16),'33k',(210,84),(210,98),left=True); V('-15V',210,98,180); W((210,78),(216,78)); C(q(5),'.47uF',(216,78),(230,78)); W((230,78),(244,78)); W((214,78),(214,148),(184,148))
    W((238,78),(238,84)); R(r(17),'47k',(238,84),(238,98),left=True); quiet(238,98); s.op(A,ic(3),'N5556V',250,80,inv=False); W((244,82),(244,96)); W((244,92),(248,92)); R(r(19),'68k',(248,92),(262,92)); W((262,92),(264,92),(264,80),(264,70)); R(r(18),'68k',(244,96),(244,110)); quiet(244,110); W((256,80),(268,80)); G(f'SUM {c}',264,70,90); R(r(20),'470',(268,80),(282,80)); s.jack(f'J{c}3','OUT',282,80,'R')
    s.place('Switch:SW_SPDT',f'S{c}1','FILTER / GATE',60,160,mirror='y',rp=(60,166,'c'),vp=(60,168,'c'),note=f'one pole of S{c}'); W((64,160),(70,160),(70,162)); quiet(70,162)
    p=s.place('Switch:SW_SPDT',f'S{c}2','FILTER / GATE',180,150,rp=(180,156,'c'),vp=(180,158,'c'),note=f'the other pole of S{c}'); s.nc(p['3'])
    for i in range(3):
        x=120+34*i; o=s.place(A,ic(i+1),'741' if i==0 else 'N5556V',x,202,unit=2,rp=(x+3,201,'left'),vp=(x+3,203,'left')); up=o['7'][1]<o['4'][1]
        if i==0: V('GND',*o['7'],180 if up else 0); V('-24V',*o['4'],180 if up else 0)
        else: V('+15V',*o['7'],0 if up else 180); V('-15V',*o['4'],180 if up else 0)
    s.write(f'{OUT}/stage{c}.kicad_sch')
for c in(1,2,3,4): stage(c)
new('sum','sum output and supply'); s.text('SUM OUTPUT',14,20,1.7,True); s.text('SUPPLY',14,104,1.7,True)
for i in range(4): y=34+12*i; G(f'SUM {i+1}',30,y,180); R(f'R{81+i}','33k',(30,y),(44,y)); W((44,y),(52,y))
W((52,34),(52,70)); W((52,34),(70,34)); W((60,34),(60,48),(74,48)); R('R85','22k',(70,34),(84,34)); W((84,34),(92,34),(92,50)); s.op(A,'IC13','N5556V',80,50,inv=True); W((86,50),(98,50)); R('R86','470',(98,50),(112,50)); s.jack('J51','ALL OUT',112,50,'R'); W((74,52),(70,52),(70,56)); R('R87','10k',(70,56),(70,70)); quiet(70,70)
o=s.place(A,'IC13','N5556V',150,50,unit=2,rp=(153,49,'left'),vp=(153,51,'left')); up=o['7'][1]<o['4'][1]; V('+15V',*o['7'],0 if up else 180); V('-15V',*o['4'],180 if up else 0)
for i,(j,l,y) in enumerate((('J52','+15V LINE',120),('J53','-15V LINE',164))): s.jack(j,l,24,y); W((24,y),(30,y)); R(f'R{101+i}','2.2 1/2W',(30,y),(44,y),note=UN); W((44,y),(214,y))
CP('C121','15uF 20V',(56,124),(56,138),note=UN); CP('C122','15uF 20V',(56,146),(56,160),note=UN); W((56,120),(56,124)); W((56,138),(56,146)); W((56,160),(56,164)); W((56,142),(48,142)); quiet(48,142)
C('C123','.01uF',(74,124),(74,138),note=UN); W((74,120),(74,124)); V('GND',74,138)
for i in range(9): x=88+14*i; W((x,120),(x,135)); C(f'C{124+i}','.01',(x,135),(x,149),note=UN+', one at each N5556V'); W((x,149),(x,164))
V('+15V',214,120); V('-15V',214,164,180)
s.jack('J54','-24V',24,190); W((24,190),(40,190)); V('-24V',40,190,180); s.jack('J55','0V',70,190); W((70,190),(80,190),(80,194)); V('GND',80,194)
s.write(f'{OUT}/sum.kicad_sch')
s=Sheet(P,'/'+rid,'"A4"','Buchla 292B Quad Lopass Gate',CM,'2026-12-24'); s.uuid=rid; s.text('ALL SHEETS',16,18,2,True)
for i,(t,f) in enumerate(SH): s.subsheet(t,f+'.kicad_sch',16+68*(i%3),26+28*(i//3),58,14,sid[f],i+2)
s.text('''NOTES
The original draws stage 1 and lists the numbers of the other three; those are used here: R +20, C +5, IC +3, VT +2, Q, D and S +1 per stage.
The 7-76 changes are included: 910 pF across IC1, R6 = 1M instead of 10M, and the supply bypass capacitors.
The 220 pF capacitor is labelled C6, a number the original also gives to stage 2. It is C101 to C104 here.
Parts without a number got one: C111 to C114 (910 pF), R101, R102, C121 to C132, all J.
Each switch is drawn as two poles: S1 is S11 and S12, and so on.
(Q) quiet and (N) noisy 0 V are one net, GND: keep them on separate wires that meet at the supply connector.
IC1, 4, 7 and 10 run from 0 V and -24 V, as on the original.''',16,96,1.6)
s.write(f'{OUT}/{P}.kicad_sch'); project(OUT,P,'',[[rid,""]]+[[sid[f],t] for t,f in SH])
