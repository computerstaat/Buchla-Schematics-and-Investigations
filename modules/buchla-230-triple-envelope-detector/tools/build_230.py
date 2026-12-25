import sys,os; sys.path.insert(0,os.environ.get('KISCH',os.path.dirname(os.path.abspath(__file__))))
from kisch import *
unsure({
 'IC1 IC2 IC3': '±15 V supply and the pins of the zero trim are not on the drawing.',
 'R2 R102 R202': 'The older layout shows 47k.',
 'R19 R119 R219': 'The older layout shows 47k.',
})
P='buchla-230'; OUT=sys.argv[1]; os.makedirs(OUT,exist_ok=True); rid=str(uuid.uuid5(NS,P)); sid={c:str(uuid.uuid5(NS,P+str(c))) for c in(1,2,3)}
CM=['Buchla drawing B2300, 9-15-70, revised 4/71','Scan via fluxmonkey.com (courtesy of Grant Richter)']; A='Buchla200:uA741N'
def channel(c):
    s=Sheet(P,f'/{rid}/{sid[c]}','"A3"',f'Buchla 230 Triple Envelope Detector (1970): channel {c}',CM,'2026-12-24'); b=100*(c-1)
    n=lambda r:re.sub(r'\d+',lambda m:str(int(m[0])+b),r); U=lambda k:(lambda r,v,p,q,**kw:s.two(k,n(r),v,p,q,**kw)); R,C,D=U('R'),U('C'),U('D'); W=s.w; g=lambda x,y,r=0:s.pwr('GND',x,y,r); N=lambda x,y:s.pwr('GNDPWR',x,y); J=lambda k:f'J{k+3*(c-1)}'; V=lambda x,y:s.pwr('+24V',x,y)
    for t,x,y in(('A  INPUT',14,24),('B  PEAK DETECTOR',66,24),('C  OUTPUT BUFFER',112,24),('D  PULSE AND LAMP',212,24),('E  CURVE SELECT',66,136),('F  IC SUPPLY (inferred)',240,98)): s.text(t,x,y,1.7,True)
    s.jack(J(1),'SIG IN',20,36); W((20,36),(32,36),(32,41)); s.pot(n('R1'),'50k SENS',32,44,'R','log taper'); g(32,47); C('C1','.47uF',(35,44),(50,44)); R('R2','15k',(50,44),(50,58)); N(50,58); R('R3','2.2k',(50,44),(62,44)); W((62,44),(68,44))
    s.place(A,f'IC{c}','741',74,46,unit=1,rp=(74,39,'left'),vp=(74,41,'left')); W((68,48),(64,48)); W((64,30),(64,78)); C('C2','910pF',(64,30),(80,30)); s.label('X',80,30); R('R4','15k',(64,78),(64,90),left=True); N(68,90); W((64,90),(68,90))
    W((74,50),(74,54),(72,54),(72,58)); W((76,50),(76,54),(78,54),(78,58)); s.place('Device:R_Potentiometer_US',n('R23'),'20k ZERO',75,58,rot=270,rp=(84,63,'c'),vp=(84,65,'c')); s.pwr('-15V',75,61,180)
    W((80,46),(88,46),(88,78)); D('D1','1N457',(64,74),(88,74)); D('D2','1N457',(88,46),(100,46)); R('R8','100',(100,46),(114,46)); W((114,46),(116,46)); R('R5','10k',(88,78),(88,90)); W((88,90),(88,94),(97,94)); s.place('Device:R_Potentiometer_US',n('R6'),'1M DECAY',100,94,rot=90,rp=(94,97,'left'),vp=(94,99,'left'),note='log taper'); W((103,94),(116,94),(116,46)); W((100,91),(100,88),(108,88),(108,94))
    W((116,62),(122,62)); C('C3','4.7uF',(122,62),(122,74)); N(122,74); R('R9','1k',(116,46),(130,46)); W((130,46),(132,46)); s.place('Device:Q_NPN_EBC',n('Q1'),'2N3565',136,46,rp=(140,45,'left'),vp=(140,47,'left'))
    V(138,18); R('R11','470k',(138,18),(138,30)); W((138,30),(138,42)); W((138,36),(146,36)); s.place('Device:Q_PNP_EBC',n('Q2'),'2N4248',150,36,mirror='x',rp=(154,35,'left'),vp=(154,37,'left')); V(152,18); R('R13','2.2k',(152,18),(152,30)); W((152,30),(152,32))
    W((138,50),(138,58)); R('R10','47k',(138,58),(138,70)); N(138,70); R('R12','6.8k',(138,56),(152,56)); W((152,40),(152,56)); W((152,50),(176,50)); s.label('X',156,50); R('R14','220',(166,50),(166,62),left=True); W((166,62),(166,130)); s.jack(J(2),'C.V. OUT',166,130,'B')
    R('R17','100k',(176,50),(176,62),left=True); W((176,62),(176,70)); W((176,66),(186,66)); R('R16','220k',(176,70),(176,82)); s.pwr('-15V',176,82,180); s.place('Device:Q_NPN_EBC',n('Q3'),'2N3565',190,66,rp=(194,65,'left'),vp=(194,67,'left')); W((192,70),(192,76)); N(192,76)
    V(192,20); R('R20','22k',(192,20),(192,34)); W((192,34),(192,44)); R('R19','22k',(192,44),(192,52)); W((192,52),(192,62)); W((192,42),(200,42)); s.place('Device:Q_PNP_EBC',n('Q4'),'2N4248',204,42,mirror='x',rp=(208,41,'left'),vp=(208,43,'left')); V(206,20); W((206,20),(206,38)); W((206,46),(206,60)); W((180,66),(180,56)); R('R18','1M',(180,56),(206,56),off=-7)
    R('R22','100',(206,60),(206,72)); s.two('LAMP',n('LA1'),'PULSE LAMP',(206,72),(206,86),note='not numbered on the original'); N(206,86); W((206,56),(236,56)); R('R21','15k',(222,56),(222,68)); C('C4','.01uF',(236,56),(236,68)); W((222,68),(244,68)); R('R25','6.8k',(222,68),(222,82)); N(222,82); D('D4','1N457',(244,68),(256,68)); s.jack(J(3),'PULSE OUT',256,68,'R')
    W((64,78),(60,78),(60,124)); R('R26','22M',(60,106),(166,106)); R('R24','33k',(150,118),(166,118)); W((138,118),(150,118)); R('R15','6.8k',(144,118),(144,130)); g(144,130); s.place('Switch:SW_SPDT',n('S1'),'EXP / LIN',134,118,mirror='y',rp=(134,113,'c'),vp=(134,125,'c'),note='not numbered on the original')
    s.two('Z',n('D3'),'1N5228B',(104,116),(126,116)); W((126,116),(130,116)); W((130,120),(126,120),(126,126)); R('R7','150k',(104,126),(126,126)); W((104,116),(104,126)); W((104,120),(60,120)); W((60,120),(60,124)); 
    p=s.place(A,f'IC{c}','741',250,116,unit=2,rp=(252,115,'left'),vp=(252,117,'left')); s.pwr('+15V',*p['7']); s.pwr('-15V',*p['4'],180)
    s.wires=[w for w in s.wires if w!=((60,120),(60,124))]; s.wires=[((60,78),(60,120)) if w==((60,78),(60,124)) else w for w in s.wires]
    s.write(f'{OUT}/channel_{c}.kicad_sch')
for c in(1,2,3): channel(c)
s=Sheet(P,'/'+rid,'"A4"','Buchla 230 Triple Envelope Detector (1970)',CM,'2026-12-24'); s.uuid=rid
s.text('THREE IDENTICAL CHANNELS',16,18,2,True)
for c in(1,2,3): s.subsheet(f'Channel {c}',f'channel_{c}.kicad_sch',16+66*(c-1),26,54,18,sid[c],c+1)
s.text('''NOTES
This is the first version. The original says "replaced 1974 by A version": see the 230A project.
Original part numbers in channel 1, values as revised 4/71. Channel 2 adds 100 to them, channel 3 adds 200.
S, J and LA numbers are added. X is one net: Q2's collector, before R14.
GNDPWR is the circled "N" (noisy 0 V) and GND is "0V", kept apart as on the original.
The 741 supply pins (+15 V and -15 V) are inferred.
The original notes that IC1's null trim often "fails", leaving some output with no input.''',16,82,1.6)
s.write(f'{OUT}/{P}.kicad_sch'); project(OUT,P,'',[[rid,""]]+[[sid[c],f"Channel {c}"] for c in(1,2,3)])
