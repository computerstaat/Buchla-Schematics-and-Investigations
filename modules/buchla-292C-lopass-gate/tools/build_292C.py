import sys,os; sys.path.insert(0,os.environ.get('KISCH',os.path.dirname(os.path.abspath(__file__))))
from kisch import *
unsure({
 'C2': 'Hard to read. .002 uF, like C1, is used.',
 'IC5 IC6': 'Type is hard to read. Supply wiring is inferred.',
 'R30 R60 R90': 'No value on the drawing (spare amplifier).',
 'VC1 VC2 VC3 VC4': 'Type or data not on the drawing. The lamp and resistor values in the simulation are assumed.',
 'IC1 IC2 IC3 IC4 IC7 IC8 IC9 IC10 IC11 IC12 IC13': 'Supply wiring is not on the drawing. Which half serves sections 2 to 4 is inferred.',
})
P='buchla-292C'; OUT=sys.argv[1]; os.makedirs(OUT,exist_ok=True); rid=str(uuid.uuid5(NS,P)); UN='not numbered on the original'
SH=[(f'Section {c}',f'section{c}') for c in(1,2,3,4)]+[('Sum, remote switch and supply','shared')]; sid={f:str(uuid.uuid5(NS,P+f)) for _,f in SH}
CM=['Buchla drawing B2920C, 9/25/77','Scan via fluxmonkey.com']; T,OP,X='Buchla200:TL072','Buchla200:OPTO_TAP','Buchla200:LF13331'
def new(f,t):
    global s,W,V,G,R,C,CP,Z,L; s=Sheet(P,f'/{rid}/{sid[f]}','"A3"',f'Buchla 292C Quad Lopass Gate: {t}',CM,'2026-12-24'); W=s.w; V=s.pwr; G=lambda t,x,y,a=0:s.glabel(t,x,y,a,'passive'); R,C,CP,Z,L=[(lambda r,v,p,q,_k=k,**kw:s.two(_k,r,v,p,q,**kw)) for k in('R','C','CP','Z','LED')]
def gnd(t,x,y,a=0): V('GND',x,y,a); s.text(f'({t})',x+3,y+1,1.2)
def section(c):
    k=c-1; r=lambda n:f'R{n+30*k}'; q=lambda n:f'C{n+5*k}'; half=k%2; pair=k//2; sic=lambda n:f'IC{n+2*pair}'; oic=lambda n:f'IC{n+3*pair}'; inv=f'IC{5+pair}'
    new(f'section{c}',f'section {c}'); s.text('A  LOCAL AND REMOTE CONTROL VOLTAGE',14,16,1.7,True); s.text('B  AUDIO INPUT',14,108,1.7,True); s.text('C  VACTROL FILTER / GATE',150,14,1.7,True); s.text('D  OUTPUTS',256,40,1.7,True); s.text('E  MODE SELECT',110,128,1.7,True); s.text('F  MODE LEDS',238,148,1.7,True)
    # analog switches: section 1 uses pins 1-3 and 6-8, section 2 the mirror half (14-16 and 9-11)
    def sw(ic,kind,x,y,first,ctl): # first = pin (in section 1's numbers) that must be on the left
        u={('a',0):1,('b',0):2,('a',1):4,('b',1):3}[kind,half]; m={2:15,3:14,1:16,7:10,6:11,8:9} if half else {i:i for i in range(9)}
        left={1:'2',2:'6',3:'10',4:'15'}[u]; s.place(X,ic,'LF13331',x,y,mirror='' if str(m[first])==left else 'y',unit=u,rp=(x,y-7,'c'),vp=(x,y-5,'c')); G(ctl,x,y+4,270)
    op=lambda ic,x,y,i:s.op(T,ic,'TL082',x,y,inv=i,unit=1+half)
    s.jack(f'J{c}1','CV IN (panel)',18,36); W((18,36),(24,36)); R(r(4),'100k',(24,36),(38,36)); W((38,36),(56,36),(56,66)); W((22,36),(22,48),(24,48)); R(r(3),'470k',(24,48),(38,48)); C(q(1),'.002uF',(40,48),(54,48)); W((38,48),(40,48)); W((54,48),(56,48))
    s.pot(r(1),'10k',28,66,'R'); V('+15V',28,63); V('GND',28,69); W((31,66),(34,66)); R(r(2),'150k',(34,66),(48,66)); W((48,66),(66,66)); sw(sic(1),'b',72,66,7,'LOCAL ENABLE'); W((78,66),(100,66))
    s.jack(f'J{c}4','P12-11  REMOTE CV' if c==1 else 'P12  REMOTE CV',62,24); W((62,24),(68,24)); R(r(6),'100k',(68,24),(82,24)); W((82,24),(98,24),(98,66)); W((66,24),(66,38)); R(r(5),'470k',(66,38),(80,38)); C(q(2),'.002uF',(82,38),(96,38)); W((80,38),(82,38)); W((96,38),(98,38))
    op(oic(9),106,68,True); W((100,70),(96,70),(96,74)); R(r(7),'10k',(96,74),(96,88)); gnd('Q',96,88)
    W((98,47),(107,47)); W((104,47),(104,44),(110,44)); s.pot(r(8),'20k trim',110,47,'L'); W((110,50),(110,52),(114,52)); R(r(9),'33k',(114,52),(128,52)); W((128,52),(152,52),(152,56),(156,56))
    R(r(10),'4.7k',(136,30),(136,44)); W((136,44),(136,52)); Z(f'D{c}','1N5228B',(146,44),(146,30)); W((146,44),(146,52)); W((136,30),(136,26),(160,26),(160,28)); W((146,30),(146,26)); gnd('N',160,28)
    W((112,68),(116,68)); R(r(11),'470',(116,68),(130,68)); W((130,68),(132,68),(132,20),(182,20),(182,56),(172,56)); s.place(OP,f'VC{c}','dual vactrol',164,60,mirror='x',rp=(158,51,'left'),vp=(164,51,'left'),note='type not given on the original')
    s.jack(f'J{c}2','SIGNAL IN (panel)',18,120); W((18,120),(50,120)); s.jack(f'J{c}5','P12  SIGNAL IN',18,136); W((18,136),(26,136)); s.place('Switch:SW_SPST',f'S{c}2','contact in the input jack',30,136,rp=(30,143,'c'),vp=(30,145,'c'),note='opens when a plug goes into the panel jack'); W((34,136),(40,136),(40,120)); W((46,120),(46,124)); R(r(13),'100k',(46,124),(46,138)); gnd('Q',46,138)
    C(q(3),'1uF',(50,120),(64,120)); W((64,120),(82,120)); W((70,120),(70,124)); R(r(12),'100k',(70,124),(70,138),left=True); gnd('Q',70,138); op(oic(7),88,122,False); W((82,124),(80,124),(80,142)); W((80,136),(82,136)); R(r(14),'15k',(82,136),(96,136)); W((96,136),(100,136),(100,122)); W((94,122),(148,122)); W((148,122),(148,64),(156,64))
    R(r(15),'15k',(80,142),(80,156)); W((80,156),(80,166),(84,166)); sw(sic(1),'a',90,166,2,f'GATE {c}'); W((96,166),(102,166),(102,168)); gnd('Q',102,168)
    W((164,68),(164,98)); C(f'C{100+c}','220pF',(164,98),(164,112),note='marked C3 on the original, like the 1 uF input capacitor'); V('GND',164,112); W((164,92),(168,92)); C(q(4),'.0047uF',(168,92),(182,92)); W((182,92),(196,92)); sw(sic(2),'a',202,92,3,f'LOPASS {c}'); W((208,92),(262,92))
    W((172,64),(240,64)); W((188,64),(188,60)); R(r(16),'10k',(188,60),(188,46)); W((188,46),(188,40),(194,40)); sw(sic(2),'b',200,40,7,f'GATE {c}'); W((206,40),(210,40),(210,42)); gnd('Q',210,42)
    W((220,64),(220,60)); C(q(5),'910pF',(220,60),(220,46)); W((232,64),(232,60)); R(r(26),'4.7M',(232,60),(232,46)); W((220,46),(220,42),(232,42),(232,46)); W((226,42),(226,40)); gnd('Q',226,40,180)
    op(oic(8),246,66,False); W((240,68),(236,68),(236,72)); R(r(25),'10k',(236,72),(236,86),left=True); W((236,86),(236,92)); W((252,66),(268,66)); W((262,50),(262,66),(262,92)); W((262,50),(268,50)); R(r(28),'100',(268,50),(282,50)); s.jack(f'J{c}6','P12  SIGNAL OUT',282,50,'R'); R(r(27),'1k',(268,66),(282,66)); s.jack(f'J{c}3','SIGNAL OUT (panel)',282,66,'R'); W((262,80),(268,80)); R(r(29),'33k',(268,80),(282,80)); G('SUM BUS',282,80)
    s.jack(f'J{c}7','P12-2  GATE' if c==1 else 'P12  GATE',120,140); W((120,140),(126,140)); R(r(19),'1k',(126,140),(140,140)); W((140,140),(176,140)); G(f'GATE {c}',176,140); W((150,140),(150,144)); R(r(17),'1M',(150,144),(150,158),left=True); V('GND',150,158)
    p=s.place('Switch:SW_SP3T',f'S{c}1','GATE / centre / LOPASS',124,180,rp=(124,186,'c'),vp=(124,188,'c')); s.nc(p['2']); W((120,180),(118,180)); G('LOCAL ENABLE',118,180,180); W((128,178),(134,178)); R(r(18),'100k',(134,178),(148,178)); W((148,178),(160,178),(160,140)); W((128,182),(132,182),(132,192),(134,192)); R(r(22),'100k',(134,192),(148,192)); W((148,192),(222,192),(222,140))
    s.jack(f'J{c}8','P12-9  LOPASS' if c==1 else 'P12  LOPASS',194,140); W((194,140),(200,140)); R(r(20),'1k',(200,140),(214,140)); W((214,140),(236,140)); G(f'LOPASS {c}',236,140); W((230,140),(230,144)); R(r(21),'1M',(230,144),(230,158),left=True); V('GND',230,158)
    for y,n,l,u,d in((164,23,'GATE',4 if half else 2,3+2*c),(184,24,'LOPASS',5 if half else 3,4+2*c)):
        s.place('74xx:74LS05',inv,'74LS05',256,y,unit=u,rp=(256,y+6,'c'),vp=(256,y+8,'c')); G(f'{l} {c}',250,y,180); R(r(n),'470',(264,y),(278,y)); W((262,y),(264,y)); L(f'D{d}',l,(294,y),(280,y)); W((278,y),(280,y)); W((294,y),(300,y),(300,y-2)); V('+5V',300,y-2)
    s.write(f'{OUT}/section{c}.kicad_sch')
for c in(1,2,3,4): section(c)
new('shared','sum, remote switch and supply'); s.text('SUM OUTPUT',14,18,1.7,True); s.text('SPARE AMPLIFIER (no resistor values on the original)',130,18,1.7,True); s.text('REMOTE / LOCAL SWITCH (one switch, two poles)',14,84,1.7,True); s.text('SUPPLY (not on the original)',150,84,1.7,True); s.text('IC SUPPLIES (not on the original)',14,146,1.7,True)
G('SUM BUS',30,34,180); W((30,34),(54,34)); s.op(T,'IC13','TL082',60,36,inv=False,unit=2); W((54,38),(52,38),(52,50)); R('R124','10k',(36,50),(50,50)); W((50,50),(54,50)); W((36,50),(30,50),(30,52)); gnd('Q',30,52); R('R125','30k',(54,50),(68,50)); W((68,50),(72,50),(72,36)); W((66,36),(78,36)); R('R126','1k',(78,36),(92,36)); s.jack('J51','ALL OUT',92,36,'R')
W((140,36),(140,34),(142,34)); R('R30','no value',(142,34),(156,34)); W((156,34),(164,34)); W((140,36),(140,48),(142,48)); R('R90','no value',(142,48),(156,48)); W((156,48),(160,48),(160,38),(164,38)); W((140,36),(134,36),(134,38)); V('GND',134,38); s.op(T,'IC13','TL082',170,36,inv=True,unit=1); W((160,34),(160,24),(164,24)); R('R60','no value',(164,24),(178,24)); W((178,24),(182,24),(182,36),(176,36))
def spdt(ref,x,y,a,b,m): p=s.place('Switch:SW_SPDT',ref,'REMOTE / LOCAL',x,y,mirror=m,rp=(x,y+6,'c'),vp=(x,y+8,'c')); return p
p=spdt('S51',50,104,0,0,'y'); W((46,102),(40,102),(40,100)); V('+5V',40,100); W((46,106),(40,106),(40,108)); V('GND',40,108); W((54,104),(66,104)); R('R123','470',(70,104),(84,104)); W((66,104),(70,104)); s.jack('J52','P12-26  REMOTE ENABLE (low)',84,104,'R'); W((66,104),(66,110)); R('R122','470',(66,110),(66,124),left=True); L('D13','LOCAL',(66,124),(66,138)); V('GND',66,138)
p=spdt('S52',100,124,0,0,''); W((104,122),(110,122),(110,120)); V('GND',110,120,180); W((104,126),(116,126),(116,124)); V('+5V',116,124); W((96,124),(92,124)); G('LOCAL ENABLE',92,124,180)
for i,(j,n,a) in enumerate((('J53','+15V',0),('J54','GND',0),('J55','-15V',180),('J56','+5V',0))): y=98+12*i; s.jack(j,'0V' if n=='GND' else n,170,y); W((170,y),(186,y)); V(n,186,y,a)
for i in range(7):
    x=24+24*i; o=s.place(T,f'IC{7+i}','TL082',x,162,unit=3,rp=(x+3,161,'left'),vp=(x+3,163,'left')); up=o['8'][1]<o['4'][1]; V('+15V',*o['8'],0 if up else 180); V('-15V',*o['4'],180 if up else 0)
for i in range(4):
    x=24+34*i; o=s.place(X,f'IC{1+i}','LF13331',x,200,unit=5,rp=(x+6,199,'left'),vp=(x+6,201,'left')); up=o['13'][1]<200; V('+15V',*o['13'],0 if up else 180); s.nc(o['12']); V('-15V',*o['4'],180 if up else 0); x5,y5=o['5']; W((x5,y5),(x5-6,y5),(x5-6,y5+2)); V('GND',x5-6,y5+2)
for i in range(2):
    x=164+30*i; o=s.place('74xx:74LS05',f'IC{5+i}','74LS05',x,200,unit=7,rp=(x+6,199,'left'),vp=(x+6,201,'left')); V('+5V',*o['14']); V('GND',*o['7'])
s.write(f'{OUT}/shared.kicad_sch')
s=Sheet(P,'/'+rid,'"A4"','Buchla 292C Quad Lopass Gate',CM,'2026-12-24'); s.uuid=rid; s.text('ALL SHEETS',16,18,2,True)
for i,(t,f) in enumerate(SH): s.subsheet(t,f+'.kicad_sch',16+68*(i%3),26+28*(i//3),58,14,sid[f],i+2)
s.text('''NOTES
The original shows one section ("section C") and says it repeats 3 times. It is section 1 here, with the original numbers.
Further sections add 30 to R and 5 to C, which fits "R's 120, C's 20" and the spare R30, R60 and R90.
Which half of which IC serves sections 2 to 4 is a choice made here. The pins of section 1 are the original's.
The original marks two capacitors C3. The 1 uF one keeps it; the 220 pF one is C101 to C104.
Supply wiring is not on the original. Pin 12 of the LF13331 (disable) is left open.
"O", "Q" and "N" (three separate 0 V wires) are one net, GND. All J, S and LED numbers are added.
IC5 and IC6 read "74LS05". Fit a 74HC05 instead: see the PDF. Two inverters in each are unused; tie their inputs to 0 V.''',16,96,1.6)
s.write(f'{OUT}/{P}.kicad_sch'); project(OUT,P,'',[[rid,""]]+[[sid[f],t] for t,f in SH])
