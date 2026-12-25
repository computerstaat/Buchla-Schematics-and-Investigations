import sys,os; sys.path.insert(0,os.environ.get('KISCH',os.path.dirname(os.path.abspath(__file__))))
from kisch import *
from kisch import _box,CUSTOM
S16=(4,4,{'16':('VCC',0,-8),'8':('GND',0,8)}); S14=(4,4,{'14':('VCC',0,-8),'7':('GND',0,8)}); S5=(4,4,{'5':('VCC',0,-8),'10':('GND',0,8)})
_box('MC7493P',[(8,8,{'14':('C1',-12,-6),'1':('C2',-12,-2),'2':('R',-12,2),'3':('R',-12,6),'12':('A',12,-6),'9':('B',12,-2),'8':('C',12,2),'11':('D',12,6)}),S5])
_box('MC7492P',[(8,8,{'14':('C1',-12,-6),'1':('C2',-12,-2),'6':('R',-12,2),'7':('R',-12,6),'12':('A',12,-6),'11':('B',12,-2),'9':('C',12,2),'8':('D',12,6)}),S5])
_box('MC7490P',[(8,12,{'14':('C1',-12,-10),'1':('C2',-12,-6),'2':('R0',-12,-2),'3':('R0',-12,2),'6':('R9',-12,6),'7':('R9',-12,10),'12':('A',12,-10),'9':('B',12,-6),'8':('C',12,-2),'11':('D',12,2)}),S5])
_box('MC838P',[(8,8,{'1':('C0',-12,-6),'4':('Q1',12,-6),'11':('Q2',12,-2),'9':('Q3',12,2),'6':('Q4',12,6)}),S14])
_box('AM93L01',[(40,8,{'15':('A0',-44,-6),'14':('A1',-44,-2),'1':('A2',-44,2),'2':('A3',-44,6),**{p:(str(i),-36+8*i,12) for i,p in enumerate(('13','12','11','10','9','3','4','5','6','7'))}}),S16])
_box('AM9312',[(36,8,{**{p:(f'I{i}',-28+8*i,-12) for i,p in enumerate(('1','2','3','4','5','6','7','9'))},'11':('S0',-24,12),'12':('S1',-16,12),'13':('S2',-8,12),'10':('~{E}',-40,0),'15':('Z',40,-4),'14':('~{Z}',40,4)}),S16])
_box('AM93L18',[(8,20,{**{p:(f'~{{I{7-i}}}',-12,-16+4*i) for i,p in enumerate(('4','3','2','1','13','12','11','10'))},'5':('~{EI}',-12,16),'9':('~{A0}',12,-16),'7':('~{A1}',12,-12),'6':('~{A2}',12,-8)}),S16])
_box('MK1007P',[(10,20,{'15':('D1',-14,-16),'10':('D2',-14,-10),'6':('D3',-14,-4),'3':('D4',-14,2),'11':('C',-14,8),'14':('RE1',-14,12),'13':('Q1',14,-16),'7':('Q2',14,-10),'4':('Q3',14,-4),'1':('Q4',14,2),'9':('RE2',14,8),'5':('RE3',14,12),'2':('RE4',14,16)}),(4,4,{'16':('VSS',0,-8),'8':('VDD',-2,8),'12':('VGG',2,8)})])
_box('MC1800P',[(6,10,{**{p:('',-10,-8+4*i) for i,p in enumerate(a)},b:('~{}',10,0)}) for a,b in((('9','10','11','12','13'),'8'),(('5','4','3','2','1'),'6'))]+[S14])
_box('MC4035P',[(8,10,{'1':('D0',-12,-8),'3':('D1',-12,-4),'5':('D2',-12,0),'7':('D3',-12,4),'2':('G',-12,8),'14':('Q0',12,-8),'12':('Q1',12,-4),'11':('Q2',12,0),'9':('Q3',12,4),'6':('~{E}',12,8)}),(4,4,{'4':('VCC',0,-8),'10':('GND',0,8)})])
_box('MC4012P',[(8,8,{'12':('~{C}',-12,-4),'10':('DS',-12,0),'1':('MC',-12,4),'9':('Q0',12,-6),'6':('Q1',12,-2),'4':('Q2',12,2),'2':('Q3',12,6)}),S14])
_box('MC852PS',[(8,8,{a:('J',-12,-4),'1':('T',-12,0),b:('K',-12,4),e:('S',0,-12),c:('Q',12,-4),d:('~{Q}',12,4)}) for a,b,c,d,e in(('3','2','6','5','4'),('11','12','8','9','10'))]+[S14])
CUSTOM['Buchla200:SP384A']=rename(libsym('74xx','74LS32'),'74LS32','SP384A',{'1':'4','2':'5','3':'3','4':'6','5':'7','6':'8','9':'9','10':'10','8':'14','12':'11','13':'12','11':'13','14':'1','7':'2'})
P='buchla-237'; OUT=sys.argv[1]; os.makedirs(OUT,exist_ok=True); rid=str(uuid.uuid5(NS,P)); A='Buchla200:uA741'; TALL='"User" 420 380'
SH=[('Keys and diodes','p1'),('Clock and counters','p2'),('Note scan','p3'),('Velocity memory','p4'),('New key logic','p5'),('Link between the boards','p6'),('Voice distributor','p7'),('Keyboard voltage','p8'),('All-notes outputs','p9'),('Voice 1','p10'),('Voice 2','p11'),('Voice 3','p12'),('Presets 1 to 3','p13'),('Presets 4 to 6','p14'),('Preset voltages and pressure','p15'),('Supply pins','p16')]
sid={f:str(uuid.uuid5(NS,P+f)) for _,f in SH}
K=lambda p,*a:' '.join(f'{p}{i}' for x,y in a for i in range(x,y+1))
unsure({'IC40 IC41':'NOT on the drawings. The new analog board needs the note and octave numbers inverted, but the encoder drawing shows them straight. These seven inverters are my addition',
 'R105':'no value on the drawing. 1.5k fits the zero point set by R106 and gives .25 V per key',
 'R102':'very faint, read as 10.8k. That also fits the arithmetic',
 'PC801':'the drawing connects it to +15, but then the pressure output stays at 0. I used -15',
 'C3':'the strobe must end within one step (85 us). In simulation .01 uF gives about 50 to 85 us, depending on IC2. If keys are missed, try .0022 uF', 'IC2':'three of the four gates are drawn as NOR. The SP384A is an OR gate and the circuit needs OR. Supply pins 1 and 2 are a guess',
 K('IC',(9,10)):'which key contact goes to which chip, and the order of the octaves, follow from the logic, not from a label',
 'IC106 IC113 IC313 IC513':'I could not find the MC4035 data. Open collector outputs are assumed, the circuit only works that way',
 'IC118':'I could not find the MC4012 data. The order of the outputs is assumed to be 9, 6, 4, 2',
 'IC103 IC110 IC310 IC510':'pins 6 and 7 are not on the drawing. They must be at 0 V for the chip to count',
 'IC115 IC104':'the voltage offset is meant to be trimmed with an extra resistor, by hand (note on the drawing)',
 K('SW',(801,806)):'"Switchcraft", no type number','LA801 LA802 LA803 LA804 LA805 LA806':'no lamp type on the drawing',
 'J104 J105':'the drawing does not name these two inputs'})
def new(f,t,d=2,paper='"A3"'):
    global s,W,V,G,R,C,CP,D; s=Sheet(P,f'/{rid}/{sid[f]}',paper,f'Buchla 237 Keyboard: {t}',[{1:'Buchla drawing B2370-1, 10-1-71',2:'Buchla drawing B2370-2a, 8-15-71',3:'Buchla drawing B2370-3a, 12-12-71',4:'Buchla drawing B2370-4, 10-30-71',5:'Buchla drawings B2370-1, -2a, -3a and -4'}[d],'Scan via fluxmonkey.com'],'2026-12-25'); W=s.w; V=s.pwr; G=lambda t,x,y,a=0:s.glabel(t,x,y,a,'passive'); R,C,CP,D=[(lambda r,v,p,q,_k=k,**kw:s.two(_k,r,v,p,q,**kw)) for k in('R','C','CP','D')]
def end(f): s.write(f'{OUT}/{f}.kicad_sch')
head=lambda t,x,y=14:s.text(t,x,y,1.7,True); gnd=lambda x,y:V('GND',x,y); neg=lambda x,y:V('-15V',x,y,180)
T={'00':('74xx:74LS00','MC7400P'),'46':('74xx:74LS00','MC846P'),'10':('Buchla200:MC1810P','MC1810P'),'84':('Buchla200:SP384A','SP384A'),'36':('74xx:74LS04','MC836P'),'40':('74xx:74LS04','MC840P'),'20':('74xx:74LS04','MC1820P')}
def st(p,t,L=4,v=0): # short wire with a label or a supply; L<0 left, v: vertical, down if positive
    q=(p[0],p[1]+v) if v else (p[0]+L,p[1]); W(p,q)
    if t=='0': gnd(*q)
    elif t[0] in '+-': V(t+'V',*q,180 if t[0]=='-' or v>0 else 0)
    else: G(t,*q,(270 if v>0 else 90) if v else (180 if L<0 else 0))
def gate(ic,ty,u,x,y,ins=None,out=None):
    l,v=T[ty]; p=s.place(l,f'IC{ic}',v,x,y,unit=u,rp=(x-2,y-6,'c'),vp=(x-2,y+6,'c'))
    if ty in('20','40','36'):
        if ins: st((x-6,y),ins,-4)
    elif isinstance(ins,str):
        W((x-6,y-2),(x-8,y-2)); W((x-8,y-2),(x-8,y)); W((x-8,y),(x-8,y+2)); W((x-8,y+2),(x-6,y+2)); st((x-8,y),ins,-4)
    elif ins: [t and st((x-6,y+e),t,-4) for e,t in zip((-2,2),ins)]
    if out: st((x+6,y),out,4)
    return p
def box(l,r,x,y,u=1,dx=0,dy=-10,v=None): return s.place('Buchla200:'+l,r,v or l,x,y,unit=u,rp=(x+dx,y+dy-2,'left'),vp=(x+dx,y+dy,'left'))
def L(p,**k): # labels at pins
    for n,t in k.items(): q=p[n[1:]]; st(q,t,-4 if n[0]=='l' else 4)
pnp=lambda r,x,y,v='2N4248':s.place('Device:Q_PNP_EBC',r,v,x,y,mirror='x',rp=(x+5,y-1,'left'),vp=(x+5,y+1,'left'))
npn=lambda r,x,y,v:s.place('Device:Q_NPN_EBC',r,v,x,y,rp=(x+5,y-1,'left'),vp=(x+5,y+1,'left'))
N12=['C','C#','D','D#','E','F','F#','G','G#','A','A#','B']; DOWN=[f'OCT {i} DOWN' for i in range(1,5)]; REST=[f'OCT {i} UP' for i in range(1,5)]
# ---- keys
new('p1','keys and diodes',1)
for k in range(37):
    x=14+76*(k//10); y=24+19*(k%10); o,n=divmod(k,12); W((x+10,y),(x+12,y)); G('NOTE '+N12[n],x+10,y,180); D(f'D{k+1}','1N457',(x+28,y),(x+12,y)); s.place('Switch:SW_SPDT',f'S{k+1}',f'{N12[n]}{o+1}',x+34,y,rp=(x+34,y-6,'c'),vp=(x+34,y+7,'c')); W((x+28,y),(x+30,y)); W((x+38,y-2),(x+42,y-2)); G(REST[o],x+42,y-2); W((x+38,y+2),(x+42,y+2)); G(DOWN[o],x+42,y+2)
end('p1')
# ---- encoder
new('p2','clock and counters',2,TALL); head('A  CLOCK',14); head('B  COUNTERS: 80 STEPS, 12 NOTES PER OCTAVE',14,110)
gate(1,'00',1,60,30,'OSC','OSC 2'); gate(1,'00',4,60,54,('OSC 4','OSC 2'),'CLOCK'); gate(1,'00',3,60,78,('STOP','CLOCK'),'OSC 4')
gate(1,'00',2,120,30,'CLOCK'); W((126,30),(130,30)); R('R2','680',(130,30),(144,30)); W((144,30),(150,30)); W((150,30),(156,30)); G('OSC',156,30); W((150,30),(150,54),(144,54)); R('R1','330',(130,54),(144,54)); W((130,54),(126,54)); C('C1','.047uF',(112,54),(126,54)); W((112,54),(108,54)); G('CLOCK',108,54,180)
gate(3,'46',3,130,78,'CLOCK','NOT CLOCK'); head('STROBE IN EACH STEP',196); gate(2,'84',2,240,30); W((234,28),(230,28)); W((230,28),(224,28)); R('R4','10k',(210,28),(224,28),below=True); W((210,28),(206,28),(206,32)); gnd(206,32); W((230,28),(230,18),(234,18)); C('C3','.01uF',(234,18),(248,18)); W((248,18),(254,18),(254,30)); W((246,30),(254,30)); W((254,30),(260,30)); W((234,32),(230,32),(230,50)); G('CLOCK',206,50,180); W((206,50),(210,50)); C('C2','220pF',(210,50),(224,50)); W((224,50),(230,50)); W((230,50),(230,54)); R('R3','10k',(230,54),(230,68)); gnd(230,68); G('DATA STROBE',260,30)
p=box('MC7493P','IC11',60,140,dx=-7); L(p,l14='OCT 2',l1='CLOCK',l2='RESET',l3='RESET',r12='OCT 4',r9='NOTE 1',r8='NOTE 2',r11='STEP 4')
p=box('MC7492P','IC12',150,140,dx=-7); L(p,l14='OCT 1',l1='NOTE 2',l6='RESET',l7='RESET',r12='OCT 2',r11='NOTE 4',r9='NOTE 8',r8='OCT 1')
p=box('MC838P','IC13',236,140,dx=-7); L(p,l1='STEP 4',r4='STEP 8',r11='STEP 16',r9='STEP 32'); W(p['6'],(252,146),(252,154)); W((252,154),(252,160))
C('C6','.01uF',(238,160),(252,160)); W((238,160),(230,160)); W((230,160),(216,160)); W((230,160),(230,162)); R('R8','10k',(230,162),(230,176)); gnd(230,176); W((216,160),(208,160)); R('R7','4.7k',(194,160),(208,160)); W((194,160),(190,160)); V('+5V',190,160); W((216,160),(216,196),(212,196)) ; G('RESET IN',212,196,180); gate(4,'10',2,244,196,'RESET IN','RESET')
s.text('''One step is one clock period. After 80 steps output Q4 of IC13 falls. C6 passes
that as a short low pulse, and IC4 makes the reset pulse from it.
NOTE 1, 2, 4, 8 count 0 to 11 (C to B), OCT 1, 2, 4 count the octaves.
STEP 4 to 32 are only used for the binary output.''',14,176,1.4); end('p2')
new('p3','note scan',2,TALL); head('C  NOTE DRIVERS: ONE NOTE LINE AT A TIME GOES LOW',14); head('D  OCTAVE SELECTORS',14,130)
p=box('AM93L01','IC8',96,50,dx=-39); L(p,l15='NOTE 1',l14='NOTE 2',l1='NOTE 4',l2='NOTE 8'); [st(p[q],'NOTE '+N12[i],0,4) for i,q in enumerate(('13','12','11','10','9','3','4','5'))]; [s.nc(p[q]) for q in('6','7')]
p=box('AM93L01','IC7',220,50,dx=-39); L(p,l15='NOTE 1',l14='NOTE 2',l1='NOTE 4',l2='NOT NOTE 8'); [st(p[q],'NOTE '+N12[8+i],0,4) for i,q in enumerate(('13','12','11','10'))]; [s.nc(p[q]) for q in('9','3','4','5','6','7')]
gate(4,'10',1,96,96,'NOTE 8','NOT NOTE 8')
for y,ic,pins_ in((170,'IC9','1 2 3 4 5 6 7'.split()),(236,'IC10','1 2 3 4 5 6'.split())):
    p=box('AM9312',ic,130,y,dx=14,dy=-2); L(p,l10='0'); [st(p[q],t,0,4) for q,t in(('11','OCT 1'),('12','OCT 2'),('13','OCT 4'))]
    if ic=='IC9': L(p,r15='KEY CLOSED'); s.nc(p['14']); s.nc(p['9'])
    else: L(p,r14='KEY LEFT TOP'); [s.nc(p[q]) for q in('15','7','9')]
    for i,q in enumerate(pins_): st(p[q],f'{ic[2:]}I{i}',0,-4)
for ic,srcs,ins,y0 in((9,[(6,6),(5,1),(5,2),(5,3),(5,6),(5,5),(5,4)],DOWN,140),(10,[(6,3),(6,2),(6,1),(6,4),(6,5),(3,4)],REST,140)):
    X=208 if ic==9 else 262
    for i,(c,u) in enumerate(srcs):
        y=y0+16*i; n=ins[i] if i<4 else None
        if c==3: gate(3,'46',4,X,y,None,f'{ic}I{i}'); W((X-6,y-2),(X-8,y-2)); W((X-8,y-2),(X-8,y)); W((X-8,y),(X-8,y+2)); W((X-8,y+2),(X-6,y+2)); s.nc((X-8,y)); continue
        gate(c,'40',u,X,y,n,f'{ic}I{i}'); n or s.nc((X-6,y))
end('p3')
new('p4','velocity memory',2,TALL); head('E  THE LAST 7 SCANS OF EVERY KEY (80 bits per row)',14); head('F  HOW LONG AGO DID THE KEY LEAVE THE TOP CONTACT?',160)
p=box('MK1007P','IC15',60,60,dx=-9,dy=-22); L(p,l15='KEY CLOSED',l10='KEY LEFT TOP',l6='AGO 1',l3='AGO 2',l11='CLOCK',l14='0',r13='CLOSED BEFORE',r7='AGO 1',r4='AGO 2',r1='AGO 3')
p=box('MK1007P','IC16',60,130,dx=-9,dy=-22); L(p,l15='AGO 6',l10='AGO 3',l6='AGO 4',l3='AGO 5',l11='CLOCK',l14='0',r13='AGO 7',r7='AGO 4',r4='AGO 5',r1='AGO 6')
for y in(60,130): W((74,y+8),(78,y+8),(78,y+12)); W((74,y+12),(78,y+12)); W((78,y+12),(78,y+16)); W((74,y+16),(78,y+16)); W((78,y+16),(78,y+20)); gnd(78,y+20)
p=box('AM93L18','IC14',200,60,dx=-7,dy=-22); L(p,l4='AGO 1',l3='AGO 2',l2='AGO 3',l1='AGO 4',l13='AGO 5',l12='AGO 6',l11='AGO 7',l5='0'); s.nc(p['10'])
for q,t,r,j,y in(('9','NOT VEL 1',19,'S4-12',44),('7','NOT VEL 2',18,'S4-13',48),('6','NOT VEL 4',17,'S4-14',52)): L(p,**{'r'+q:t})
for i,(t,r,j) in enumerate((('NOT VEL 1',19,12),('NOT VEL 2',18,13),('NOT VEL 4',17,14))): y=110+14*i; G(t,180,y,180); W((180,y),(182,y)); R(f'R{r}','68',(182,y),(196,y)); W((196,y),(204,y)); s.jack(f'J{100+0+j+400}',f'S4-{j}',204,y,'R')
s.text('''A key takes a while to go from its top contact to its bottom contact. The registers
remember, for each key, in which of the last scans it was away from the top contact.
IC14 finds the most recent scan in which the key was still at the top.
000 = one scan ago (fast), 111 = more than seven scans ago (slow).''',14,180,1.4); end('p4')
new('p5','new key logic',2,TALL); head('G  NEW KEY, RELEASED KEY',14); head('H  TRANSFER PULSE, 2 ms',14,110); head('I  ANY KEY HELD',14,190)
gate(3,'46',1,50,40,('KEY CLOSED','DATA STROBE'),'NOT CLOSED STROBE'); gate(3,'46',2,50,70,('DATA STROBE','CLOSED BEFORE'),'NOT BEFORE STROBE')
gate(4,'10',4,140,40,('NOT CLOSED STROBE','CLOSED BEFORE'),'NEW KEY'); gate(4,'10',3,140,70,('NOT BEFORE STROBE','KEY CLOSED'),'KEY RELEASED'); gate(2,'84',3,220,54,('NEW KEY','KEY RELEASED'),'NEW DATA')
for t,r,j,x in(('NEW DATA',9,1,196),('KEY CLOSED',10,11,196)): y=90 if r==9 else 104; G(t,x,y,180); W((x,y),(x+2,y)); R(f'R{r}','68',(x+2,y),(x+16,y)); W((x+16,y),(x+24,y)); s.jack(f'J{500+j}',f'S4-{j}',x+24,y,'R')
G('NEW KEY',30,150,180); W((30,150),(34,150)); C('C5','220pF',(34,150),(48,150)); W((48,150),(56,150)); W((56,150),(66,150)); R('R6','10k',(56,154),(56,168)); W((56,150),(56,154)); gnd(56,168); gate(2,'84',1,72,148); W((66,146),(62,146),(62,130)); W((62,130),(54,130)); R('R5','10k',(40,130),(54,130)); W((40,130),(36,130),(36,134)); gnd(36,134); W((62,130),(66,130)); CP('C4','.47uF tant.',(80,130),(66,130)); W((80,130),(86,130),(86,148)); W((78,148),(86,148)); W((86,148),(92,148)); G('TRANSFER',92,148)
gate(2,'84',4,170,148,('TRANSFER','INHIBIT'),'STOP'); G('INHIBIT',210,148,180); W((210,148),(214,148)); s.jack('J504','S4-4 INHIBIT',214,148,'R')
p=box('MC852PS','IC17',60,224,1,dx=-7,dy=14,v='MC852P'); L(p,l1='RESET'); st(p['3'],'0',-18); st(p['2'],'+5',-26); st(p['4'],'NOT CLOSED STROBE',0,-4); W(p['6'],(108,220)); W(p['5'],(108,228)); q=box('MC852PS','IC17',120,224,2,dx=-7,dy=14,v='MC852P'); L(q,l1='RESET',r9='NOT SUSTAIN'); st(q['10'],'NOT CLOSED STROBE',0,-4); s.nc(q['8'])
s.text('''Each closed key sets both flip-flops when the scan passes it. The reset pulse at the
start of a scan clears the first one, and one scan later the second one.
So NOT SUSTAIN is low while at least one key is held.''',160,206,1.4); end('p5')
new('p6','link between the boards',5); head('J  BINARY KEY NUMBER FOR A COMPUTER, SOCKET S4',14); head('K  INVERTERS (added here, not on the drawings)',190)
for i,(t,u,r,j,n) in enumerate((('NOTE 1',1,11,8,'1'),('NOTE 2',2,12,6,'2'),('STEP 4',3,13,5,'4'),('STEP 8',6,14,2,'8'),('STEP 16',4,15,7,'16'),('STEP 32',5,16,3,'32'))):
    y=36+26*i; gate(18,'36',u,60,y,t); R(f'R{r}','68',(70,y),(84,y)); W((66,y),(70,y)); W((84,y),(92,y)); s.jack(f'J{500+j}',f'S4-{j} (value {n}, inverted)',92,y,'R')
for i,(t,c,u) in enumerate((('NOTE 1',40,1),('NOTE 2',40,2),('NOTE 4',40,3),('NOTE 8',40,4),('OCT 1',40,5),('OCT 2',40,6),('OCT 4',41,1))): gate(c,'36',u,240,32+20*i,t,'NOT '+t+('A' if t=='NOTE 8' else ''))
s.text('''The transistor switches on the next sheets add voltage when a bit is LOW. With the
plain numbers of the encoder the voltage would fall from key to key, in uneven steps.
With inverted numbers it rises by the same step for each key.''',14,206,1.4); end('p6')
# ---- analog board
new('p7','voice distributor',3); head('A  RING: ONE OUTPUT IS LOW, IT MOVES ON WITH EVERY NEW KEY',14); head('B  STROBES',180); head('C  NUMBER OF VOICES',14,130)
p=box('MC4012P','IC118',60,56,dx=-7); L(p,l12='TRANSFER',l10='RING IN',l1='0',r9='RING 1',r6='RING 2',r4='RING 3',r2='RING 4')
gate(116,'46',2,120,56,'TRANSFER','NOT TRANSFER')
for i,(u,a) in enumerate(((3,1),(1,2),(2,3),(4,4))):
    y=34+24*i; ins=('NOT TRANSFER',f'RING {a}') if u!=2 else (f'RING {a}','NOT TRANSFER')
    if u==4: ins=(f'RING {a}','NOT TRANSFER')
    gate(117,'10',u,220,y,ins,f'STROBE {a}')
for i,(a,r,lab) in enumerate(((4,120,'3'),(3,121,'2'),(2,122,'1'),(1,123,'4'))):
    y=136+14*i; G(f'RING {a}',204,y,180); W((204,y),(206,y)); R(f'R{r}','330',(206,y),(220,y)); W((220,y),(226,y)); s.two('LED',f'D{121+i}',f'"{lab}"',(240,y),(226,y)); W((240,y),(246,y)); 
    if i: W((246,y-14),(246,y))
V('+5V',246,136)
gate(116,'46',4,50,150,'RING 3','S7-10'); gate(116,'46',3,50,176,'RING 2','S7-9'); gate(119,'10',1,110,162,('S7-10','S7-9'),'RING FULL'); gate(116,'46',1,170-20,190,('RING FULL','RING 1'),'RING IN')
s.place('Switch:SW_SP3T','SW101','VOICES 1 / 2 / 3 / 4',60,210,rp=(60,200,'c'),vp=(60,202,'c')); W((56,210),(50,210),(50,214)); gnd(50,214); [st((64,y),t) for y,t in((208,'RING IN'),(210,'S7-9'),(212,'S7-10'))]
s.text('Fourth switch position: open, 4 voices (model 238).',80,220,1.4); end('p7')
new('p8','keyboard voltage',3,TALL); head('D  OCTAVES',14); head('E  NOTES, 1/12 OCTAVE STEPS',150); head('F  AMPLIFIERS, 6 V REFERENCE',14,150); head('G  TUNING, MODULATION AND CONSTANT 10 V',160,150)
W((24,40),(290,40)); W((160,30),(296,30))
Q=[(112,7,'19',11,None),(113,8,'19',3,None),(114,9,'19',2,None),(115,10,'20',3,None),(116,11,'20',2,None)]
def sw(q,x,y): s.place('Device:Q_NPN_EBC',f'Q{q}','2N3566',x-2,y,mirror='x',rp=(x+3,y-1,'left'),vp=(x+3,y+1,'left')); W((x,y+4),(x,y+8)); gnd(x,y+8); W((x-6,y),(x-9,y),(x-9,y+16)); G(f'B{q}',x-9,y+16,270)
for i,q in enumerate(range(112,117)): x=24+26*i; R(f'R{107+i}','4.99k .1%',(x,42),(x,56)); W((x,40),(x,42)); W((x,56),(x,62)); sw(q,x,66)
for i,(q,v) in enumerate(((117,'15k .1%'),(118,'15k .1%'),(119,'30k .5%'),(120,'60.4k 1%'))):
    x=160+34*i; r=112+2*i; R(f'R{r}',v,(x,44),(x,58),left=True); W((x,30),(x,44)); R(f'R{r+1}',v,(x+12,44),(x+12,58)); W((x+12,40),(x+12,44)); W((x,58),(x+12,58)); W((x+12,58),(x+12,62)); sw(q,x+12,66)
R('R106','6.81k 1%',(296,14),(296,28)); W((296,28),(296,30)); V('+15V',296,14); W((290,40),(290,44)); R('R102','10.8k',(290,44),(290,58)); W((290,58),(290,62)); V('+15V',290,62,180); W((290,40),(294,40)); G('SUM ALL',294,40); W((160,30),(154,30)); G('SUM NOTE',154,30,180)
g=[(119,'10',4,('NOT OCT 1','NOT OCT 4'),'B112'),(119,'10',3,'NOT OCT 4','B113'),(119,'10',2,('NOT OCT 1','NOT OCT 2'),'B114'),(120,'46',3,('NOT OCT 4','NOT OCT 2'),'B115'),(120,'46',4,('NOT OCT 4','NOT OCT 2'),'OCT 6-7'),(120,'46',1,'OCT 6-7','NOT OCT 6-7'),(120,'46',2,('NOT OCT 6-7','NOT OCT 1'),'B116'),(121,'46',4,'NOT NOTE 8A','B117'),(121,'46',3,('NOT NOTE 4','NOT NOTE 8A'),'B118'),(121,'46',2,'NOT NOTE 2','B119'),(121,'46',1,'NOT NOTE 1','B120')]
for i,(c,ty,u,a,b) in enumerate(g): gate(c,ty,u,36+48*(i%6),106+22*(i//6),a,b)
R('R104','15k 1%',(30,168),(30,182)); V('+15V',30,168); W((30,182),(30,186)); W((30,186),(30,188)); R('R103','10k 1%',(30,188),(30,202)); gnd(30,202); W((30,186),(40,186)); G('REF 6V',40,186)
for y,ic,sm,rf,v,o in((180,'IC122','SUM ALL','R101','2.4k','ALL V'),(224,'IC123','SUM NOTE','R105','1.5k (guess)','NOTE V')):
    s.op(A,ic,'uA741',96,y); st((90,y+2),'REF 6V',-4); W((90,y-2),(84,y-2)); W((84,y-2),(78,y-2)); G(sm,78,y-2,180); W((84,y-2),(84,y-14),(88,y-14)); R(rf,v,(88,y-14),(102,y-14)); W((102,y-14),(110,y-14),(110,y)); W((102,y),(110,y)); W((110,y),(114,y)); G(o,114,y)
s.op('Buchla200:uA741','IC124','N5556V',270,186); W((276,186),(284,186)); W((284,186),(290,186)); G('TUNE 10V',290,186); W((284,186),(284,170),(276,170)); R('R125','49.9k 1%',(262,170),(276,170)); W((262,170),(256,170),(256,184)); W((264,184),(256,184)); W((256,184),(246,184)); W((246,184),(218,184)); R('R126','3.3k',(246,186),(246,200)); W((246,184),(246,186)); gnd(246,200); R('R127','120k',(246,168),(246,182),left=True); W((246,182),(246,184)); V('-15V',246,168)
W((264,188),(258,188),(258,214)); W((258,214),(258,216)); R('R124','3.3k',(258,216),(258,230)); gnd(258,230); W((258,214),(190,214)); 
s.pot('R129','10k',190,206,'L'); W((190,209),(190,214)); W((190,203),(190,184)); W((190,184),(218,184)); W((187,206),(184,206)); R('R128','150k',(170,206),(184,206)); W((170,206),(166,206)); s.jack('J104','INPUT 1 (d.c.)',166,206)
s.pot('R131','50k',218,194,'L'); W((218,191),(218,184)); gnd(218,197); W((215,194),(212,194)); W((212,194),(212,224)); R('R132','33k',(198,224),(212,224)); W((198,224),(194,224)); CP('C101','4.7uF',(194,224),(180,224)); W((180,224),(176,224)); s.jack('J105','INPUT 2 (a.c.)',176,224)
W((190,184),(184,184)); R('R133','100k 1%',(170,184),(184,184)); W((170,184),(166,184)); W((166,184),(166,180),(163,180)); s.pot('R130','10k',160,180); V('GND',160,183); V('-15V',160,177); end('p8')
def hold(x,y,n,src,q,rg,rs,c,op,ro,rq,r15,rf,vq,v15,vf,top15,out,jn): # FET sample and hold with output amplifier
    ic,u=n; G('SAMPLE '+out[0],x,y,180); W((x,y),(x+2,y)); gate(ic,'20',u,x+8,y); W((x+14,y),(x+20,y)); W((x+20,y),(x+32,y)); R(rg,'1M',(x+20,y+4),(x+20,y+18),left=True); W((x+20,y),(x+20,y+4)); W((x+20,y+18),(x+20,y+22)); W((x+20,y+22),(x+38,y+22),(x+38,y+4)); G(src,x+16,y+22,180); W((x+16,y+22),(x+20,y+22))
    s.place('Device:Q_NJFET_SDG',q,'ITS3285',x+36,y,rp=(x+30,y-8,'c'),vp=(x+30,y-6,'c')); W((x+38,y-4),(x+38,y-8),(x+44,y-8)); R(rs,'100',(x+44,y-8),(x+58,y-8)); W((x+58,y-8),(x+64,y-8)); C(c,'.15uF poly.',(x+64,y-4),(x+64,y+10)); W((x+64,y-8),(x+64,y-4)); gnd(x+64,y+10); W((x+64,y-8),(x+84,y-8))
    s.op(A,op,'uA741',x+90,y-6,inv=False); 
    P2=(x+84,y-4); W(P2,(x+80,y-4)); W((x+80,y-4),(x+80,y+14)); W((x+80,y+14),(x+88,y+14)); R(rf,vf,(x+88,y+14),(x+102,y+14)); W((x+102,y+14),(x+120,y+14),(x+120,y-6)); W((x+96,y-6),(x+100,y-6)); R(ro,'220',(x+100,y-6),(x+114,y-6)); W((x+114,y-6),(x+120,y-6)); W((x+120,y-6),(x+126,y-6)); s.jack(jn[0],jn[1],x+126,y-6,'R')
    W((x+80,y+14),(x+80,y+18)); R(r15,v15,(x+80,y+18),(x+80,y+32)); 
    if top15=='+15': V('+15V',x+80,y+32,180)
    else: G(top15,x+80,y+32,270)
    if rq: W((x+80,y+14),(x+72,y+14)); W((x+72,y+14),(x+72,y+18)); R(rq,vq,(x+72,y+18),(x+72,y+32),left=True); gnd(x+72,y+32)
def velo(x,y,ic,op,b,d,stro,jn): # velocity latch and converter; b = number of the first resistor, in the order bits 1 2 4, r15 at -, r15 at +, rq at +, feedback, pulldown
    p=box('MC4035P',ic,x,y,dx=-7,dy=-12); L(p,l1='NOT VEL 1',l3='NOT VEL 2',l5='NOT VEL 4',l2=stro,r6='+5'); s.nc(p['7']); s.nc(p['9'])
    for i,(q,v) in enumerate((('14','220k'),('12','120k'),('11','62k'))): yy=p[q][1]; xx=x+18+20*i; W(p[q],(xx,yy)); R(f'R{b[i]}',v,(xx,yy),(xx+14,yy)); W((xx+14,yy),(x+76,yy))
    W((x+76,y-8),(x+76,y-4)); W((x+76,y-4),(x+76,y)); W((x+76,y-8),(x+84,y-8)); W((x+84,y-8),(x+94,y-8)); s.op(A,op,'uA741',x+100,y-6); W((x+84,y-8),(x+84,y-12)); R(f'R{b[3]}','68k',(x+84,y-26),(x+84,y-12),left=True); V('+15V',x+84,y-26); W((x+84,y-12),(x+90,y-12)); W((x+90,y-12),(x+90,y-18),(x+96,y-18)); R(f'R{b[6]}','68k',(x+96,y-18),(x+110,y-18)); W((x+110,y-18),(x+130,y-18),(x+130,y-6))
    W((x+94,y-4),(x+90,y-4)); W((x+90,y-4),(x+90,y+6)); W((x+90,y+6),(x+90,y+10)); R(f'R{b[5]}','68k',(x+90,y+10),(x+90,y+24),left=True); gnd(x+90,y+24); W((x+90,y+6),(x+96,y+6)); R(f'R{b[4]}','68k',(x+96,y+6),(x+110,y+6),below=True); W((x+110,y+6),(x+114,y+6)); V('+15V',x+114,y+6,180)
    W((x+106,y-6),(x+110,y-6)); D(d,'1N457',(x+110,y-6),(x+124,y-6)); W((x+124,y-6),(x+130,y-6)); W((x+130,y-6),(x+136,y-6)); s.jack(jn[0],jn[1],x+136,y-6,'R'); R(f'R{b[7]}','33k',(x+130,y-2),(x+130,y+12)); W((x+130,y-6),(x+130,y-2)); V('-5V',x+130,y+12,180)
def pulse(x,y,n,src,re,rb,q,node,d,r15,jn): # 15 V start pulse and held level
    G(src,x,y,180); W((x,y),(x+2,y)); gate(n[0],'20',n[1],x+8,y); W((x+14,y),(x+18,y)); R(rb,'22k',(x+18,y),(x+32,y)); W((x+32,y),(x+38,y)); W((x+38,y),(x+44,y)); R(re,'4.7k',(x+38,y-16),(x+38,y-2),left=True); W((x+38,y-2),(x+38,y)); V('+15V',x+38,y-16); pnp(q,x+48,y); W((x+50,y-4),(x+50,y-16)); V('+15V',x+50,y-16)
    W((x+50,y+4),(x+50,y+16)); W((x+50,y+16),(x+58,y+16)); s.jack(jn[0],jn[1],x+58,y+16,'R'); D(d,'1N457',(x+30,y+16),(x+44,y+16)); W((x+44,y+16),(x+50,y+16)); W((x+30,y+16),(x+22,y+16)); W((x+22,y+16),(x+14,y+16)); G(node,x+14,y+16,180); W((x+22,y+16),(x+22,y+20)); R(r15,'15k',(x+22,y+20),(x+22,y+34)); V('+15V',x+22,y+34,180)
def count(x,y,a,b,rst,c,rn,r5,mark): # 80 clock periods after the strobe, then a short low pulse
    p=box('MC7493P',a,x,y,dx=-7); s.nc(p['14']); s.nc(p['12']); s.nc(p['9']); s.nc(p['8']); L(p,l1='NOT CLOCK',l2=rst,l3=rst); q=box('MC7490P',b,x+44,y+4,dx=-7,dy=-14); W(p['11'],(x+16,y+6),(x+16,y-2),q['1']); L(q,l2=rst,l3=rst); s.nc(q['9']); s.nc(q['8']); st(q['11'],mark+' D'); st(q['14'],mark+' D',-4); W(q['6'],(x+28,y+10),(x+28,y+14)); W(q['7'],(x+28,y+14)); W((x+28,y+14),(x+28,y+16)); gnd(x+28,y+16)
    W(q['12'],(x+64,y-6)); C(c,'.0022uF',(x+64,y-6),(x+78,y-6)); W((x+78,y-6),(x+84,y-6)); W((x+84,y-6),(x+90,y-6)); G(mark,x+90,y-6); R(rn,'10k',(x+84,y-4),(x+84,y+10)); W((x+84,y-6),(x+84,y-4)); gnd(x+84,y+10); R(r5,'4.7k',(x+84,y-24),(x+84,y-10),left=True); W((x+84,y-10),(x+84,y-6)); V('+5V',x+84,y-24)
new('p9','all-notes outputs',3,TALL); head('H  ONE SCAN AFTER THE TRANSFER',14); count(46,50,'IC102','IC103','TRANSFER','C102','R137','R138','END'); gate(114,'10',1,176,44,'END','AGAIN'); gate(114,'10',4,236,44,('AGAIN','TRANSFER'),'SAMPLE ALL')
head('I  PULSE OUT',14,90); gate(114,'10',3,40,150,'NOT SUSTAIN','HELD'); pulse(40,120,(101,1),'TRANSFER','R135','R136','Q101','HELD','D101','R134',('J107','S8-7 ALL PULSE'))
head('J  VOLTAGE OUTPUTS',14,164); hold(30,186,(101,3),'NOTE V','Q102','R139','R140','C103','IC115','R143','R141','R142','R144','30.1k 1%','15k 1%','6.81k 1%','+15',('ALL','NOTE'),('J108','S7-8 NOTE ONLY')); hold(30,238,(101,2),'ALL V','Q103','R145','R146','C104','IC104','R147','R148','R149','R150','30.1k 1%','15k 1%','6.81k 1%','+15',('ALL','ALL'),('J109','S8-8 KEYBOARD V'))
head('K  VELOCITY OUT',150,90); velo(170-14,140,'IC106','IC105',[151,152,153,154,155,156,158,157],'D102','TRANSFER',('J110','S8-9 VELOCITY')); end('p9')
for v,(o,q1,q2,js) in enumerate(((0,104,105,('S8-3','S8-2','S8-1')),(200,106,107,('S8-13','S8-4','S8-14')),(400,108,109,('S8-10','S8-12','S8-11'))),1):
    r=lambda n:f'R{n+100+o}'; ic=lambda n:f'IC{n+100+o}'; c=lambda n:f'C{n+100+o}'; d=lambda n:f'D{n+100+o}'; m=f'V{v} '; S=f'STROBE {v}'
    new(f'p{9+v}',f'voice {v}',3,TALL); head('L  THE SAME KEY, ONE SCAN LATER, AGAIN AND AGAIN',14); count(46,50,ic(9),ic(10),S,c(5),r(62),r(63),m+'END')
    gate(108+o,'20',2,180,44,m+'END'); W((186,44),(194,44)); W((194,44),(200,44)); G(m+'AGAIN',200,44); R(r(64),'4.7k',(194,26),(194,40)); W((194,40),(194,44)); V('+5V',194,26); gate(107+o,'10',1,250,44,(S,m+'AGAIN'),f'SAMPLE {v}')
    head('M  IS IT STILL HELD?',150,74); gate(107+o,'10',4,190,96,(f'SAMPLE {v}','KEY CLOSED'),m+'GONE'); gate(107+o,'10',3,250,96,(m+'LATCH',m+'GONE'),m+'HELD'); gate(107+o,'10',2,250,120,(S,m+'HELD'),m+'LATCH')
    head('N  PULSE OUT',14,90); pulse(40,120,(108+o,1),S,r(59),r(60),f'Q{q1}',m+'HELD',d(3),r(61),(f'J{110+3*v-2}',js[0]+f' PULSE {v}'))
    head('O  VOLTAGE OUT',14,164); hold(30,186,(108+o,6),'ALL V',f'Q{q2}',r(65),r(66),c(6),ic(11),r(67),None,r(68),r(69),'','15k 1%','10k 1%','TUNE 10V',(str(v),str(v)),(f'J{110+3*v-1}',js[1]+f' VOLTAGE {v}')) 
    head('P  VELOCITY OUT',14,226); velo(40,250,ic(13),ic(12),[int(r(n)[1:]) for n in(70,71,72,73,74,75,76,77)],d(4),S,(f'J{110+3*v}',js[2]+f' VELOCITY {v}')); end(f'p{9+v}')
# ---- preset panel
G5=[(1,1,'9'),(1,2,'5'),(2,1,'9'),(2,2,'5'),(3,1,'9'),(3,2,'5')]; INV=[3,4,2,1,5,6]; OUTS=[((5,6),(5,1),None),((5,5),(5,3),(5,4)),((6,3),(6,2),(6,1)),((6,4),(6,6),(6,5)),((7,3),(7,2),(7,1)),((7,5),(7,6),(7,4))]
for pg in(0,1):
    new(f'p{13+pg}',f'presets {1+3*pg} to {3+3*pg}',4,TALL)
    for i in range(3*pg,3*pg+3):
        n=i+1; b=800+8*i; y=40+84*(i%3); head(f'STAGE {n}',14,y-22); RR=lambda k:f'R{b+k}'; cc=lambda k:f'C{800+3*i+k}'
        G('SWITCH +16V',18,y,180); W((18,y),(20,y)); s.place('Switch:SW_SPST',f'SW{801+i}',f'PRESET {n}',24,y,rp=(24,y-6,'c'),vp=(24,y+6,'c')); W((28,y),(36,y)); W((36,y),(40,y)); W((40,y),(44,y)); C(cc(2),'.05uF',(36,y+4),(36,y+18),left=True); W((36,y),(36,y+4)); gnd(36,y+18)
        R(RR(5),'10k',(44,y),(58,y)); W((58,y),(64,y)); W((64,y),(68,y)); W((40,y),(40,y-10),(44,y-10)); C(cc(1),'.01uF',(44,y-10),(58,y-10)); W((58,y-10),(64,y-10),(64,y)); W((64,y-10),(64,y-14)); 
        W((64,y-14),(68,y-14)); D(f'D{801+2*i}','1N457',(68,y-14),(82,y-14)); W((82,y-14),(88,y-14)); s.jack(f'J{801+i}',f'PULSE {n} OUT',88,y-14,'R'); 
        R(RR(6),'10k',(68,y),(82,y)); W((82,y),(86,y)); W((86,y),(90,y)); R(RR(7),'2.2k',(86,y+4),(86,y+18),left=True); W((86,y),(86,y+4)); gnd(86,y+18); C(cc(3),'.01uF',(90,y),(104,y)); W((104,y),(108,y)); W((108,y),(114,y)); R(RR(8),'10k',(108,y+4),(108,y+18),left=True); W((108,y),(108,y+4)); gnd(108,y+18); npn(f'Q{n+800}',118,y,'2N3565'); W((120,y+4),(120,y+18)); gnd(120,y+18); W((120,y-4),(120,y-10)); G(f'NOT ON {n}',120,y-10,90)
        W((64,y),(64,y+30)); W((64,y+30),(68,y+30)); D(f'D{802+2*i}','1N457',(68,y+30),(82,y+30)); W((82,y+30),(86,y+30)); G('ALL PRESET PULSE',86,y+30)
        c,u,_=G5[i]; p=box('MC1800P',f'IC{800+c}',162,y,u,dx=-5,dy=-12); ins=[k for k in range(1,7) if k!=n]
        for q,k in zip(('9','10','11','12','13') if u==1 else('5','4','3','2','1'),ins): st(p[q],f'NOT ON {k}',-4)
        st(p['8' if u==1 else '6'],f'NOT ON {n}'); gate(804,'36',INV[i],162,y+30,f'NOT ON {n}',f'ON {n}')
        W2=OUTS[i]; x=236
        (c1,u1),(c2,u2),f3=W2
        gate(800+c1,'20',u1,x-14,y-12,f'ON {n}'); W((x-8,y-12),(x-4,y-12)); R(RR(3),'47',(x-4,y-12),(x+10,y-12)); W((x+10,y-12),(x+16,y-12)); s.two('LAMP',f'LA{801+i}','LAMP',(x+30,y-12),(x+16,y-12)); W((x+30,y-12),(x+36,y-12)); V('+24V',x+36,y-12)
        gate(800+c2,'20',u2,x-14,y+12,f'ON {n}'); W((x-8,y+12),(x+10,y+12),(x+10,y+11)); s.pot(RR(1),'10k',x+10,y+8); W((x+10,y+5),(x+10,y+2),(x+4,y+2)); G('REF 7.5V',x+4,y+2,180); W((x+13,y+8),(x+18,y+8)); R(RR(2),'49.9k 1%',(x+18,y+8),(x+32,y+8)); W((x+32,y+8),(x+36,y+8)); G('TUNED SUM',x+36,y+8)
        if f3:
            gate(800+f3[0],'20',f3[1],x-14,y+34,f'ON {n}'); W((x-8,y+34),(x-4,y+34)); nd={2:'FIX 3',3:'FIX 3',4:'FIX 4',5:'FIX 5',6:'FIX 6'}[n]
            if n in(2,4): R({2:'R849',4:'R851'}[n],{2:'49.9k 1%',4:'3.3k'}[n],(x-4,y+34),(x+10,y+34)); W((x+10,y+34),(x+16,y+34))
            else: W((x-4,y+34),(x+16,y+34))
            G(nd,x+16,y+34)
    end(f'p{13+pg}')
new('p15','preset voltages and pressure',4); head('R  7.5 V REFERENCE',14); head('S  TUNED VOLTAGE OUT',150); head('T  FIXED INTERVALS OUT',14,86); head('U  PRESSURE',14,156); head('V  SUPPLY FOR THE SWITCHES',190,156)
R('R856','49.9k 1%',(30,24),(30,38)); V('+15V',30,24); W((30,38),(30,42)); R('R855','49.9k 1%',(30,46),(30,60)); W((30,42),(30,46)); gnd(30,60); W((30,42),(60,42)); s.op(A,'IC808','uA741',66,40); W((60,38),(54,38),(54,26),(58,26)); R('R857','10k',(58,26),(72,26)); W((72,26),(80,26),(80,40)); W((72,40),(80,40)); W((80,40),(86,40)); G('REF 7.5V',86,40)
G('TUNED SUM',160,38,180); W((160,38),(170,38)); W((170,38),(190,38)); W((170,38),(170,34)); R('R858','100k 1%',(170,20),(170,34),left=True); V('+15V',170,20); s.op(A,'IC809','uA741',196,40); W((190,42),(186,42)); R('R860','10k',(172,42),(186,42),below=True); W((172,42),(168,42)); G('REF 7.5V',168,42,180); W((184,38),(184,26),(188,26)); R('R859','100k 1%',(188,26),(202,26)); W((202,26),(226,26),(226,40)); W((202,40),(206,40)); D('D813','1N457',(206,40),(220,40)); W((220,40),(226,40)); W((226,40),(234,40)); s.jack('J808','TUNED VOLTAGE OUT',234,40,'R'); R('R861','100k',(226,44),(226,58)); W((226,40),(226,44)); neg(226,58)
G('FIX 3',20,120,180); W((20,120),(24,120)); R('R850','20k 1%',(24,120),(38,120)); W((38,120),(44,120)); W((44,120),(48,120)); G('FIX 4',44,116,90); W((44,116),(44,120)); R('R852','4.99k 1%',(48,120),(62,120)); W((62,120),(68,120)); W((68,120),(72,120)); G('FIX 5',68,116,90); W((68,116),(68,120)); R('R853','4.99k 1%',(72,120),(86,120)); W((86,120),(92,120)); W((92,120),(96,120)); G('FIX 6',92,116,90); W((92,116),(92,120)); R('R854','20k 1%',(96,120),(110,120)); W((110,120),(118,120)); W((118,120),(140,120)); R('R862','39k',(118,102),(118,116),left=True); W((118,116),(118,120)); V('+15V',118,102)
s.op(A,'IC810','uA741',146,122); W((140,124),(134,124)); G('REF 7.5V',134,124,180); W((130,120),(130,108),(138,108)); R('R863','39k',(138,108),(152,108)); W((152,108),(178,108),(178,122)); W((152,122),(156,122)); D('D814','1N457',(156,122),(170,122)); W((170,122),(178,122)); W((178,122),(186,122)); s.jack('J809','FIXED INTERVAL OUT',186,122,'R'); R('R864','47k',(178,126),(178,140)); W((178,122),(178,126)); neg(178,140)
R('PC801','CL605',(30,172),(30,186)); V('-15V',30,172); W((30,186),(30,190),(47,190)); s.pot('R868','20k',50,190,'L') ; W((50,187),(50,180),(66,180)); s.nc((50,193)); W((66,180),(76,180)); s.op(A,'IC811','uA741',82,182); W((76,184),(70,184)); W((70,184),(70,190)); R('R870','33k',(70,190),(70,204)); gnd(70,204); W((70,180),(70,168),(76,168)); R('R869','39k',(76,168),(90,168)); W((90,168),(98,168),(98,182)); W((88,182),(98,182)); W((98,182),(102,182)); D('D815','1N457',(102,182),(116,182)); W((116,182),(122,182)); W((122,182),(130,182)); s.jack('J810','PRESSURE OUT',130,182,'R'); R('R871','100k',(122,186),(122,200)); W((122,182),(122,186)); gnd(122,200)
V('+5V',150,170); D('D816','1N4001',(150,170),(150,184)); s.two('LAMP','LA807','#328',(150,184),(150,198)); gnd(150,198)
R('R866','10k',(210,170),(210,184)); V('+24V',210,170); W((210,184),(210,186)); W((210,186),(210,188)); R('R865','2.2k',(210,188),(210,202)); V('+15V',210,202,180); W((210,186),(220,186)); npn('Q807',224,186,'2N3565'); W((226,182),(226,170)); V('+24V',226,170); W((226,190),(226,192),(232,192)) ; R('R867','47',(232,192),(246,192)); W((246,192),(250,192)); G('SWITCH +16V',250,192)
G('ALL PRESET PULSE',200,140,180); W((200,140),(206,140)); s.jack('J807','ALL PULSE OUT',206,140,'R'); end('p15')
new('p16','supply pins',5,TALL); head('LOGIC',14); X=[]
for n,l,v,u in [(1,'74xx:74LS00','MC7400P',5),(2,'Buchla200:SP384A','SP384A',5),(3,'74xx:74LS00','MC846P',5),(4,'Buchla200:MC1810P','MC1810P',5),(5,'74xx:74LS04','MC840P',7),(6,'74xx:74LS04','MC840P',7),(7,'Buchla200:AM93L01','AM93L01',2),(8,'Buchla200:AM93L01','AM93L01',2),(9,'Buchla200:AM9312','AM9312',2),(10,'Buchla200:AM9312','AM9312',2),(11,'Buchla200:MC7493P','MC7493P',2),(12,'Buchla200:MC7492P','MC7492P',2),(13,'Buchla200:MC838P','MC838P',2),(14,'Buchla200:AM93L18','AM93L18',2),(15,'Buchla200:MK1007P','MK1007P',2),(16,'Buchla200:MK1007P','MK1007P',2),(17,'Buchla200:MC852PS','MC852P',3),(18,'74xx:74LS04','MC836P',7),(40,'74xx:74LS04','MC836P',7),(41,'74xx:74LS04','MC836P',7),(101,'74xx:74LS04','MC1820P',7),(102,'Buchla200:MC7493P','MC7493P',2),(103,'Buchla200:MC7490P','MC7490P',2),(106,'Buchla200:MC4035P','MC4035P',2),(114,'Buchla200:MC1810P','MC1810P',5),(116,'74xx:74LS00','MC846P',5),(117,'Buchla200:MC1810P','MC1810P',5),(118,'Buchla200:MC4012P','MC4012P',2),(119,'Buchla200:MC1810P','MC1810P',5),(120,'74xx:74LS00','MC846P',5),(121,'74xx:74LS00','MC846P',5)]+[x for o in(0,200,400) for x in((107+o,'Buchla200:MC1810P','MC1810P',5),(108+o,'74xx:74LS04','MC1820P',7),(109+o,'Buchla200:MC7493P','MC7493P',2),(110+o,'Buchla200:MC7490P','MC7490P',2),(113+o,'Buchla200:MC4035P','MC4035P',2))]+[(801,'Buchla200:MC1800P','MC1800P',3),(802,'Buchla200:MC1800P','MC1800P',3),(803,'Buchla200:MC1800P','MC1800P',3),(804,'74xx:74LS04','MC836P',7),(805,'74xx:74LS04','MC1820P',7),(806,'74xx:74LS04','MC1820P',7),(807,'74xx:74LS04','MC1820P',7)]:
    i=len(X); X.append(n); x=22+20*(i%14); y=38+36*(i//14); p=s.place(l,f'IC{n}',v,x,y,unit=u,rp=(x+5,y-3,'left'),vp=(x+5,y-1,'left'))
    for k,q in p.items():
        if k=='12': W(q,(q[0],q[1]+2)); G('VGG',q[0],q[1]+2,270)
        elif q[1]<y: V('+5V',*q)
        else: gnd(*q)
head('AMPLIFIERS, +24 V AND -5 V',14,184)
for i,n in enumerate((104,105,115,111,112,311,312,511,512,122,123,124)): x=24+22*i; p=s.place(A,f'IC{n}','N5556V' if n==124 else 'uA741',x,204,unit=2,rp=(x+3,203,'left'),vp=(x+3,205,'left')); V('+24V',*p['7']); V('-5V',*p['4'],180)
head('AMPLIFIERS OF THE PRESET PANEL, +15 V AND -15 V',14,226)
for i,n in enumerate((808,809,810,811)): x=24+22*i; p=s.place(A,f'IC{n}','uA741',x,246,unit=2,rp=(x+3,245,'left'),vp=(x+3,247,'left')); V('+15V',*p['7']); V('-15V',*p['4'],180)
head('ZENER SUPPLIES',130,226); G('VGG',136,246,180); W((136,246),(140,246)); s.two('Z','D40','3.9V',(154,246),(140,246)); W((154,246),(158,246)); V('-15V',158,246); V('-5V',186,246); W((186,246),(190,246)); s.two('Z','D41','10V, type not given',(204,246),(190,246)); W((204,246),(208,246)); V('-15V',208,246)
end('p16')
s=Sheet(P,f'/{rid}','"A3"','Buchla 237 Keyboard (37 keys, 3 voices)',['Buchla drawings B2370-1, B2370-2a, B2370-3a and B2370-4 (1971)','Scan via fluxmonkey.com'],'2026-12-25'); s.text('37 KEYS WITH TWO CONTACTS, SCANNED ENCODER, THREE VOICES, SIX PRESETS',16,14,2.2,True)
for i,(t,f) in enumerate(SH): s.subsheet(t,f+'.kicad_sch',16+68*(i%4),28+20*(i//4),60,10,sid[f],i+2)
for i,(v,j) in enumerate((('+24V','J901'),('+15V','J902'),('+5V','J903'),('GND','J904'),('-15V','J905'))): x=30+50*i; s.jack(j,v,x,122); s.w((x,122),(x+6,122)); s.pwr(v,x+6,122,180 if v[0]=='-' else 0)
s.text('''NOTES
Each board of the original starts its part numbers at 1. Here the encoder board keeps its numbers.
The analog board has +100, voice 2 has +300 and voice 3 has +500 (except Q106 to Q109, which are the original Q6 to Q9).
The preset panel has +800. The keys are S1 to S37 with diodes D1 to D37.
Added numbers: D40, D41 (zeners), D121 to D124 (lamps of the voices), SW101, PC801 (PC1), IC40, IC41, all J.
There are three drawings of the voltage part. This is B2370-3a, which replaced B2370-3 after serial number 3.
Model 238 has 61 keys and four voices, with R101 = 1.5k.
The drawing names the grounds 0, N (noise) and Q (quiet). They are one net here.''',16,150,1.5)
s.write(f'{OUT}/{P}.kicad_sch'); project(OUT,P,'',[[rid,""]]+[[sid[f],t] for t,f in SH])
