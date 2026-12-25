import sys,os; sys.path.insert(0,os.environ.get('KISCH',os.path.dirname(os.path.abspath(__file__))))
from kisch import *
unsure({
 'IC1': 'The drawing exchanges + and - of the first amplifier. Even corrected, this stage is odd.',
 'R34 R50': 'Lower end has no label. 0 V is assumed.',
 'R55 R56 R57': 'No value on the drawing. 10k is a guess.',
 'S112 S212 S312': 'Which position is which is inferred.',
 'C101 C201 C301': 'The drawing calls it C104, a number used twice. Renamed.',
 'R60 R61 R62 R63': 'No value on the drawing. Taken from band 1.',
})
P='buchla-276'; OUT=sys.argv[1]; os.makedirs(OUT,exist_ok=True); rid=str(uuid.uuid5(NS,P)); T='Buchla200:TL072'; UN='not numbered on the original'
SH=[('Input and lowpass filters','p1'),('Highpass filters and bands','p2'),('Envelope 1: 14 Hz band','p3'),('Envelope 2: 8 Hz band','p4'),('Envelope 3: 1 Hz band','p5')]; sid={f:str(uuid.uuid5(NS,P+f)) for _,f in SH}
CM=['Buchla drawings B2760 and B2760-2, 4/20/79','Scan via fluxmonkey.com']
def new(f,t):
    global s,W,V,G,R,C,CP,D,L; s=Sheet(P,f'/{rid}/{sid[f]}','"A3"',f'Buchla 276 EEG: {t}',CM,'2026-12-24'); W=s.w; V=s.pwr; G=lambda t,x,y,a=0:s.glabel(t,x,y,a,'passive'); R,C,CP,D,L=[(lambda r,v,p,q,_k=k,**kw:s.two(_k,r,v,p,q,**kw)) for k in('R','C','CP','D','LED')]
A=lambda ref,u,x,y,inv:s.op(T,ref,'TL062',x,y,inv=inv,unit=u)
head=lambda t,x,y=14:s.text(t,x,y,1.7,True)
def lp(x,y,name,ic,u,r,rv,gv,c,cv,out): # three pole lowpass; r and c are the first part numbers
    z=y+2; head(name,x+20,y-24); R(f'R{r}',rv,(x,z),(x+14,z)); W((x+14,z),(x+16,z)); W((x+16,z),(x+18,z)); R(f'R{r+1}',rv,(x+18,z),(x+32,z)); W((x+32,z),(x+34,z)); W((x+34,z),(x+36,z)); R(f'R{r+2}',rv,(x+36,z),(x+50,z)); W((x+50,z),(x+52,z)); W((x+52,z),(x+56,z)); A(ic,u,x+62,y,True)
    W((x+16,z),(x+16,z+4)); C(f'C{c}',cv[0],(x+16,z+4),(x+16,z+18)); V('GND',x+16,z+18); W((x+34,z),(x+34,z+14),(x+56,z+14)); C(f'C{c+2}',cv[2],(x+56,z+14),(x+70,z+14)); W((x+70,z+14),(x+72,z+14),(x+72,y)); W((x+52,z),(x+52,z+18)); C(f'C{c+1}',cv[1],(x+52,z+18),(x+52,z+32),left=True); V('GND',x+52,z+32)
    W((x+56,y-2),(x+54,y-2),(x+54,y-14)); V('GND',x+34,y-14); W((x+34,y-14),(x+38,y-14)); R(f'R{r+3}',gv,(x+38,y-14),(x+52,y-14)); W((x+52,y-14),(x+54,y-14)); W((x+54,y-14),(x+56,y-14)); R(f'R{r+4}','10k',(x+56,y-14),(x+70,y-14)); W((x+70,y-14),(x+72,y-14),(x+72,y)); W((x+68,y),(x+72,y)); W((x+72,y-14),(x+72,y-18)); G(out,x+72,y-18,90); W((x+72,y),(x+76,y))
new('p1','input and lowpass'); head('A  INPUT',14,20)
s.jack('J1','EEG IN',18,60); W((18,60),(22,60)); C('C1','.01uF',(22,60),(36,60)); W((36,60),(42,60)); W((42,60),(48,60)); s.op(T,'IC1','TL062',54,62,inv=True,unit=1); W((48,64),(44,64),(44,68)); V('GND',44,68); W((42,60),(42,44)); V('GND',18,44); W((18,44),(24,44)); R('R1','33k',(24,44),(38,44)); W((38,44),(42,44)); W((42,44),(46,44)); R('R2','1M',(46,44),(60,44)); W((60,44),(64,44),(64,62)); W((60,62),(64,62)); W((64,62),(76,62),(76,54))
lp(80,52,'B  100 Hz LOWPASS','IC1',2,3,'91k','1M',2,('.068uF','.0022uF','.18uF'),'LP100'); W((76,54),(80,54))
lp(160,52,'C  50 Hz LOWPASS','IC2',1,8,'180k','1M',5,('.047uF','.0022uF','.18uF'),'LP50'); W((156,52),(156,54),(160,54))
lp(240,52,'D  25 Hz LOWPASS','IC2',2,13,'330k','1M',8,('.047uF','.0022uF','.18uF'),'LP25'); W((236,52),(236,54),(240,54))
G('LP25',26,132,180); W((26,132),(30,132)); lp(30,130,'E  13 Hz LOWPASS','IC3',1,18,'620k','390k',11,('.1uF','.0022uF','.18uF'),'LP13'); W((106,130),(106,132),(110,132)); lp(110,130,'F  7 Hz LOWPASS','IC3',2,23,'1.2M','390k',14,('.047uF','.002uF','.18uF'),'LP7')
head('G  SUPPLY',14,182)
for i,(j,n,v) in enumerate((('J51','+15V','+15V'),('J52','-15V','-15V'),('J53','0V','GND'),('J54','+5V','+5V'))): x,y=22+34*(i//2),194+16*(i%2); s.jack(j,n,x,y); W((x,y),(x+10,y)); V(v,x+10,y,180 if v[0]=='-' else 0)
for i,r in enumerate([f'IC{k}' for k in range(1,7)]): x=100+24*i; p=s.place(T,r,'TL062',x,204,unit=3,rp=(x+5,203,'left'),vp=(x+5,205,'left')); V('+15V',*p['8']); V('-15V',*p['4'],180)
s.text('IC3 to IC6 and all pin numbers of IC3 to IC6 are assigned here.',200,120,1.5); s.write(f'{OUT}/p1.kicad_sch')
def hp(x,y,name,ic,u,rg,rgv,rf,rfv,cs,cv,ri,riv,rq,rqv,rb,rbv,cf=None): # three pole highpass; cf: capacitor across the feedback resistor, else rq goes to the output
    z=y+2; head(name,x+4,y-32 if cf else y-32); C(f'C{cs}',cv,(x,z),(x+14,z)); W((x+14,z),(x+16,z)); W((x+16,z),(x+18,z)); C(f'C{cs+1}',cv,(x+18,z),(x+32,z)); W((x+32,z),(x+34,z)); W((x+34,z),(x+36,z)); C(f'C{cs+2}',cv,(x+36,z),(x+50,z)); W((x+50,z),(x+52,z)); W((x+52,z),(x+56,z)); A(ic,u,x+62,y,True)
    W((x+16,z),(x+16,z+4)); R(f'R{ri}',riv,(x+16,z+4),(x+16,z+18)); V('GND',x+16,z+18); W((x+52,z),(x+52,z+4)); R(f'R{rb}',rbv,(x+52,z+4),(x+52,z+18)); V('GND',x+52,z+18); W((x+56,y-2),(x+54,y-2),(x+54,y-14)); W((x+54,y-14),(x+56,y-14)); R(f'R{rf}',rfv,(x+56,y-14),(x+70,y-14)); W((x+70,y-14),(x+72,y-14)); W((x+72,y-14),(x+72,y)); W((x+68,y),(x+72,y)); W((x+72,y),(x+76,y))
    if cf: V('GND',x+10,y-14); W((x+10,y-14),(x+14,y-14)); R(f'R{rg}',rgv,(x+14,y-14),(x+28,y-14)); W((x+28,y-14),(x+34,y-14)); W((x+34,y-14),(x+54,y-14)); W((x+34,y-14),(x+34,y-13)); R(f'R{rq}',rqv,(x+34,y-13),(x+34,y+1),left=True); W((x+34,y+1),(x+34,z)); W((x+54,y-14),(x+54,y-24),(x+56,y-24)); C(f'C{cf}',cv,(x+56,y-24),(x+70,y-24)); W((x+70,y-24),(x+72,y-24),(x+72,y-14))
    else: V('GND',x+38,y-14); R(f'R{rg}',rgv,(x+38,y-14),(x+52,y-14)); W((x+52,y-14),(x+54,y-14)); W((x+34,z),(x+34,y)); R(f'R{rq}',rqv,(x+34,y-14),(x+34,y),left=True); W((x+34,y-14),(x+34,y-24),(x+72,y-24),(x+72,y-14))
def outs(x,y,rs,rd,rd2,n,k,j): # x,y: amplifier output
    if rs: R(f'R{rs}','220',(x,y),(x+14,y))
    else: W((x,y),(x+14,y))
    W((x+14,y),(x+18,y)); W((x+18,y),(x+30,y)); s.jack(f'J{j}',f'CV OUT {k}',x+30,y,'R'); W((x+18,y),(x+18,y-6)); G(f'CV {k}',x+18,y-6,90); W((x+18,y),(x+18,y+2)); R(f'R{rd}','6.8k',(x+18,y+2),(x+18,y+16),note=UN); W((x+18,y+16),(x+18,y+18)); W((x+18,y+18),(x+30,y+18)); s.jack(f'J{j+1}',f'SIGNAL OUT {k}',x+30,y+18,'R'); W((x+18,y+18),(x+18,y+20)); R(f'R{rd2}','3.3k',(x+18,y+20),(x+18,y+34),note=UN); V('GND',x+18,y+34)
def level(x,y,ref): # pot with its top at x,y; wiper goes to the filter
    s.pot(ref,'10k LEVEL',x,y+3,'R',note=UN+', value assumed'); V('GND',x,y+6); W((x+3,y+3),(x+6,y+3))
new('p2','highpass and bands')
for i,(sw,cs) in enumerate((('S1',(('1','LP100'),('2','LP50'),('4','LP25'))),('S2',(('1','LP7'),('2','HP2'),('4','HP4'))))):
    y=(50,180)[i]; p=s.place('Switch:SW_SP3T',sw,('LOWPASS 100/50/25','LOW LIMIT 1/2/4')[i],36,y-6,mirror='y',rp=(36,y-14,'c'),vp=(36,y-12,'c'))
    for pin,n in cs: a=p[pin]; dy={'1':-4,'2':0,'4':4}[pin]; W(a,(a[0]-3,a[1]),(a[0]-3,y-6+dy),(a[0]-6,y-6+dy)) if dy else W(a,(a[0]-6,a[1])); G(n,a[0]-6,y-6+dy,180)
    W(p['3'],(46,y-6),(46,y-4)); level(46,y-4+0,('R55','R57')[i]); W((52,y-1),(58,y-1),(58,y+2),(62,y+2))
hp(62,50,'H  14 Hz HIGHPASS','IC4',1,28,'4.7k',29,'33k',17,'.1uF',30,'33k',31,'15k',32,'620k',20); outs(138,50,33,58,59,'',1,11)
G('LP13',30,109,180); W((30,109),(46,109),(46,111)); level(46,111,'R56'); W((52,114),(58,114),(58,117),(62,117)); hp(62,115,'I  8 Hz HIGHPASS','IC4',2,34,'6.8k',35,'33k',21,'.18uF',36,'33k',37,'15k',38,'750k',24); outs(138,115,39,60,61,'',2,13)
hp(62,180,'J  1 Hz HIGHPASS','IC6',1,50,'22k',51,'220k',33,'.27uF',52,'150k',53,'100k',54,'10M',36); outs(138,180,None,62,63,'',3,15)
G('LP7',206,52,180); W((206,52),(212,52)); hp(212,50,'K  2 Hz HIGHPASS','IC5',1,40,'22k',41,'100',25,'.27uF',42,'100k',43,'22k',44,'3.3M'); G('HP2',288,50)
G('HP2',206,117,180); W((206,117),(212,117)); hp(212,115,'L  4 Hz HIGHPASS','IC5',2,45,'15k',46,'150',29,'.18uF',47,'68k',48,'18k',49,'2.4M'); G('HP4',288,115)
s.op(T,'IC6','TL062',222,168,inv=True,unit=2); W((216,166),(212,166),(212,158),(232,158),(232,168),(228,168)); W((216,170),(212,170),(212,174)); V('GND',212,174); s.text('unused half',214,154,1.3)
s.write(f'{OUT}/p2.kicad_sch')
def envelope(k,f):
    n=lambda i:f'{100*(k-1)+i}'; r,cc,ic,d,q=[(lambda i,_p=p:_p+n(i)) for p in('R','C','IC','D','Q')]
    new(f,f'envelope {k}'); head('M  RECTIFIER',14); head('N  SMOOTHING',84); head('O  LEVEL DETECTOR',150); head('P  LAMP',212); head('Q  PULSE SHAPER',194,76) if 0 else head('Q  PULSE SHAPER',250,76); head('R  ZERO CROSSING DETECTOR',14,124); head('S  PULSE AT EITHER EDGE',166,122)
    G(f'CV {k}',22,50,180); W((22,50),(28,50)); R(r(101),'10k',(28,50),(42,50)); W((42,50),(44,50)); W((44,50),(46,50)); R(r(102),'10k',(46,50),(60,50)); W((60,50),(70,50)); W((44,50),(44,68),(50,68)); A(ic(101),1,56,70,True); W((50,72),(46,72),(46,76)); V('GND',46,76); W((62,70),(70,70),(70,68)); D(d(101),'1N457',(70,68),(70,54)); W((70,54),(70,50)); W((70,50),(74,50)); R(r(103),'22k',(74,50),(88,50)); W((88,50),(94,50)); W((94,50),(97,50),(97,53)); s.pot(r(126),'1M DECAY',94,53,'R',note=UN)
    W((94,56),(94,60),(104,60)); W((104,60),(104,62)); CP(cc(101),'10uF',(104,62),(104,76),note='the drawing says C104 twice'); V('GND',104,76); W((104,60),(106,60)); R(r(104),'2.2M',(106,60),(120,60)); W((120,60),(122,60)); W((122,60),(122,62)); C(cc(102),'.1uF',(122,62),(122,76)); V('GND',122,76); W((122,60),(132,60)); s.op(T,ic(101),'TL062',138,62,inv=False,unit=2); W((132,64),(130,64),(130,86)); W((130,86),(130,88)); R(r(105),'10k',(130,88),(130,102)); V('GND',130,102); W((130,86),(134,86)); R(r(106),'33k',(134,86),(148,86)); W((148,86),(150,86)); W((150,86),(150,62)); W((144,62),(150,62)); W((150,62),(152,62)); R(r(107),'220',(152,62),(166,62)); W((166,62),(170,62)); s.jack(f'J{k}21',f'ENVELOPE OUT {k}',170,62,'R')
    W((150,86),(154,86)); R(r(110),'68k',(154,86),(168,86)); W((168,86),(172,86)); V('-15V',150,76,180) if 0 else None; V('-15V',154,76); R(r(108),'220k',(154,76),(168,76)); W((168,76),(172,76)); W((172,76),(172,86)); W((172,86),(178,86)); s.op(T,ic(102),'TL062',184,88,inv=False,unit=1); W((178,90),(174,90),(174,94)); V('GND',174,94); W((172,76),(176,76)); R(r(109),'2.2M',(176,76),(190,76)); W((190,76),(196,76)); W((196,76),(196,88)); W((190,88),(196,88)); W((196,88),(200,88)); C(cc(103),'.1uF',(200,88),(214,88)); W((214,88),(216,88)); R(r(114),'2.2k',(216,88),(230,88)); W((230,88),(234,88)); W((196,88),(196,100),(200,100)); D(d(102),'1N457',(200,100),(214,100)); W((214,100),(216,100)); R(r(115),'6.8k',(216,100),(230,100)); W((230,100),(234,100)); W((234,88),(234,100)); W((234,100),(234,102)); R(r(116),'6.8k',(234,102),(234,116)); V('GND',234,116); W((234,88),(242,88)); G(f'ON {k}',242,88)
    W((196,76),(196,60),(200,60)); R(r(111),'100k',(200,60),(214,60)); W((214,60),(216,60)); W((216,60),(216,62)) ; R(r(112),'10k',(216,62),(216,76)); V('GND',216,76); W((216,60),(222,60)); s.place('Device:Q_NPN_EBC',q(101),'2N1711',226,60,rp=(231,59,'left'),vp=(231,61,'left')); W((228,64),(228,68)); V('GND',228,68); W((228,56),(228,54)); R(r(113),'470',(228,40),(228,54)); W((228,40),(228,38)); L(d(105),'LED',(228,24),(228,38)); V('+5V',228,24)
    G(f'CV {k}',22,144,180); W((22,144),(26,144)); R(r(120),'10k',(26,144),(40,144)); W((40,144),(50,144)); s.op(T,ic(102),'TL062',56,146,inv=True,unit=2); W((50,148),(46,148),(46,162)); V('GND',24,162); W((24,162),(28,162)); R(r(121),'10k',(28,162),(42,162)); W((42,162),(46,162)); W((46,162),(50,162)); R(r(122),'2.2M',(50,162),(64,162)); W((64,162),(70,162),(70,146)); W((62,146),(70,146)); W((70,146),(76,146)); C(cc(104),'.1uF',(76,146),(90,146)); W((90,146),(94,146)); R(r(123),'2.2k',(94,146),(108,146)); W((108,146),(112,146)); W((112,146),(112,148)); R(r(124),'6.8k',(112,148),(112,162)); V('GND',112,162)
    p=s.place('Switch:SW_SPDT',f'S{k}11','ENV / SIG',150,150,mirror='y',rp=(150,158,'c'),vp=(150,160,'c')); G(f'ON {k}',140,148,180); W((140,148),p['1']); W((112,146),(118,146),(118,152),p['3']); W(p['2'],(166,150)); W((166,150),(170,150)); R(r(117),'22k',(170,150),(184,150)); W((184,150),(188,150)); W((188,150),(188,148)); R(r(118),'100k',(188,134),(188,148),left=True); V('+15V',188,134); W((188,150),(196,150)); s.place('Device:Q_NPN_EBC',q(102),'2N3565',200,150,rp=(205,151,'left'),vp=(205,153,'left')); W((202,154),(202,158)); V('GND',202,158); W((202,146),(202,144)); R(r(119),'10k',(202,128),(202,142)); W((202,142),(202,144)); V('+15V',202,128); W((202,144),(212,144)); D(d(103),'1N457',(212,144),(226,144))
    W((166,150),(166,178),(212,178)); D(d(104),'1N457',(212,178),(226,178)); a=s.place('Switch:SW_DPDT_x2',f'S{k}12','ON / BOTH / OFF',246,146,unit=1,mirror='y',rp=(246,138,'c'),vp=(246,140,'c')); b=s.place('Switch:SW_DPDT_x2',f'S{k}12','ON / BOTH / OFF',246,176,unit=2,mirror='y',rp=(246,168,'c'),vp=(246,170,'c')); W((226,144),a['1']); s.nc(a['3']); s.nc(b['4']); W((226,178),b['6']); W(a['2'],(258,146),(258,164)); W(b['5'],(258,176),(258,164)); W((258,164),(266,164)); W((266,164),(280,164)); s.jack(f'J{k}22',f'PULSE OUT {k}',280,164,'R'); W((266,164),(266,168)); R(r(125),'47k',(266,168),(266,182),note=UN); V('GND',266,182)
    p=s.place(T,ic(101),'TL062',30,204,unit=3,rp=(35,203,'left'),vp=(35,205,'left')); V('+15V',*p['8']); V('-15V',*p['4'],180); p=s.place(T,ic(102),'TL062',60,204,unit=3,rp=(65,203,'left'),vp=(65,205,'left')); V('+15V',*p['8']); V('-15V',*p['4'],180); s.write(f'{OUT}/{f}.kicad_sch')
for k,f in((1,'p3'),(2,'p4'),(3,'p5')): envelope(k,f)
s=Sheet(P,'/'+rid,'"A4"','Buchla 276 EEG Signal Conditioner',CM,'2026-12-24'); s.uuid=rid; s.text('ALL SHEETS',16,18,2,True)
for i,(t,f) in enumerate(SH): s.subsheet(t,f+'.kicad_sch',16+68*(i%3),28+24*(i//3),60,14,sid[f],i+2)
s.text('''NOTES
Sheet 2 of the original is built three times. The copies for bands 2 and 3 have part numbers +100 and +200.
Added numbers: IC3 to IC6, R55 to R63, R125, R126, D101 to D105, S, J. C101 is the 10 uF that the drawing calls C104.
Changed: the + and - inputs of the first amplifier are swapped against the drawing (it could not work as drawn).
Left out: a dashed 1.5M resistor drawn from C22/C23 to the output of the 8 Hz filter.''',16,90,1.5)
s.write(f'{OUT}/{P}.kicad_sch'); project(OUT,P,'',[[rid,""]]+[[sid[f],t] for t,f in SH])
