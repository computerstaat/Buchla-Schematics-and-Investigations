import sys,os; sys.path.insert(0,os.environ.get('KISCH',os.path.dirname(os.path.abspath(__file__))))
from kisch import *
unsure({
 'R103 R104': '1 ohm in one place, 2.2 ohm in another. 2.2 is used.',
 'IC1 IC2 IC3': 'Supply pins are not on the drawing. The usual ones are used.',
 'C5 C205 C405': 'No value on the schematic. Taken from the layout.',
 'R26 R226 R426': 'No value on the schematic. Taken from the layout.',
})
P='buchla-230A'; OUT=sys.argv[1]; os.makedirs(OUT,exist_ok=True); rid=str(uuid.uuid5(NS,P)); sid={c:str(uuid.uuid5(NS,P+str(c))) for c in(1,2,3)}
CM=['Buchla drawing B2300A, 10/4/74','Scan via fluxmonkey.com']; Q='Buchla200:RC4136'
def channel(c):
    s=Sheet(P,f'/{rid}/{sid[c]}','"A3"',f'Buchla 230A Triple Envelope Follower: channel {c}',CM,'2026-12-24'); b=200*(c-1)
    n=lambda r:re.sub(r'\d+',lambda m:str(int(m[0])+b),r); U=lambda k:(lambda r,v,p,q,**kw:s.two(k,n(r),v,p,q,**kw)); R,C,CP,D=U('R'),U('C'),U('CP'),U('D'); W=s.w; g=lambda x,y,r=0:s.pwr('GND',x,y,r); N=lambda x,y:s.pwr('GNDPWR',x,y)
    J=lambda k:f'J{k+3*(c-1)}'; UN='not numbered on the original'; F=lambda t,x,y:s.glabel(t,x,y,90 if t[0]=='+' and y>100 else 270 if y>100 else 180,'passive')
    for t,x,y in(('A  INPUT AND ZERO TRIM',14,24),('B  PEAK DETECTOR, CURVED FEEDBACK',62,24),('C  BUFFER',112,24),('D  THRESHOLD',176,20),('E  TRIGGER',222,40),('F  PULSE AND LAMP OUTPUT',262,40),('G  IC SUPPLY',50,144)): s.text(t,x,y,1.7,True)
    s.jack(J(1),'AUDIO IN',20,40); W((20,40),(32,40),(32,45)); s.pot(n('R101'),'50k SENS',32,48,'R',UN+'; audio taper'); g(32,51); CP('C1','1uF',(35,48),(50,48)); W((50,48),(70,48))
    R('R4','33k',(54,48),(54,60)); W((54,60),(54,69)); s.pot(n('R3'),'5k ZERO',54,72,'L'); g(54,75); R('R1','22M',(38,64),(54,64)); F('-15F',38,64); R('R2','10M',(36,72),(51,72)); F('+15F',36,72)
    s.op(Q,f'IC{c}','4136',76,50,inv=False,unit=1); W((70,52),(66,52)); W((66,30),(66,82)); R('R5','33k',(66,82),(66,94)); g(66,94)
    W((82,50),(86,50),(86,84)); D('D1','1N457',(66,63),(86,63)); R('R6','10M',(66,70),(96,70),off=-6); s.two('Z',n('D3'),'1N5228B',(66,78),(96,78),off=-6); W((96,70),(96,90)); R('R7','15k',(96,90),(96,102)); g(96,102)
    D('D2','1N457',(86,50),(98,50)); W((98,50),(114,50)); CP('C3','4.7uF',(102,50),(102,62),left=True); g(102,62)
    R('R8','10k',(86,84),(86,96)); W((86,96),(86,120),(91,120)); p=s.pot(n('R102'),'1M DECAY',94,120,'L',UN+'; log taper'); W((94,117),(94,114),(108,114),(108,50)); s.nc(p['3'])
    s.op(Q,f'IC{c}','4136',120,52,inv=False,unit=2); W((114,54),(112,54),(112,66)); R('R9','68k',(112,66),(112,78)); g(112,78); R('R11','33k',(112,66),(136,66))
    W((126,52),(136,52)); W((130,52),(130,30)); C('C2','100pF',(66,30),(130,30)); R('R12','220',(136,52),(136,64)); W((136,64),(136,100)); R('R10','68k',(96,88),(136,88),off=8); W((136,100),(150,100)); s.jack(J(2),'C.V. OUT',150,100,'R')
    s.place('Switch:SW_SPDT',n('S1'),'DC / AC',146,86,rp=(146,81,'c'),vp=(146,92,'c'),note='pulse coupling; '+UN); W((142,86),(136,86)); W((150,84),(154,84)); R('R13','150k',(154,84),(168,84)); W((168,84),(172,84)); W((150,88),(152,88),(152,94)); CP('C4','1uF',(152,94),(168,94)); W((168,94),(172,94),(172,50))
    R('R14','4.7k',(172,50),(186,50)); W((186,50),(196,50)); s.op(Q,f'IC{c}','4136',202,52,unit=3); W((196,54),(192,54),(192,66)); R('R15','330k',(178,62),(192,62)); F('+15F',178,62); R('R16','33k',(192,66),(192,78)); g(192,78)
    W((190,50),(190,28)); C('C5','.05uF',(190,28),(212,28),note='value from the layout drawing 2301A'); R('R17','33k',(190,38),(212,38)); W((212,28),(212,52),(208,52)); R('R18','33k',(212,52),(226,52)); W((226,52),(232,52))
    s.op(Q,f'IC{c}','4136',238,54,unit=4); W((232,56),(228,56),(228,76)); R('R20','4.7M',(228,69),(254,69)); W((254,54),(254,76)); C('C6','.05uF',(228,76),(240,76)); R('R21','330k',(240,76),(254,76)); R('R19','33k',(228,76),(228,88)); g(228,88); W((244,54),(274,54))
    R('R23','10k',(264,54),(264,72)); R('R22','1k',(274,54),(274,62)); C('C7','.05uF',(274,62),(274,72)); W((264,72),(280,72)); D('D4','1N457',(280,72),(292,72)); W((292,72),(302,72)); s.jack(J(3),'PULSE OUT',302,72,'R'); R('R27','100k',(296,72),(296,84)); g(296,84)
    R('R24','6.8k',(264,72),(264,88)); W((264,88),(264,92),(256,92)); R('R25','4.7k',(264,92),(264,104)); N(264,104); s.place('Device:Q_NPN_EBC',n('Q1'),'2N3566',252,92,mirror='y',rp=(254,97,'left'),vp=(254,99,'left')); W((250,96),(250,104)); N(250,104); W((250,88),(244,88),(244,112)); R('R26','1k',(232,112),(244,112),note='only on the layout drawing 2301A'); s.two('LED',n('D101'),'LED',(218,112),(230,112),note=UN); W((230,112),(232,112)); s.pwr('+12V',218,112)
    F('+15F',62,162); F('-15F',62,186)
    p=s.place(Q,f'IC{c}','4136',64,174,unit=5,rp=(66,173,'left'),vp=(66,175,'left')); W((62,162),p['11']); W((62,186),p['7'])
    s.write(f'{OUT}/channel_{c}.kicad_sch')
for c in(1,2,3): channel(c)
s=Sheet(P,'/'+rid,'"A4"','Buchla 230A Triple Envelope Follower',CM,'2026-12-24'); s.uuid=rid
s.text('THREE IDENTICAL CHANNELS',16,18,2,True)
for c in(1,2,3): s.subsheet(f'Channel {c}',f'channel_{c}.kicad_sch',16+66*(c-1),26,54,18,sid[c],c+1)
UN='value from the layout drawing 2301A'; s.text('SUPPLY FILTERS (once per module)',16,58,1.7,True)
s.pwr('+15V',20,68); s.two('R','R103','2.2',(20,68),(34,68),note=UN); s.w((34,68),(62,68)); s.two('CP','C101','4.7uF',(40,68),(40,80)); s.pwr('GND',40,80); s.glabel('+15F',62,68,0,'passive')
s.pwr('-15V',100,68); s.two('R','R104','2.2',(100,68),(114,68),note=UN); s.w((114,68),(142,68)); s.two('CP','C102','4.7uF',(120,80),(120,68)); s.pwr('GND',120,80); s.glabel('-15F',142,68,0,'passive')
s.text('''NOTES
Original part numbers in channel 1. Channel 2 adds 200 to them, channel 3 adds 400. The 4136s are IC1, IC2, IC3.
R101 to R104, C101, C102, D101, S and J are not numbered on the original (panel parts, supply filters).
C5 (.05) and R26 (1k in series with the LED) come from the layout drawing 2301A. The schematic B2300A leaves them out.
Supply filters: B2300A says 1 ohm, the layout says 2.2 ohm 1/2 W, which is used here.
GND is "Q" (quiet 0 V) and "0". GNDPWR is the circled "N" (noisy 0 V), kept apart as on the original.
The 4136 supply pins 11 and 7 are inferred.''',16,104,1.6)
s.write(f'{OUT}/{P}.kicad_sch'); project(OUT,P,'',[[rid,""]]+[[sid[c],f"Channel {c}"] for c in(1,2,3)])
