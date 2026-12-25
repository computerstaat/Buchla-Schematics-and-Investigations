import sys,os; sys.path.insert(0,os.environ.get('KISCH',os.path.dirname(os.path.abspath(__file__))))
from kisch import *
unsure({
 'IC9 IC12 IC17 IC20 IC25 IC28': 'Stages 2 to 4 are not drawn. Part numbers come from the number ranges.',
 'IC6 IC7 IC8 IC14 IC15 IC16 IC22 IC23 IC24 IC30 IC31 IC32 IC33 IC34 IC35 IC36 IC37 IC38': '±15 V for the MC1456 is assumed.',
 'VT1 VT2 VT3 VT4 VT5 VT6 VT7 VT8 VT9 VT10 VT11 VT12 VT13 VT14 VT15 VT16 VT17 VT18 VT19 VT20 VT21 VT22 VT23 VT24 VT25 VT26 VT27 VT28': 'Type or data not on the drawing. The lamp and resistor values in the simulation are assumed.',
})
P='buchla-204A'; OUT=sys.argv[1]; os.makedirs(OUT,exist_ok=True); rid=str(uuid.uuid5(NS,P)); UN='not numbered on the original'
SH=[x for c in(1,2,3,4) for x in((f'Stage {c}: joystick and level',f'stage{c}a'),(f'Stage {c}: spatial director',f'stage{c}b'))]+[('Outputs, reverb input and monitor','outputs'),('IC supplies','supplies')]
sid={f:str(uuid.uuid5(NS,P+f)) for _,f in SH}; A,M,OP='Buchla200:uA741','Buchla200:uA741','Buchla200:OPTO'
CM=['Buchla drawing B2040A, 2/12/71, revised 5/71','Scan via fluxmonkey.com']
def new(f,t):
    global s,W,G,V,R,C,CP,D,Z,N; s=Sheet(P,f'/{rid}/{sid[f]}','"A3"',f'Buchla 204A Spatial Director: {t}',CM,'2026-12-24'); W=s.w; V=s.pwr; N=s.nc; G=lambda t,x,y,a=0:s.glabel(t,x,y,a,'passive'); R,C,CP,D,Z=[(lambda r,v,p,q,_k=k,**kw:s.two(_k,r,v,p,q,**kw)) for k in('R','C','CP','D','Z')]
def quiet(x,y): V('GND',x,y); s.text('(Q)',x+3,y+1,1.2)
def noisy(x,y): V('GND',x,y); s.text('(N)',x+3,y+1,1.2)
def stage(c):
    k=c-1; r=lambda n:f'R{n+43*k}'; ic=lambda n:f'IC{n+8*k}'; vt=lambda n:f'VT{n+7*k}'; J=lambda n:f'J{10*c+n}'; q=lambda n:f'C{n+2*k}'
    # ---- sheet a
    new(f'stage{c}a',f'stage {c}, joystick and level'); s.text('A  JOYSTICK',14,16,1.7,True); s.text('B  LEVEL CONTROL',112,16,1.7,True)
    for i,(y,n,l) in enumerate(((28,1,'UP'),(88,5,'RIGHT'))):
        R(f'VR{2*i+1+4*k}','CL605',(30,y),(30,y+14),left=True); R(f'VR{2*i+2+4*k}','CL605',(30,y+26),(30,y+40),left=True); W((30,y+14),(30,y+26)); R(r(n),'33k',(44,y),(44,y+14)); R(r(n+1),'33k',(44,y+26),(44,y+40)); W((44,y+14),(44,y+26))
        W((30,y),(44,y)); V('+15V',30,y); W((30,y+40),(44,y+40)); V('GND',30,y+40); W((30,y+18),(62,y+18)); W((44,y+22),(62,y+22)); s.op(A,ic(1+i),'uA741',68,y+20,inv=True)
        W((58,y+18),(58,y+4)); R(r(n+2),'150k',(58,y+4),(72,y+4)); W((72,y+4),(94,y+4)); W((74,y+20),(82,y+20)); D(f'D{1+i+3*k}','1N457',(82,y+20),(82,y+6),left=False); W((82,y+6),(82,y+4)); R(r(n+3),'220k',(92,y+6),(92,y+20)); W((92,y+4),(92,y+6)); V('-15V',92,y+20,180); s.jack(J(1+i),f'JOYSTICK {l}',94,y+4,'R')
    s.two('LAMP',f'B{c}','15V',(30,148),(44,148)); W((24,148),(30,148)); W((24,148),(24,150)); noisy(24,150); W((44,148),(50,148),(50,150)); V('-15V',50,150,180); s.text(f'B{c} is fixed to the stick and lights VR{1+4*k} to VR{4+4*k}',20,162,1.4)
    s.jack(J(3),'LEVEL CV',112,30); W((112,30),(116,30)); R(r(9),'62k',(116,30),(130,30)); W((130,30),(140,30),(140,74),(150,74)); s.pot(r(11),'10k',120,46,'R'); V('+15V',120,43); V('GND',120,49); W((123,46),(125,46)); R(r(10),'62k',(125,46),(139,46)); W((139,46),(140,46))
    W((140,46),(148,46)); R(r(12),'15k',(148,46),(162,46)); W((162,46),(198,46),(198,76)); R(r(13),'2.2k',(172,48),(172,62)); W((172,46),(172,48)); noisy(172,62); Z(f'D{3+3*k}','1N5228B',(184,48),(184,62)); W((184,46),(184,48)); noisy(184,62)
    s.op(A,ic(3),'uA741',156,76,inv=True); W((150,78),(146,78),(146,80)); R(r(14),'10k',(146,80),(146,94)); V('GND',146,94); W((162,76),(164,76)); R(r(15),'1k',(164,76),(178,76)); W((178,76),(182,76)); s.place(OP,vt(1),'VTL2C3',190,80,rot=180,rp=(190,90,'c'),vp=(190,92,'c'))
    s.jack(J(4),'AUDIO IN',112,112); W((112,112),(128,112)); CP(q(1),'1uF',(128,112),(142,112)); W((142,112),(176,112),(176,84),(182,84)); W((198,84),(202,84)); R(r(17),'4.7k',(202,84),(216,84)); W((216,84),(228,84)); s.op(M,ic(6),'MC1456',234,86,inv=True)
    W((224,84),(224,60),(226,60)); C(q(2),'100pF',(226,60),(240,60)); W((240,60),(244,60),(244,86)); W((224,72),(226,72)); R(r(19),'15k',(226,72),(240,72)); W((240,72),(244,72)); W((240,86),(256,86)); G(f'PRE{c}',256,86); W((228,88),(222,88),(222,94)); R(r(18),'15k',(222,94),(222,108)); quiet(222,108)
    W((156,112),(156,124),(180,124)); C(q(1)+'A','3.3pF',(180,124),(194,124)); W((194,124),(212,124),(212,92),(222,92))
    W((120,112),(120,140),(126,140)); s.place('Switch:SW_SPST',f'S{c}','MONITOR',130,140,rp=(130,135,'c'),vp=(130,137,'c')); W((134,140),(140,140)); R(r(16),'68k',(140,140),(154,140)); W((154,140),(160,140)); G('MON',160,140)
    s.write(f'{OUT}/stage{c}a.kicad_sch')
    # ---- sheet b
    new(f'stage{c}b',f'stage {c}, spatial director'); s.text('C  UP / DOWN',14,16,1.7,True); s.text('D  LEFT / RIGHT CONTROL',14,126,1.7,True); s.text('E  FOUR CORNERS',192,16,1.7,True)
    def drv(y,n,i,name,pin,rs):
        s.jack(J(1+2*i),name,18,y); W((18,y),(20,y)); R(r(n),'33k',(20,y),(34,y)); W((34,y),(40,y)); s.jack(J(2+2*i),f'10-PIN SOCKET {pin}',18,y+12); W((18,y+12),(38,y+12),(38,y)); R(r(n+1),rs,(40,y),(54,y)); W((54,y),(64,y)); s.op(A,ic(2+i),'uA741',70,y+2,inv=True)
        W((64,y+4),(60,y+4),(60,y+6)); R(r(n+2),'4.7k',(60,y+6),(60,y+20)); V('GND',60,y+20); W((58,y),(58,y-12)); R(r(n+3),'6.8k',(58,y-12),(72,y-12)); W((72,y-12),(108,y-12)); W((76,y+2),(88,y+2),(88,y+10),(108,y+10)); R(r(n+4),'10k',(84,y-12),(84,y+2),left=True); R(r(n+5),'330',(96,y-12),(96,y+2)); noisy(96,y+2)
    drv(50,20,2,'UP CV IN',2*c-1,'56k'); drv(160,33,3,'RIGHT CV IN',2*c,'68k'); G(f'XL{c}',108,148); G(f'XH{c}',108,170)
    o=lambda n,x,y,m='':s.place(OP,vt(n),'VTL2C3',x,y,mirror=m,rp=(x-6,y-9,'left'),vp=(x+1,y-9,'left'))
    o(2,116,34); o(3,116,56); W((104,52),(108,52)); W((104,52),(104,30),(108,30)); W((104,30),(104,20),(100,20)); G(f'PRE{c}',100,20,180); W((124,38),(130,38),(130,66)); W((124,60),(130,60)); R(r(26),'3.3k',(130,66),(130,80),left=True); V('-15V',130,80,180)
    def amp(y,n,i):
        R(r(n),'27k',(138,y),(152,y)); W((152,y),(166,y)); s.op(M,ic(i),'MC1456',172,y+2,inv=True); W((158,y),(158,y-12)); R(r(n+1),'39k',(158,y-12),(172,y-12)); W((172,y-12),(182,y-12),(182,y+2)); W((178,y+2),(212,y+2)); W((166,y+4),(162,y+4),(162,y+6)); R(r(n+2),'10k',(162,y+6),(162,y+20)); quiet(162,y+20)
    W((124,30),(138,30)); amp(30,27,7); W((124,52),(136,52),(136,84),(138,84)); amp(84,30,8)
    o(4,220,36); o(5,220,60); o(6,220,90,'y'); o(7,220,114,'y'); W((196,32),(196,56),(212,56)); W((196,86),(196,110),(212,110)); W((212,40),(190,40)); G(f'XL{c}',190,40,180); W((212,64),(190,64)); G(f'XH{c}',190,64,180)
    W((228,40),(240,40),(240,94),(228,94)); W((228,64),(234,64),(234,118),(228,118)); W((212,94),(204,94),(204,124)); W((212,118),(204,118)); R(r(43),'3.3k',(204,124),(204,138)); V('-15V',204,138,180)
    for y,n,b in((32,39,'C'),(56,40,'B'),(86,41,'D'),(110,42,'A')): W((228,y),(246,y)); R(r(n),'27k',(246,y),(260,y)); W((260,y),(266,y)); G('BUS '+b,266,y)
    s.write(f'{OUT}/stage{c}b.kicad_sch')
for c in(1,2,3,4): stage(c)
new('outputs','outputs, reverb input and monitor'); s.text('F  OUTPUT AMPLIFIERS',14,14,1.7,True); s.text('G  SURROUND REVERB INPUT (REAR)',136,14,1.7,True); s.text('H  MONITOR (REAR)',136,126,1.7,True)
def summ(x,y,src,rf,rb,cf,i,vf,ro,vo,j,name):
    G(src,x+22,y,180); W((x+22,y),(x+40,y)); s.op(M,f'IC{i}','MC1456',x+46,y+2,inv=True); W((x+28,y),(x+28,y-18),(x+34,y-18)); W((x+28,y-8),(x+34,y-8)); R(rf,vf,(x+34,y-8),(x+48,y-8)); C(cf,'100pF',(x+34,y-18),(x+48,y-18)); W((x+48,y-18),(x+56,y-18),(x+56,y+2)); W((x+48,y-8),(x+56,y-8)); W((x+52,y+2),(x+60,y+2)); W((x+40,y+4),(x+34,y+4),(x+34,y+6)); R(rb,'10k',(x+34,y+6),(x+34,y+20)); quiet(x+34,y+20); R(ro,vo,(x+60,y+2),(x+74,y+2)); s.jack(j,name,x+74,y+2,'R')
for n,(b,w_) in enumerate((('C','orange'),('B','yellow'),('D','orange/white'),('A','yellow/white'))): summ(14,40+50*n,'BUS '+b,f'R{176+3*n}',f'R{178+3*n}',f'C{10+n}',34+n,'39k',f'R{177+3*n}','220',f'J{1+n}',f'OUTPUT {b} ({w_})')
summ(136,152,'MON','R173','R174','C9',33,'68k','R175','15k','J6','MONITOR OUT')
s.jack('J5','REVERB IN',140,60); W((140,60),(144,60)); CP('C14','1uF',(144,60),(158,60)); R('R188','33k',(160,60),(174,60)); W((158,60),(160,60)); W((174,60),(186,60)); s.op(M,'IC38','MC1456',192,62,inv=True); W((186,64),(180,64),(180,66)); R('R190','10k',(180,66),(180,80)); V('GND',180,80); W((178,60),(178,40),(182,40)); R('R189','56k',(182,40),(196,40)); W((196,40),(208,40),(208,62)); W((198,62),(222,62))
for i,b in enumerate('ADBC'): y=38+16*i; W((222,y),(228,y)); R(f'R{191+i}','33k',(228,y),(242,y)); W((242,y),(248,y)); G('BUS '+b,248,y)
W((222,38),(222,86))
s.write(f'{OUT}/outputs.kicad_sch')
new('supplies','IC supplies'); lo={1,2}; mid={3,4,5}
for i in range(1,39):
    x,y=26+37*((i-1)%8),30+38*((i-1)//8); t=(i-1)%8+1 if i<=32 else 6; val='uA741' if t<6 else 'MC1456'; p=s.place(A,f'IC{i}',val,x,y,unit=2,rp=(x+3,y-1,'left'),vp=(x+3,y+1,'left')); a,b=p['7'],p['4']; V('+24V' if t<3 else '+5V' if t<6 else '+15V',*a); V('-5V' if t<3 else '-15V',b[0],b[1],180)
s.text('J  -5 V',14,206,1.7,True); V('-5V',26,214); Z('D13','1N5240',(54,214),(40,214)); W((26,214),(40,214)); W((54,214),(62,214),(62,216)); V('-15V',62,216,180)
s.write(f'{OUT}/supplies.kicad_sch')
s=Sheet(P,'/'+rid,'"A3"','Buchla 204A Quad Spatial Director',CM,'2026-12-24'); s.uuid=rid; s.text('ALL SHEETS',16,18,2,True)
for i,(t_,f) in enumerate(SH): s.subsheet(t_,f+'.kicad_sch',16+100*(i%3),26+26*(i//3),84,14,sid[f],i+2)
s.text('''NOTES
Original part numbers. The drawing shows stage 1 and gives number ranges for stages 2 to 4: resistors +43, ICs +8, VT +7, VR +4, D +3 and C +2 for each stage.
J numbers, C3A, C5A, C7A and D13 (1N5240, not numbered on the original) are added.
(N) and (Q) mark the noisy and the quiet 0 V return on the original. They are one net here. Run them as separate wires back to the power supply.
R9, R21 and R34 are drawn with their values from 1971. Notes in another hand give other values used on one unit in 1984: see the explanation.
The original gives no supply for the MC1456. +15 V and -15 V are assumed.
The layout C2041A also shows .01 uF decoupling capacitors, two 15 uF capacitors and two 22 ohm 1/2 W resistors at the power wires. They are not on the schematic and are not drawn here.
VR1 to VR16 are Clairex CL605 photoresistors, drawn as resistors.''',16,140,1.6)
s.write(f'{OUT}/{P}.kicad_sch'); project(OUT,P,'',[[rid,""]]+[[sid[f],t_] for t_,f in SH])
