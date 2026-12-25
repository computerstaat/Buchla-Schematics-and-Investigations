import sys,os; sys.path.insert(0,os.environ.get('KISCH',os.path.dirname(os.path.abspath(__file__))))
from kisch import *
unsure({
 'R182': 'The drawing uses the number R82 twice. This is the second one.',
 'IC1 IC2 IC3': 'Supply pins are not on the drawing. The usual ones are used.',
 'S13 S14 S15': 'Which contact is which position is inferred.',
 'U101 U102 U103 U104': 'Type or data not on the drawing. The lamp and resistor values in the simulation are assumed.',
})
P='buchla-207'; OUT=sys.argv[1]; os.makedirs(OUT,exist_ok=True); rid=str(uuid.uuid5(NS,P)); UN='not numbered on the original'
SH=[('Preamp','preamp'),('Inputs, switches and panning','inputs'),('Voltage controlled location','location'),('Output amplifiers','outputs')]; sid={f:str(uuid.uuid5(NS,P+f)) for _,f in SH}
CM=['Buchla drawing B2070, 5/25/78','Scan via fluxmonkey.com (courtesy of Grant Richter)']; T='Buchla200:TL072'
def new(f,t):
    global s,W,G,V,R,C,CP; s=Sheet(P,f'/{rid}/{sid[f]}','"A3"',f'Buchla 207 Mixer/Preamp: {t}',CM,'2026-12-24'); W=s.w; V=s.pwr; G=lambda t,x,y,a=0:s.glabel(t,x,y,a,'passive'); R,C,CP=[(lambda r,v,p,q,_k=k,**kw:s.two(_k,r,v,p,q,**kw)) for k in('R','C','CP')]
# --- preamp
new('preamp','preamp')
for t,x,y in(('A  INPUT AND TRANSFORMER',14,30),('B  FIRST STAGE',116,30),('C  LEVEL AND SECOND STAGE',196,30)): s.text(t,x,y,1.7,True)
s.jack('J1','IN + (XLR)',18,54); s.jack('J2','IN - (XLR)',18,88); s.jack('J3','SHELL (XLR)',18,110); W((18,110),(26,110),(26,114)); V('GND',26,114)
W((18,54),(76,54)); W((30,54),(30,76),(34,76)); s.place('Switch:SW_SPDT','S13','HI / LO',38,76,rp=(38,70,'c'),vp=(38,72,'c'),note='one pole of the impedance select switch; '+UN); s.nc((42,74)); W((42,78),(50,78)); s.place('Device:Transformer_1P_1S','T1','250 : 50k',58,82,rp=(58,73,'c'),vp=(58,75,'c')); W((18,88),(50,88),(50,86))
W((66,78),(76,78),(76,58)); W((66,86),(66,92)); V('GND',66,92); s.place('Switch:SW_SPDT','S14','HI / LO',80,56,mirror='y',rp=(80,49,'c'),vp=(80,51,'c'),note='the other pole of the same switch; '+UN); C('C1','.18uF',(84,56),(98,56)); R('R5','10k',(98,56),(112,56)); W((112,56),(130,56))
R('R4','1M',(116,56),(116,72)); W((116,72),(116,84)); R('R3','2.2k',(116,84),(116,98)); V('GND',116,98); R('R2','1M',(100,78),(116,78)); s.pot('R1','100k ZERO',92,78,'R'); W((95,78),(100,78)); W((92,75),(92,70)); V('+15V',92,70); W((92,81),(92,86)); V('-15V',92,86,180)
s.op(T,'IC1','TL072',136,58,inv=False,unit=1); W((130,60),(126,60),(126,112)); C('C2','47pF',(126,70),(152,70)); R('R9','100k',(126,80),(152,80)); W((152,58),(152,90)); W((142,58),(158,58)); R('R8','10k',(138,90),(152,90)); s.place('Switch:SW_SP3T','S15','GAIN 6 / 21 / 36 dB',134,92,rp=(134,99,'c'),vp=(134,101,'c'),note=UN); W((126,92),(130,92)); s.nc((138,92)); W((138,94),(144,94),(144,104)); R('R7','2k',(144,104),(144,118)); V('GND',144,118); R('R6','10k',(126,112),(126,126)); V('GND',126,126)
CP('C3','1uF',(158,58),(172,58)); W((172,58),(184,58),(184,67)); s.pot('R10','25k LEVEL',184,70,'R'); W((184,73),(184,92)); V('GND',184,92); W((187,70),(212,70)); R('R11','47k',(200,70),(200,84)); W((200,84),(200,88),(184,88)); s.op(T,'IC1','TL072',218,72,inv=False,unit=2); W((212,74),(208,74),(208,104)); C('C4','47pF',(208,84),(232,84)); R('R13','100k',(208,94),(232,94)); W((232,72),(232,94)); R('R12','33k',(208,104),(208,118)); V('GND',208,118); W((224,72),(236,72)); R('R14','1k',(236,72),(250,72)); s.jack('J4','PREAMP OUT',250,72,'R')
s.write(f'{OUT}/preamp.kicad_sch')
# --- inputs
new('inputs','inputs, switches and panning')
for t,x,y in(('D  INPUTS',14,14),('E  PROGRAM / MONITOR SWITCHES',50,14),('F  LEVEL',98,14),('G  LOCATION (inputs 2 to 5)',126,14),('H  CASCADE INPUTS',200,30)): s.text(t,x,y,1.7,True)
for i in range(6):
    y=26+30*i; s.jack(f'J{5+i}',f'IN {i+1}',18,y); W((18,y),(30,y)); CP(f'C{5+i}','1uF',(30,y),(44,y)); R(f'R{15+i}','220k',(26,y),(26,y+14)); V('GND',26,y+14); W((44,y),(56,y)); W((50,y),(50,y+14),(56,y+14))
    s.place('Switch:SW_SPDT',f'S{1+i}','PROGRAM',60,y+2,mirror='y',rp=(66,y-2,'left'),vp=(66,y,'left'),note=UN); s.place('Switch:SW_SPDT',f'S{7+i}','MONITOR',60,y+16,mirror='y',rp=(66,y+10,'left'),vp=(66,y+12,'left'),note=UN); W((56,y+4),(54,y+4),(54,y+20)); W((56,y+18),(54,y+18)); V('GND',54,y+20)
    W((64,y+2),(100,y+2),(100,y+5)); s.pot(f'R{27+i}','50k AUDIO',100,y+8,'R'); V('GND',100,y+11); R(f'R{21+i}','220k',(76,y+16),(90,y+16)); W((64,y+16),(76,y+16)); G('MONITOR',90,y+16)
    if i in(0,5): W((103,y+8),(112,y+8)); G(f'LEVEL {i+1}',112,y+8); continue
    a=35+2*(i-1); W((103,y+8),(112,y+8)); W((112,y+2),(112,y+14)); R(f'R{a}','33k',(112,y+2),(126,y+2)); R(f'R{a+1}','33k',(112,y+14),(126,y+14)); W((126,y+2),(142,y+2)); W((126,y+14),(142,y+14)); W((134,y+2),(134,y+5)); W((134,y+11),(134,y+14)); s.pot(f'R{42+i}','25k',134,y+8,'L'); W((131,y+8),(128,y+8)); V('GND',128,y+8)
    b=47+2*(i-1); R(f'R{b}','33k',(142,y+2),(156,y+2)); R(f'R{b+1}','33k',(142,y+14),(156,y+14)); W((156,y+2),(166,y+2)); W((156,y+14),(174,y+14))
W((166,58),(166,148)); W((174,70),(174,160)); G('RIGHT BUS',166,148,270); G('LEFT BUS',174,160,270)
for k,(c,r,b) in enumerate((('C11','R34','LEFT'),('C12','R33','RIGHT'))): y=44+20*k; s.jack(f'J{11+k}',f'CASCADE {b}',204,y); W((204,y),(212,y)); C(c,'.18uF',(212,y),(226,y)); R(r,'120k',(226,y),(240,y)); G(b+' BUS',240,y)
s.write(f'{OUT}/inputs.kicad_sch')
# --- location
new('location','voltage controlled location')
def loc(ox,t,lev,jl,jc,first,qs,oc,led,busa,busb,dup):
    X=lambda *p:[(x+ox,y+20) for x,y in p]; w=lambda *p:W(*X(*p)); v=lambda n,x,y,a=0:V(n,x+ox,y+20,a); r=lambda k,val,a,b:R(f'R{first+k}',val,*X(a,b)); g=lambda n,x,y,a=0:G(n,x+ox,y+20,a); s.text(t,14+ox,22,1.7,True)
    g(lev,20,40,180); r(0,'1k',(20,40),(36,40)); w((36,40),(46,40)); w((46,30),(46,58)); w((46,30),(72,30)); w((46,58),(72,58)); r(1,'47k',(62,20),(80,20)); v('GND',62,20); w((80,20),(80,26)); r(4,'47k',(62,49),(80,49)); v('GND',62,49); w((80,49),(80,54))
    for k,y in((0,34),(1,62)): s.place('Buchla200:OPTO_TAP',f'U{oc+k}','OPTO',80+ox,y+20,rp=(90+ox,y+18,'left'),vp=(90+ox,y+20,'left'),note='type and number not given on the original')
    w((72,38),(66,38)); v('+15V',66,38); w((88,38),(104,38),(104,76)); w((88,30),(110,30)); r(3,'39k',(110,30),(124,30)); g(busa,124,30); w((108,30),(108,16)); r(2,'10k',(108,16),(122,16)); v('GND',122,16)
    w((88,58),(110,58)); r(6,'39k',(110,58),(124,58)); g(busb,124,58); w((108,58),(108,46)); r(5,'10k',(108,46),(122,46)); v('GND',122,46); w((72,66),(56,66)); s.two('LED',f'D{led}','LED',*X((42,66),(56,66)),note=UN); w((42,66),(36,66)); v('+15V',36,66); w((88,66),(88,76))
    q=lambda k,x,m:s.place('Device:Q_NPN_EBC',f'Q{qs+k}','2N3565',x+ox,100,mirror=m,rp=((x+4 if not m else x-4)+ox,107,'left' if not m else 'right') if 0 else (x+(-3 if not m else 3)+ox,106,'right' if not m else 'left'),vp=(x+(-3 if not m else 3)+ox,108,'right' if not m else 'left'))
    q(0,86,''); q(1,106,'y'); s.jack(f'J{jc}',f'LOCATION {lev[-1]} C.V.',18+ox,100); r(7,'22k',(22,80),(36,80)); w((18,80),(22,80)); w((36,80),(82,80)); r(8,'4.7k',(58,80),(58,94)); v('GND',58,94)
    w((88,84),(88,88)); w((104,84),(104,88)); r(10,'220',(88,88),(104,88)); r(9,'4.7k',(88,88),(88,102)); v('-15V',88,102,180); r(11,'4.7k',(104,88),(104,102)); v('-15V',104,102,180); w((110,80),(124,80)); r(13,'4.7k',(118,80),(118,94)); v('GND',118,94); r(12,'75k',(124,80),(138,80)); v('+15V',138,80)
loc(0,'I  LOCATION OF INPUT 1','LEVEL 1',0,13,55,1,101,101,'LEFT BUS','RIGHT BUS',0)
# second panner: the original swaps the numbering order of its last two resistors
_R=R
def R(r,v,a,b,**k): _R({'R69':'R69','R72':'R71','R71':'R72','R74':'R75','R75':'R74','R81':'R82','R82':'R81'}.get(r,r),v,a,b,**k)
loc(150,'J  LOCATION OF INPUT 6','LEVEL 6',0,14,69,3,103,102,'RIGHT BUS','LEFT BUS',1)
R=_R; s.write(f'{OUT}/location.kicad_sch')
# --- outputs
new('outputs','output amplifiers'); s.text('K  OUTPUT AMPLIFIERS',14,22,1.7,True); s.text('L  IC SUPPLIES',210,22,1.7,True)
def amp(y,bus,ic,u,rf,cf,ro,out,j,series=None):
    G(bus,24,y,180); W((24,y),(50,y)); 
    if series: R(series,'10k',(50,y),(64,y)); W((64,y),(84,y)); W((44,y),(44,y-24),(66,y-24))
    else: W((50,y),(84,y)); W((58,y),(58,y-24),(66,y-24))
    x=76 if series else 66; R(rf,'220k' if series else '120k',(66,y-24),(100,y-24)); W((70,y),(70,y-12)); C(cf,'10pF',(70,y-12),(100,y-12)); s.op(T,ic,'TL072',90,y+2,inv=True,unit=u); W((100,y-24),(100,y+2)); W((96,y+2),(110,y+2)); W((84,y+4),(80,y+4),(80,y+10)); V('GND',80,y+10); R(ro,'1k',(110,y+2),(124,y+2)); s.jack(j,out,124,y+2,'R')
amp(56,'LEFT BUS','IC2',1,'R182','C13','R84','LEFT OUT','J15'); amp(106,'RIGHT BUS','IC2',2,'R87','C15','R89','RIGHT OUT','J16'); amp(156,'MONITOR','IC3',1,'R92','C17','R95','MONITOR OUT','J17','R93'); W((100,132),(110,132)); R('R94','15k',(110,132),(124,132)); s.jack('J18','MONITOR TO POWER PLUG',124,132,'R')
s.op(T,'IC3','TL072',178,156,inv=True,unit=2); s.nc((172,154)); s.nc((172,158)); s.nc((184,156)); s.text('unused half of IC3',168,172,1.4)
for i in(1,2,3): p=s.place(T,f'IC{i}','TL072',200+24*i,50,unit=3,rp=(202+24*i,49,'left'),vp=(202+24*i,51,'left')); V('+15V',*p['8']); V('-15V',*p['4'],180)
s.write(f'{OUT}/outputs.kicad_sch')
s=Sheet(P,'/'+rid,'"A4"','Buchla 207 Mixer/Preamp',CM,'2026-12-24'); s.uuid=rid; s.text('ALL SHEETS',16,18,2,True)
for i,(t,f) in enumerate(SH): s.subsheet(t,f+'.kicad_sch',16+100*(i%2),26+28*(i//2),84,14,sid[f],i+2)
s.text('''NOTES
Original part numbers. The original uses R82 twice: the 75k at Q4 stays R82, the 120k at the left output is R182 here.
R83, R85, R86, R88, R90, R91, C14 and C16 do not exist on the drawing. J, S, D and U numbers are added.
U101 to U104 are photoresistors with a centre tap in one case with an LED (vactrols). The drawing names no type.
S13 and S14 are the two poles of one impedance switch. The six program and monitor switches are drawn as S1 to S12.
Values given once for a group on the original (220k, 50k, 25k, 33k, 1 uF) are used for the whole group.
IC supply pins 8 and 4 are inferred. "Q" (quiet 0 V) is drawn as GND.''',16,88,1.6)
s.write(f'{OUT}/{P}.kicad_sch'); project(OUT,P,'',[[rid,""]]+[[sid[f],t] for t,f in SH])
