import sys,os; sys.path.insert(0,os.environ.get('KISCH',os.path.dirname(os.path.abspath(__file__))))
from kisch import *
unsure({
 'IC1 IC5 IC201 IC205 IC4 IC8 IC204 IC208 IC9 IC209': 'Supply pins are not on the drawing. The usual ones are used.',
})
P='buchla-281'; OUT=sys.argv[1]; os.makedirs(OUT,exist_ok=True); rid=str(uuid.uuid5(NS,P)); UN='not numbered on the original'
SH=[(f'Function {c}: {t}',f'ch{c}{k}') for c in(1,2,3,4) for k,t in(('a','rate and ramp'),('b','logic and outputs'))]+[('Functions 1 and 2: shared','shared1'),('Functions 3 and 4: shared','shared2')]; sid={f:str(uuid.uuid5(NS,P+f)) for _,f in SH}
CM=['Buchla drawing B2810A, revised 10/12/78 (date hard to read)','Scan via fluxmonkey.com']; T,O,J1='Buchla200:TL064','Buchla200:CA3080','Device:Q_NJFET_SDG'
def new(f,t):
    global s,W,V,G,R,C,D,Z,L,CP; s=Sheet(P,f'/{rid}/{sid[f]}','"A3"',f'Buchla 281A Function Generator: {t}',CM,'2026-12-24'); W=s.w; V=s.pwr; G=lambda t,x,y,a=0:s.glabel(t,x,y,a,'passive'); R,C,CP,D,Z,L=[(lambda r,v,p,q,_k=k,**kw:s.two(_k,r,v,p,q,**kw)) for k in('R','C','CP','D','Z','LED')]
# the lower function of each pair has its own numbers on the original
RB=dict(zip([*range(1,6),*range(7,35)],[35,36,37,38,41,*range(39,41),*range(42,68)])); RB.update({101:104,102:105,**{i:i+8 for i in range(106,114)}})
def names(c):
    low=(c-1)%2; k=200*((c-1)//2); r=lambda n:f'R{(RB[n] if low else n)+k}'; q=lambda n:f'C{({1:4,2:5,101:102}[n] if low else n)+k}'; d=lambda n:f'D{(n+3 if low else n)+k}'
    def Qn(n,h=''): m=n+3*low; return f'Q{k+m}' if not h else f'Q{k+10*m+int(h)}'
    return r,q,d,(lambda n:f'IC{n+4*low+k}'),Qn,low
def cha(c):
    r,q,d,ic,Q,low=names(c); new(f'ch{c}a',f'function {c}, rate and ramp'); s.text('A  RATE KNOBS AND SELECTOR',14,18,1.7,True); s.text('B  EXPONENTIAL CURRENT SOURCE',106,18,1.7,True); s.text('C  RAMP (integrator)',206,18,1.7,True); s.text('D  TOP AND BOTTOM STOP (servo)',206,172,1.7,True)
    for y,n,t,u,rg,j in((44,106,'ATTACK',2,9,2),(104,110,'DECAY',1,10,3)):
        s.pot(r(n),f'10k {t}',28,y,'R'); V('+15V',28,y-14); W((28,y-14),(28,y-3)); V('GND',28,y+3); W((28,y-14),(42,y-14)); R(r(n+2),'47k',(42,y-14),(42,y)); W((31,y),(42,y)); R(r(n+1),'49.9k 1%',(42,y),(56,y)); W((56,y),(76,y))
        s.jack(f'J{c}{j}',f'{t} CV',24,y+18); W((24,y+18),(42,y+18)); R(r(n+3),'49.9k 1%',(42,y+18),(56,y+18)); W((56,y+18),(60,y+18),(60,y)); W((68,y),(68,y+6)); R(r(rg),'1k 1%',(68,y+6),(68,y+20)); V('GND',68,y+20)
        s.place('4xxx:4016',ic(2),'CD4016B',82,y,unit=u,rp=(76,y+5,'left'),vp=(76,y+7,'left')); G(f'{t} {c}',82,y-6,90)
    W((88,44),(98,44),(98,104),(88,104)); W((98,104),(98,110)); R(r(8),'5.6k',(98,110),(98,124)); V('GND',98,124); W((98,74),(116,74))
    s.place('Device:Q_PNP_EBC',Q(1,'1'),'AD821',120,74,mirror='x',rp=(125,73,'left'),vp=(125,75,'left')); s.place('Device:Q_PNP_EBC',Q(1,'2'),'AD821',140,74,rot=180,rp=(128,79,'left'),vp=(128,81,'left'))
    R(r(12),'4.7k',(122,44),(122,58)); V('+15V',122,44); W((122,58),(122,70)); W((122,58),(138,58),(138,70)); W((138,58),(164,58),(164,88)); W((144,74),(150,74)); W((150,54),(150,74)); R(r(13),'47k',(150,40),(150,54)); W((157,36),(150,36),(150,40)); s.pot(r(14),'20k trim',160,36,'L'); V('+15V',160,33); s.nc((160,39))
    W((150,70),(168,70)); R(r(15),'680',(168,70),(182,70)); W((182,70),(186,70),(186,72)); V('GND',186,72)
    W((138,78),(138,92),(158,92)); s.place(J1,Q(2),'2N4340',162,92,rp=(167,91,'left'),vp=(167,93,'left')); W((138,92),(138,104)); R(r(11),'4.7M',(138,104),(138,118)); V('-15V',138,118,180); W((164,96),(164,100)); Z(d(4),'1N5240',(164,114),(164,100)); V('-15V',164,114,180)
    W((122,78),(122,98),(176,98)); R(r(17),'4.7k',(176,98),(190,98)); W((190,98),(212,98),(212,90)); s.op(O,ic(4),'CA3080',210,86,inv=False); W((204,84),(200,84),(200,80)); R(r(16),'680',(200,66),(200,80),left=True); V('GND',200,66,180); W((204,88),(196,88),(196,118)); W((196,112),(192,112)); R(r(18),'680',(178,112),(192,112)); W((178,112),(174,112),(174,114)); V('GND',174,114); R(r(19),'47k',(196,118),(196,132)); W((196,132),(196,140))
    W((216,86),(220,86),(220,84),(224,84)); R(r(26),'4.7k',(224,84),(238,84)); W((238,84),(244,84)); s.op(T,ic(1),'TL064',250,86,inv=True,unit=2); R(r(25),'4.7k',(224,100),(238,100)); W((238,100),(242,100),(242,88),(244,88)); W((224,100),(220,100),(220,102)); V('GND',220,102)
    W((220,84),(220,70),(232,70)); C(q(1),'.18uF',(232,70),(246,70)); W((246,70),(264,70),(264,86)); W((256,86),(264,86),(300,86)); s.jack(f'J{c}4','CV OUT',300,86,'R'); W((280,86),(280,80)); G(f'OUT {c}',280,80,90)
    W((264,86),(264,112),(242,112)); R(r(24),'10k',(228,112),(242,112)); W((228,112),(224,112),(224,126),(244,126)); W((224,120),(232,120)); R(r(23),'470k',(232,120),(246,120)); W((246,120),(260,120),(260,128)); s.op(T,ic(1),'TL064',250,128,inv=True,unit=1); W((256,128),(260,128),(260,142),(196,142),(196,140)); W((196,142),(184,142)); G(f'SERVO {c}',184,142,180)
    W((244,130),(240,130),(240,148)); W((240,148),(230,148)); R(r(21),'4.7k',(216,148),(230,148)); W((216,148),(210,148)); G(f'ATTACK {c}',210,148,180); W((240,148),(240,150)); R(r(22),'not fitted',(240,150),(240,164),note='marked "infinite" on the original'); V('GND',240,164); s.write(f'{OUT}/ch{c}a.kicad_sch')
def gate(ref,u,x,y): s.place('4xxx:4001',ref,'CD4001B',x,y,unit=u,rp=(x,y+6,'c'),vp=(x,y+8,'c'))
def chb(c):
    r,q,d,ic,Q,low=names(c); k=(c-1)//2; o=c-1 if low else c+1; new(f'ch{c}b',f'function {c}, logic, outputs'); s.text('E  START',14,18,1.7,True); s.text('F  ATTACK / DECAY LATCH',150,18,1.7,True); s.text('G  END PULSE',14,136,1.7,True); s.text('H  QUADRATURE LINK',150,114,1.7,True); s.text('J  LEVEL LIGHT',190,146,1.7,True)
    dc,dt,dl=[f'D{n+200*k}' for n in((104,105,106) if low else(101,102,103))]
    s.jack(f'J{c}1','PULSE IN',24,50); W((24,50),(40,50)); R(r(101),'100k',(40,50),(54,50)); W((54,50),(76,50)); p=s.place('Switch:SW_SP3T',f'S{c}1','CYCLE / TRANS / SUST',62,76,mirror='y',rp=(62,82,'left'),vp=(62,84,'left')); W((66,76),(70,76),(70,50))
    W((58,78),(58,88),(34,88),(34,50)); W((58,76),(56,76)); D(dt,'1N457',(42,76),(56,76),note=UN); W((42,76),(38,76),(38,96)); R(r(102),'4.7M',(38,96),(38,110),left=True); W((38,96),(50,96)); C(q(101),'.05uF',(50,96),(50,110)); W((38,110),(50,110)); V('+15V',38,110,180)
    W((58,74),(58,66),(56,66)); D(dc,'1N457',(42,66),(56,66),note=UN); W((42,66),(28,66)); G(f'END {c}',28,66,180)
    R(r(1),'47k',(76,50),(90,50)); W((90,50),(116,50)); s.op(T,ic(1),'TL064',122,52,inv=False,unit=4); W((96,50),(96,60)); R(r(2),'15k',(96,60),(96,74)); V('GND',96,74); W((104,50),(104,42)); R(r(5),'100k',(104,28),(104,42)); G(f'LINK {c}',104,28,90)
    W((116,54),(112,54),(112,64)); R(r(3),'4.7k',(112,64),(112,78)); V('GND',112,78); W((112,62),(130,62),(130,64)); R(r(4),'100k',(130,64),(130,78)); V('+15V',130,78,180)
    W((128,52),(134,52)); R(r(7),'47k',(134,52),(148,52)); W((148,52),(170,52)); gate(ic(3),2,176,50); W((158,52),(158,100),(170,100)); gate(ic(3),3,176,98); W((156,96),(170,96)); R(r(20),'47k',(142,96),(156,96)); W((142,96),(138,96)); G(f'SERVO {c}',138,96,180)
    gate(ic(3),4,208,64); W((182,50),(192,50),(192,62),(202,62)); W((192,50),(228,50)); G(f'DECAY {c}',228,50); W((182,98),(196,98),(196,66),(202,66)); W((214,64),(228,64)); G(f'ATTACK {c}',228,64); W((218,64),(218,38),(164,38),(164,48),(170,48))
    gate(ic(3),1,190,126); W((172,124),(184,124)); W((172,128),(184,128)); G(f'PEAK/ {o}' if low else f'QUAD {k+1}',172,124,180); G(f'QUAD {k+1}' if low else f'DECAY {c}',172,128,180)
    if low: W((196,126),(206,126)); G(f'LINK {c}',206,126)
    else: W((196,126),(200,126)); D(d(1),'1N457',(214,126),(200,126)); W((214,126),(222,126)); R(f'R{6+200*k}','47k',(222,126),(236,126)); W((218,126),(218,118)); G(f'LINK {c}',218,118,90); W((236,126),(242,126)); G(f'PEAK/ {o}',242,126)
    G(f'OUT {c}',30,148,180); W((30,148),(54,148)); s.op(T,ic(1),'TL064',60,150,inv=True,unit=3); W((66,150),(74,150)); W((74,150),(80,150)); W((74,150),(74,156)); D(d(3),'1N457',(74,156),(74,170)); W((74,170),(74,182)); W((74,176),(92,176)); G(f'PEAK/ {c}',92,176); R(r(29),'20k 1%',(46,182),(60,182)); W((74,182),(60,182)); W((46,182),(42,182),(42,152),(54,152)); W((42,162),(20,162),(20,166)); W((32,162),(32,166)); R(r(30),'49.9k 1%',(32,166),(32,180)); V('GND',32,180); R(r(31),'1M',(20,166),(20,180),left=True); V('+15V',20,180,180)
    C(q(2),'.05uF',(80,150),(94,150)); W((94,150),(122,150)); W((104,150),(104,156)); R(r(27),'22k',(104,156),(104,170)); V('GND',104,170); W((116,150),(116,156)); R(r(28),'10k',(116,156),(116,170)); V('-15V',116,170,180); D(d(2),'1N457',(122,150),(136,150)); W((136,150),(150,150)); s.jack(f'J{c}5','PULSE OUT',150,150,'R'); W((142,150),(142,144)); G(f'END {c}',142,144,90)
    G(f'OUT {c}',200,176,180); W((200,176),(204,176)); R(r(32),'22k',(204,176),(218,176)); W((218,176),(230,176)); W((224,176),(224,182)); R(r(33),'100k',(224,182),(224,196),left=True); V('GND',224,196); s.place('Device:Q_NPN_EBC',Q(3),'2N1711',234,176,rp=(239,175,'left'),vp=(239,177,'left')); W((236,180),(236,182))
    R(r(34),'470',(236,182),(236,196)); V('GND',236,196); W((236,172),(236,168)); L(dl,'LED',(236,154),(236,168),note=UN); V('+12V',236,154); s.write(f'{OUT}/ch{c}b.kicad_sch')
def shared(h):
    k=200*(h-1); n=lambda x:f'{x[0]}{int(x[1:])+k}'; I=lambda i:f'IC{i+k}'; A=2*h-1; new(f'shared{h}',f'functions {A} and {A+1}, shared'); s.text('10 V SUPPLY FOR THE LOGIC',14,18,1.7,True); s.text('QUADRATURE SWITCH',150,18,1.7,True); s.text('IC SUPPLIES (CA3080, TL064 and 741: not on the original)',14,100,1.7,True); s.text('SPARE SWITCHES IN THE CD4016 (not on the original)',14,156,1.7,True)
    T10=f'+10V {h}'; V('+15V',60,30); R(n('R69'),'49.9k 1%',(60,30),(60,44)); W((60,44),(60,48),(74,48)); W((60,48),(60,52)); R(n('R68'),'100k 1%',(60,52),(60,66)); V('GND',60,66); s.op('Buchla200:uA741',I(9),'uA741',80,50,inv=False); W((74,52),(70,52),(70,64),(72,64)); R(n('R70'),'1k',(72,64),(86,64)); W((86,64),(92,64),(92,50)); W((86,50),(112,50)); G(T10,112,50); W((100,50),(100,54)); CP(n('C3'),'1uF',(100,54),(100,68)); V('GND',100,68)
    V('+12V',170,28); L(n('D107'),'LED',(170,28),(170,42),note=UN); W((170,42),(170,44)); L(n('D108'),'LED',(170,44),(170,58),note=UN); W((170,58),(170,60)); R(n('R103'),'1.5k',(170,60),(170,74)); W((170,74),(170,78),(186,78)); W((170,78),(160,78)); G(f'QUAD {h}',160,78,180); s.place('Switch:SW_SPDT',f'S5{h}','QUADRATURE',190,78,rp=(190,84,'c'),vp=(190,86,'c')); W((194,76),(200,76),(200,72)); V('GND',200,72,180); W((194,80),(200,80),(200,84)); V('+15V',200,84,180); s.text('0 V: quadrature on',206,75,1.3); s.text('+15 V: off',206,82,1.3)
    if h==1:
        for i,(j,l,v,a) in enumerate((('J51','+15V','+15V',0),('J52','0V','GND',0),('J53','-15V','-15V',180),('J54','+12V','+12V',0))): s.jack(j,l,250,34+14*i); W((250,34+14*i),(264,34+14*i)); V(v,264,34+14*i,a)
        s.text('SUPPLY (added)',240,18,1.7,True)
    x=24
    for ref,lid,v,u,a,b in[(I(1),T,'TL064',5,'4','11'),(I(5),T,'TL064',5,'4','11'),(I(4),O,'CA3080',2,'7','4'),(I(8),O,'CA3080',2,'7','4'),(I(9),'Buchla200:uA741','uA741',2,'7','4')]:
        o=s.place(lid,ref,v,x,126,unit=u,rp=(x+3,125,'left'),vp=(x+3,127,'left')); up=o[a][1]<o[b][1]; V('+15V',*o[a],0 if up else 180); V('-15V',*o[b],180 if up else 0); x+=26
    for i,ref,v in((2,'4016','CD4016B'),(6,'4016','CD4016B'),(3,'4001','CD4001B'),(7,'4001','CD4001B')): x+=6; o=s.place('4xxx:'+ref,I(i),v,x,130,unit=5,rp=(x+6,129,'left'),vp=(x+6,131,'left')); G(T10,*o['14'],90); V('GND',*o['7']); x+=22
    x=30
    for i in(2,6):
        for u in(3,4):
            o=s.place('4xxx:4016',I(i),'CD4016B',x,178,unit=u,rp=(x,185,'c'),vp=(x,187,'c'))
            for p in o.values(): s.nc(p)
            x+=34
    s.write(f'{OUT}/shared{h}.kicad_sch')
for c in(1,2,3,4): cha(c); chb(c)
shared(1); shared(2)
s=Sheet(P,'/'+rid,'"A4"','Buchla 281A Quad Function Generator',CM,'2026-12-24'); s.uuid=rid; s.text('ALL SHEETS',16,16,2,True)
for i,(t,f) in enumerate(SH): s.subsheet(t,f+'.kicad_sch',16+68*(i%3),22+20*(i//3),62,10,sid[f],i+2)
s.text('''NOTES
The original shows two functions ("top section" and "bottom section") and says "1/2 circuit shown". They are functions 1 and 2 here.
Functions 3 and 4 are the same with 200 added to every R, C, D, Q and IC number.
The dual transistor Q1 is drawn as two, Q11 and Q12. Q4 is Q41 and Q42.
Numbers of the panel diodes (D101 to D108), LEDs, J and S are added. IC pin numbers are the original's.
PEAK/ is low from the moment a function reaches the top until it is back near 0 V. QUAD is 0 V when quadrature is on.
The original feeds up to 15 V into gates that run on 10 V. See the document for the fix.''',16,112,1.6)
s.write(f'{OUT}/{P}.kicad_sch'); project(OUT,P,'',[[rid,""]]+[[sid[f],t] for t,f in SH])
