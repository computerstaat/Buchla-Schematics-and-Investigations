import sys,os; sys.path.insert(0,os.environ.get('KISCH',os.path.dirname(os.path.abspath(__file__))))
from kisch import *
unsure({
 'IC1 IC2 IC3 IC4': 'Type is not named on the drawing. 741 and its usual pins are a guess.',
})
P='buchla-206'; OUT=sys.argv[1]; os.makedirs(OUT,exist_ok=True); rid=str(uuid.uuid5(NS,P))
s=Sheet(P,'/'+rid,'"A3"','Buchla 206 Dual Mixer',['Buchla drawing B2060, "Dual 3 Chan. Mixer Model 206", 7-2-70','Scan via fluxmonkey.com (courtesy of Grant Richter)'],'2026-12-24'); s.uuid=rid
U7='Buchla200:uA741'; R=lambda *a,**k:s.two('R',*a,**k); C=lambda *a,**k:s.two('C',*a,**k); g=lambda x,y:s.pwr('GND',x,y)
for t,x in(('A  INPUTS, MONITOR AND PROGRAM SWITCHES',12),('B  LEVELS',84),('C  3-CHANNEL MIXERS',106)): s.text(t,x,16,1.7,True)
s.text('D  COMMON OUTPUT',182,62,1.7,True); s.text('E  MONITOR MIX',256,62,1.7,True)
for i in range(6):
    y=28+28*i; s.jack(f'J{i+1}',f'IN {i+1}',20,y); C(f'C{i+1}','.47uF',(20,y),(34,y)); s.w((34,y),(64,y)); R(f'R{i+7}','100k',(54,y),(54,y+8)); g(54,y+8)
    s.place('Switch:SW_SPST',f'S{i+7}','MON',44,y+18,rp=(44,y+15,'c'),vp=(44,y+21,'c'),note='unnumbered on the original'); s.w((38,y),(38,y+18),(40,y+18)); R(f'R{i+1}','68k',(48,y+18),(62,y+18)); s.glabel('MON',62,y+18,0,'output')
    s.place('Switch:SW_SPDT',f'S{i+1}','PROGRAM',68,y+2,mirror='y',rp=(68,y-3,'c'),vp=(68,y+8,'c'),note='unnumbered on the original'); s.w((64,y+4),(62,y+4),(62,y+6)); g(62,y+6)
    R(f'R{i+13+2*(i>2)}','33k',(72,y+2),(86,y+2)); s.pot(f'R{i+21}','50k',89,y+2,'L'); s.w((89,y-1),(89,y-4),(102,y-4)); g(89,y+5)
for j,(ic,rp,cf,rf,ro,rm,nm) in enumerate((('IC1','R16','C7','R27','R28','R29','1-3 OUT'),('IC2','R17','C9','R34','R35','R33','4-6 OUT'))):
    o=84*j; s.w((102,24+o),(102,80+o)); s.w((102,52+o),(120,52+o)); s.op(U7,ic,'741',126,54+o); s.w((120,56+o),(116,56+o),(116,58+o)); R(rp,'10k',(116,58+o),(116,70+o)); g(116,70+o)
    s.w((110,52+o),(110,28+o)); C(cf,'100pF',(110,28+o),(138,28+o)); R(rf,'33k',(110,38+o),(138,38+o)); s.w((138,28+o),(138,54+o)); s.w((132,54+o),(152,54+o)); R(rm,'15k',(152,54+o),(166,54+o))
    s.w((146,54+o),(146,38+o),(152,38+o)); R(ro,'470',(152,38+o),(166,38+o)); s.jack(f'J{7+j}',nm,166,38+o,'R')
s.w((166,54),(176,54),(176,138),(166,138)); s.w((176,94),(194,94)); s.op(U7,'IC3','741',200,96); s.w((194,98),(190,98),(190,100)); R('R31','4.7k',(190,100),(190,112)); g(190,112)
s.w((184,94),(184,72)); C('C8','100pF',(184,72),(212,72)); R('R30','15k',(184,82),(212,82)); s.w((212,72),(212,96),(206,96)); R('R32','470',(212,96),(228,96)); s.jack('J9','ALL OUT',228,96,'R')
s.glabel('MON',256,94,180,'input'); s.w((256,94),(268,94)); s.op(U7,'IC4','741',274,96); s.w((268,98),(264,98),(264,100)); R('R39','10k',(264,100),(264,112)); g(264,112)
s.w((260,94),(260,72)); C('C10','47pF',(260,72),(286,72)); R('R36','68k',(260,82),(286,82)); s.w((286,72),(286,96),(280,96)); s.w((286,96),(292,96)); s.w((292,86),(292,106)); R('R37','15k',(292,86),(306,86)); R('R38','15k',(292,106),(306,106)); s.jack('J10','L. MON',306,86,'R'); s.jack('J11','R. MON',306,106,'R')
s.text('SUPPLIES AND GROUND',200,130,1.7,True)
for i in range(4):
    x=206+22*i; p=s.place(U7,f'IC{i+1}','741',x,148,unit=2,rp=(x+1,147,'left'),vp=(x+1,149,'left')); s.pwr('+15V',*p['7']); s.pwr('-15V',*p['4'],180)
s.pwr('GND',300,142,180); R('R40','2.2',(300,142),(300,154)); s.pwr('Earth',300,154)
s.text('''NOTES
Original part numbers. GND is the original's "0V quiet"; the Earth symbol is chassis, joined through R40.
IC type and supply pins are not on the drawing: 741 inferred from the 205 mixer drawn the next day.
MON is one net (the monitor bus). S and J numbers are added here.''',184,186,1.5)
s.write(f'{OUT}/{P}.kicad_sch'); project(OUT,P,'',[[rid,""]])
