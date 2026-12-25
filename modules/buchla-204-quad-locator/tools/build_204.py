import sys,os; sys.path.insert(0,os.environ.get('KISCH',os.path.dirname(os.path.abspath(__file__))))
from kisch import *
unsure({
 'R315': 'Clearly reads 8.2k, but the right side is then favoured. 5.6k is even in the simulation.',
 'IC305': '±15 V for the output ICs is assumed.',
 'IC4 IC6 IC8': 'Stages 2 to 4 are not drawn. Part numbers come from the number ranges.',
 'IC1 IC3 IC5 IC7': '±15 V for all ICs is assumed.',
 'VR4 R12 VR8 VR12 VR16': 'Drawn going to +15 V at both ends of the divider. 0 V is used here.',
 'VT1 VT2 VT3 VT4 VT5 VT6 VT7 VT8 VT9 VT10 VT11 VT12 VT13 VT14 VT15 VT16 VT301 VT302 VT303 VT304 VT305 VT306 VT307 VT308 VT309 VT310 VT311 VT312 VT313 VT314 VT315 VT316': 'Type or data not on the drawing. The lamp and resistor values in the simulation are assumed.',
})
P='buchla-204'; OUT=sys.argv[1]; os.makedirs(OUT,exist_ok=True); rid=str(uuid.uuid5(NS,P))
SH=[x for c in(1,2,3,4) for x in((f'Stage {c}: joystick and position inputs',f'stage{c}a'),(f'Stage {c}: rotation oscillator',f'stage{c}b'),(f'Stage {c}: distributor',f'stage{c}c'))]+[('Outputs and monitor','outputs'),('IC supplies','supplies')]
sid={f:str(uuid.uuid5(NS,P+f)) for _,f in SH}; A,OP,OL='Buchla200:uA741','Buchla200:OPTO','Buchla200:OPTO_LAMP'
CM=['Buchla drawing C2040, 9/9/70 (marked obsolete)','Scan via fluxmonkey.com']
def new(f,t):
    global s,W,G,V,R,C,CP,D,Z,N; s=Sheet(P,f'/{rid}/{sid[f]}','"A3"',f'Buchla 204 Quad Locator: {t}',CM,'2026-12-24'); W=s.w; V=s.pwr; N=s.nc; G=lambda t,x,y,a=0:s.glabel(t,x,y,a,'passive'); R,C,CP,D,Z=[(lambda r,v,p,q,_k=k,**kw:s.two(_k,r,v,p,q,**kw)) for k in('R','C','CP','D','Z')]
def tr(t,ref,val,x,y,m=''): s.place(f'Device:Q_{t}_EBC',ref,val,x,y,mirror=m,rp=(x+3,y-5,'left') if m=='y' else (x+4,y-1,'left'),vp=(x+3,y-3,'left') if m=='y' else (x+4,y+1,'left'))
def stage(c):
    k=c-1; r=lambda n:f'R{n+(18 if n<73 or n>300 else 35)*k}'; ic=lambda n:f'IC{n+(2 if n<3 else 1 if n>300 else 6)*k}'; q=lambda n:f'Q{n+(2 if n<3 else 6 if n>300 else 5)*k}'; vt=lambda n:f'VT{n+4*k}'; J=lambda n:f'J{10*c+n}'
    # ---- a: joystick, position followers
    new(f'stage{c}a',f'stage {c}, joystick and position'); s.text('A  JOYSTICK',14,16,1.7,True); s.text('B  POSITION INPUTS',160,16,1.7,True)
    for i,(y,n,vr,rr) in enumerate(((34,1,1,(1,2,3,4,5,6,7,8)),(100,2,3,(11,12,13,15,14,16,17,18)))):
        a,b,fb,rb,rs,e1,e2,ro=rr
        R(f'VR{vr+4*k}','CL605',(30,y),(30,y+14),left=True); R(f'VR{vr+1+4*k}','CL605',(30,y+26),(30,y+40),left=True); W((30,y+14),(30,y+26)); R(r(a),'15k',(42,y),(42,y+14)); R(r(b),'15k',(42,y+26),(42,y+40)); W((42,y+14),(42,y+26)); W((30,y),(42,y)); V('+15V',30,y); W((30,y+40),(42,y+40)); V('GND',30,y+40)
        W((30,y+20),(42,y+20),(66,y+20)); s.op(A,ic(n),'uA741',72,y+22,inv=False); W((66,y+24),(64,y+24)); G(f'REF{c}',64,y+24,180); R(r(rs),'33k',(80,y+22),(94,y+22)); W((78,y+22),(80,y+22)); W((94,y+22),(100,y+22)); tr('PNP',q(n),'2N4248',104,y+22,'x')
        R(r(rb),'6.8k',(97,y-8),(97,y+6),left=True); W((97,y+6),(97,y+22)); R(r(e1),'1k',(106,y-8),(106,y+6)); W((106,y+6),(106,y+18)); R(r(e2),'3.3k',(118,y-8),(118,y+6)); W((118,y+6),(118,y+12),(106,y+12)); W((97,y-8),(106,y-8)); V('+24V',97,y-8); V('+15V',118,y-8)
        W((50,y+20),(50,y+34),(70,y+34)); R(r(fb),'33k',(70,y+34),(84,y+34)); W((84,y+34),(108,y+34)); W((106,y+26),(106,y+34)); R(r(ro),'220',(108,y+34),(122,y+34)); s.jack(J(5+i),'JOYSTICK '+('UP (grey)','RIGHT (white)')[i],122,y+34,'R')
    V('+15V',30,158); R(r(9),'33k',(30,158),(30,172)); R(r(10),'33k',(30,176),(30,190)); W((30,172),(30,176)); W((30,174),(38,174)); G(f'REF{c}',38,174); V('GND',30,190)
    s.two('LAMP',f'B{c}','24V',(76,170),(90,170)); V('GND',72,172); W((72,172),(72,170),(76,170)); W((90,170),(96,170),(96,168)); V('+24V',96,168); s.text(f'B{c} is fixed to the stick and lights VR{1+4*k} to VR{4+4*k}',62,182,1.4)
    s.text(f'The original shows VR{4+4*k} and {r(12)} going to +15 V. 0 V is used here, as in the other axis.' ,14,200,1.4)
    for i,(y,ri,rn,vn,ln,o) in enumerate(((44,94,97,13,'UP','CUP'),(116,95,96,14,'RIGHT','CRT'))):
        s.jack(J(3+i),ln+' CV',164,y); W((164,y),(168,y)); R(r(ri),'150k',(168,y),(182,y)); W((182,y),(208,y)); R(r(rn),'330k',(188,y+4),(188,y+18)); W((188,y),(188,y+4)); V('-15V',188,y+18,180); W((198,y),(198,y+8)); G(f'MIX {ln}{c}',198,y+8,270)
        s.op(A,ic(vn),'uA741',214,y-2,inv=True); W((208,y-4),(202,y-4),(202,y-14),(206,y-14)); R(r(102+3*i),'47k',(206,y-14),(220,y-14)); W((220,y-14),(226,y-14),(226,y-2)); W((220,y-2),(234,y-2)); R(r(103+3*i),'15k',(234,y-2),(248,y-2)); W((248,y-2),(254,y-2)); G(o+str(c),254,y-2)
        W((230,y-2),(230,y+4)); R(r(104+3*i),'220',(230,y+4),(230,y+18)); W((230,y+18),(230,y+22),(234,y+22)); s.jack(J(7+i),'TEST POINT',234,y+22,'R')
    s.write(f'{OUT}/stage{c}a.kicad_sch')
    # ---- b: oscillator
    new(f'stage{c}b',f'stage {c}, rotation oscillator'); s.text('C  SPEED CONTROL',14,14,1.7,True); s.text('D  MIXING THE ROTATION IN',120,14,1.7,True); s.text('E  TWO TRIANGLE WAVES, 90 DEGREES APART',14,82,1.7,True)
    s.jack(J(1),'SPEED CV',18,40); W((18,40),(20,40)); R(r(101),'33k',(20,40),(34,40)); W((34,40),(62,40)); s.pot(r(73),'10k',28,60,'R'); V('+15V',28,57); V('GND',28,63); W((31,60),(33,60)); R(r(74),'68k',(33,60),(47,60)); W((47,60),(48,60),(48,40)); W((56,40),(56,44)); R(r(75),'150k',(56,44),(56,58)); V('GND',56,58)
    tr('NPN',q(9),'2N3565',66,40); V('+15V',68,16); R(r(76),'10k',(68,16),(68,30),left=True); W((68,30),(68,36)); W((68,32),(78,32)); tr('PNP',q(10),'2N4248',82,32,'x'); V('+15V',84,16); W((84,16),(84,28)); W((84,36),(84,58)); G(f'LAMP A{c}',84,58,270); W((68,44),(68,48)); R(r(77),'4.7k',(68,48),(68,62)); W((68,62),(68,64)); G(f'LAMP B{c}',68,64,270)
    W((84,50),(90,50)); R(r(93),'10k',(90,50),(104,50)); W((104,50),(108,50)); tr('NPN',q(11),'2N3566',112,50); V('GND',114,54); W((114,46),(114,40),(132,40))
    ol=lambda n,x,y:s.place(OL,vt(n),'VTL1A3',x,y,rp=(x-6,y-9,'left'),vp=(x+1,y-9,'left'))
    ol(3,140,36); ol(4,196,36); W((148,40),(188,40)); W((204,40),(210,40),(210,38)); V('+15V',210,38); a,b=(('UP','RIGHT') if c<3 else ('RIGHT','UP'))
    W((132,32),(128,32)); G(f'TRI A{c}',128,32,180); W((148,32),(152,32)); G(f'MIX {a}{c}',152,32); W((188,32),(184,32)); G(f'MIX {b}{c}',184,32,180); W((204,32),(214,32)); G(f'TRI B{c}',214,32)
    if c>2: s.text('On stages 3 and 4 these two wires are interchanged, so the sound turns the other way.',120,56,1.4)
    # IC9, IC10
    G(f'RING{c}',34,90,90); R(r(87),'100k',(34,90),(34,104),left=True); W((34,104),(34,140),(66,140)); W((34,108),(54,108)); s.op(A,ic(9),'uA741',60,110,inv=False); W((44,108),(44,96),(46,96)); R(r(78),'1M',(46,96),(60,96)); W((60,96),(70,96),(70,110)); W((66,110),(78,110)); W((54,112),(50,112),(50,116)); R(r(80),'10k',(50,116),(50,130)); V('GND',50,130)
    R(r(79),'4.7M',(78,110),(92,110)); W((92,110),(104,110)); s.op(A,ic(10),'uA741',110,112,inv=True); ol(2,86,96) if 0 else s.place(OL,vt(2),'VTL1A3',86,98,rp=(98,100,'left'),vp=(98,102,'left')); W((70,96),(70,94),(78,94)); W((94,94),(98,94),(98,110)); W((78,102),(74,102),(74,88)); G(f'LAMP A{c}',74,88,90); W((94,102),(96,102),(96,88)); G(f'LAMP B{c}',96,88,90)
    W((98,94),(102,94)); C(f'C{1+2*k}','2.5uF',(102,94),(116,94)); W((116,94),(122,94),(122,118)); W((116,112),(122,112),(130,112)); W((104,114),(100,114),(100,116)); R(r(81),'10k',(100,116),(100,130)); V('GND',100,130)
    R(r(84),'15k',(122,118),(122,132)); W((122,132),(122,156),(126,156)); W((122,140),(120,140)); Z(f'D{2+4*k}','1N5233',(120,140),(106,140)); W((106,140),(104,140)); Z(f'D{1+4*k}','1N5233',(90,140),(104,140)); W((90,140),(80,140)); W((84,140),(84,144)); R(r(83),'10k',(84,144),(84,158)); V('GND',84,158); R(r(82),'220k',(66,140),(80,140))
    def fet(x,n,rn,lab): s.place('Device:Q_NJFET_SDG',q(n),'ITE4339',x+4,156,rp=(x+10,155,'left'),vp=(x+10,157,'left')); V('+15V',x+6,152); W((x+6,160),(x+6,168)); R(r(rn),'33k',(x+6,168),(x+6,182)); V('-15V',x+6,182,180); W((x+6,164),(x+12,164)); G(lab,x+12,164)
    fet(126,12,99,f'TRI A{c}')
    # IC11, IC12
    R(r(85),'10k',(130,112),(144,112)); W((144,112),(154,112)); s.op(A,ic(11),'uA741',160,114,inv=True); W((154,116),(148,116),(148,148),(152,148)); W((148,128),(150,128)); R(r(88),'1M',(150,128),(164,128)); W((164,128),(172,128),(172,96),(176,96)); W((166,114),(172,114),(176,114)); R(r(86),'4.7M',(176,114),(190,114)); W((190,114),(206,114)); s.op(A,ic(12),'uA741',212,116,inv=True)
    s.place(OL,vt(1),'VTL1A3',184,100,rp=(198,103,'left'),vp=(198,105,'left')); W((192,96),(196,96),(196,114)); W((176,104),(174,104),(174,90)); G(f'LAMP B{c}',174,90,90); W((192,104),(194,104),(194,88),(200,88),(200,90)); V('GND',200,90)
    W((196,96),(206,96)); C(f'C{2+2*k}','2.5uF',(206,96),(220,96)); W((220,96),(226,96),(226,122)); W((226,96),(226,90)); G(f'RING{c}',226,90,90); W((218,116),(226,116)); W((206,118),(202,118),(202,120)); R(r(89),'10k',(202,120),(202,134)); V('GND',202,134)
    R(r(91),'180k',(152,148),(166,148)); W((166,148),(176,148)); W((170,148),(170,152)); R(r(92),'10k',(170,152),(170,166)); V('GND',170,166); Z(f'D{3+4*k}','1N5233',(176,148),(190,148)); W((190,148),(192,148)); Z(f'D{4+4*k}','1N5233',(206,148),(192,148)); W((206,148),(226,148)); R(r(90),'15k',(226,122),(226,136)); W((226,136),(226,156),(230,156)); fet(230,13,100,f'TRI B{c}')
    s.write(f'{OUT}/stage{c}b.kicad_sch')
    # ---- c: distributor
    new(f'stage{c}c',f'stage {c}, distributor'); s.text('F  INPUT AMPLIFIER',14,14,1.7,True); s.text('G  FOUR GATES',122,12,1.7,True); s.text('H  CURRENT DISTRIBUTOR',14,110,1.7,True)
    s.jack(J(2),'AUDIO IN (green)',18,40); W((18,40),(26,40)); C(f'C{301+k}','.47uF',(26,40),(40,40)); W((40,40),(60,40)); W((46,40),(46,44)); R(r(301),'47k',(46,44),(46,58),left=True); V('GND',46,58); s.op(A,ic(301),'uA741C',66,42,inv=False); W((60,44),(56,44),(56,60)); W((56,56),(58,56)); R(r(302),'33k',(58,56),(72,56)); W((72,56),(78,56),(78,24)); R(r(303),'68k',(56,60),(56,74)); V('GND',56,74); W((72,42),(78,42)); W((78,24),(132,24))
    W((22,40),(22,90),(26,90)); s.place('Switch:SW_SPST',f'S{c}','MONITOR',30,90,rp=(30,85,'c'),vp=(30,87,'c')); W((34,90),(40,90)); R(r(98),'68k',(40,90),(54,90)); W((54,90),(60,90)); G('MON',60,90)
    W((120,24),(120,90))
    for i,(y,rn,x) in enumerate(((28,304,208),(50,305,224),(72,306,264),(94,308,280))):
        s.place(OP,f'VT{301+i+4*k}','VTL2C3',140,y,rp=(154,y+1,'left'),vp=(163,y+1,'left')); W((120,y-4),(132,y-4)); R(r(rn),'15k',(156,y-4),(170,y-4)); W((148,y-4),(156,y-4)); W((170,y-4),(176,y-4)); G(f'BUS {i+1}',176,y-4); W((148,y+4),(x,y+4),(x,120))
        if i%2: W((132,y+4),(128,y+4)); V('+15V',128,y+4)
        else: W((132,y+4),(130,y+4)); G(f'N{c}',130,y+4,180)
    V('+15V',304,28); R(r(307),'1.5k',(304,28),(304,42)); W((304,42),(304,46)); G(f'N{c}',304,46,270)
    tr('NPN',q(301),'2N3566',206,124); tr('NPN',q(302),'2N3566',226,124,'y'); tr('NPN',q(303),'2N3566',262,124); tr('NPN',q(304),'2N3566',282,124,'y')
    W((202,124),(188,124)); G(f'CUP{c}',188,124,180); W((196,124),(196,140),(248,140)); W((248,116),(248,142)); W((248,124),(258,124)); R(r(309),'6.8k',(248,102),(248,116),left=True); W((248,102),(248,92)); G(f'N{c}',248,92,90); R(r(312),'18k',(248,142),(248,156)); V('-15V',248,156,180)
    W((230,124),(236,124),(236,134),(294,134)); W((286,124),(294,124)); W((294,118),(294,136)); R(r(310),'15k',(294,104),(294,118)); V('+15V',294,104); R(r(313),'3.3k',(294,136),(294,150)); V('GND',294,150)
    W((208,128),(208,132),(224,132),(224,128)); W((216,132),(216,144)); R(r(311),'1.5k',(216,144),(216,158)); W((216,158),(216,162),(210,162)); W((264,128),(264,130),(280,130),(280,128)); W((272,130),(272,166))
    tr('NPN',q(305),'2N3566',208,170); W((210,166),(210,162),(206,162)); R(r(314),'6.8k',(192,162),(206,162)); W((192,162),(188,162),(188,170)); W((204,170),(176,170)); G(f'CRT{c}',176,170,180); W((182,170),(182,174)); R(r(315),'8.2k',(182,174),(182,188)); V('-15V',182,188,180)
    tr('NPN',q(306),'2N3566',274,170,'y'); W((210,174),(210,180),(272,180),(272,174)); W((228,180),(228,184)); R(r(316),'1.5k',(228,184),(228,198)); V('-15V',228,198,180); W((278,170),(302,170)); W((302,168),(302,172)); R(r(317),'6.8k',(302,154),(302,168)); W((302,154),(314,154),(314,156)); V('GND',314,156); R(r(318),'6.8k',(302,172),(302,186)); V('-15V',302,186,180)
    s.write(f'{OUT}/stage{c}c.kicad_sch')
for c in(1,2,3,4): stage(c)
new('outputs','outputs and monitor'); s.text('J  OUTPUT AMPLIFIERS',14,14,1.7,True); s.text('K  MONITOR',136,14,1.7,True)
def summ(x,y,src,rf,rb,cf,i,vf): G(src,x+22,y,180); W((x+22,y),(x+40,y)); s.op(A,f'IC{i}','uA741C',x+46,y+2,inv=True); W((x+28,y),(x+28,y-18),(x+34,y-18)); W((x+28,y-8),(x+34,y-8)); R(rf,vf,(x+34,y-8),(x+48,y-8)); C(cf,'100pF',(x+34,y-18),(x+48,y-18)); W((x+48,y-18),(x+56,y-18),(x+56,y+2)); W((x+48,y-8),(x+56,y-8)); W((x+52,y+2),(x+60,y+2)); W((x+40,y+4),(x+34,y+4),(x+34,y+6)); R(rb,'4.7k',(x+34,y+6),(x+34,y+20)); V('GND',x+34,y+20)
for n,nm in enumerate(('UPPER RIGHT (black/white)','LOWER RIGHT (brown/white)','UPPER LEFT (orange/white)','LOWER LEFT (yellow/white)')): y=40+50*n; summ(14,y,f'BUS {n+1}',f'R{373+3*n}',f'R{374+3*n}',f'C{305+n}',305+n,'15k'); R(f'R{375+3*n}','220',(74,y+2),(88,y+2)); s.jack(f'J{1+n}',nm,88,y+2,'R')
summ(136,60,'MON','R385','R386','C309',309,'68k'); W((196,62),(200,62)); W((200,50),(200,74)); W((200,50),(204,50)); R('R387','15k',(204,50),(218,50)); s.jack('J5','LEFT MONITOR (green/white)',218,50,'R'); W((200,74),(204,74)); R('R388','15k',(204,74),(218,74)); s.jack('J6','RIGHT MONITOR (violet/white)',218,74,'R')
s.write(f'{OUT}/outputs.kicad_sch')
new('supplies','IC supplies')
for n,i in enumerate([*range(1,33),*range(301,310)]):
    x,y=24+33*(n%9),30+38*(n//9); p=s.place(A,f'IC{i}','uA741' if i<300 else 'uA741C',x,y,unit=2,rp=(x+3,y-1,'left'),vp=(x+3,y+1,'left')); V('+15V',*p['7']); V('-15V',p['4'][0],p['4'][1],180)
s.write(f'{OUT}/supplies.kicad_sch')
s=Sheet(P,'/'+rid,'"A3"','Buchla 204 Quad Locator (1970)',CM,'2026-12-24'); s.uuid=rid; s.text('ALL SHEETS',16,18,2,True)
for i,(t_,f) in enumerate(SH): s.subsheet(t_,f+'.kicad_sch',16+100*(i%3),26+26*(i//3),84,14,sid[f],i+2)
s.text('''NOTES
Original part numbers. The drawing shows stage 1 and gives number ranges for stages 2 to 4. J numbers are added.
Joystick parts: R +18, IC +2, Q +2, VR +4 per stage. Oscillator parts (R73 to R107): R +35, IC +6, Q +5, VT +4, D +4, C +2. Distributor parts (300 and up): R +18, IC +1, Q +6, VT +4, C +1.
Corrected: the original shows the lower ends of VR4 and R12 at +15 V. That can't work, so 0 V is used as in the other axis.
Supplies for the ICs are not on the original. +15 V and -15 V are assumed.
C1 to C8 are 2.5 uF on the schematic and 2.2 uF on the layout C2041-2, which also shows .01 uF decoupling capacitors.
VR1 to VR16 are Clairex CL605 photoresistors, drawn as resistors. The capacitors marked 100 are taken as 100 pF.''',16,162,1.6)
s.write(f'{OUT}/{P}.kicad_sch'); project(OUT,P,'',[[rid,""]]+[[sid[f],t_] for t_,f in SH])
