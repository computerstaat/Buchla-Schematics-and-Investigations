import sys,os; sys.path.insert(0,os.environ.get('KISCH',os.path.dirname(os.path.abspath(__file__))))
from kisch import *
unsure({
 'Q517': 'Step from voice 4 to 1 is a race between two signals in the simulation. Check it on the real circuit.',
 'R1 R2': 'Bottom end has no label. 0 V is assumed.',
 'J20 J21': 'STOP input: what drives it is not on the drawing.',
 'Q512 Q515': 'Voices 3 and 4 have no values on the drawing. Those of voice 2 are used.',
 'IC1 IC2 IC3 IC4 IC5 IC6 IC7 IC8 IC9 IC10 IC11 IC12 IC13 IC501 IC502': 'Supply pins are not on the drawing. The usual ones are used.',
})
P='buchla-264'; OUT=sys.argv[1]; os.makedirs(OUT,exist_ok=True); rid=str(uuid.uuid5(NS,P))
SH=[('Sample and hold 1','sh_1'),('Sample and hold 2','sh_2'),('Sample and hold 3','sh_3'),('Sample and hold 4','sh_4'),('Offset, FM and supplies','common'),('Adaptor input','adaptor_in'),('Adaptor voices 1 and 2','adaptor_12'),('Adaptor voices 3 and 4','adaptor_34')]
sid={f:str(uuid.uuid5(NS,P+f)) for _,f in SH}; A,LM,NJ='Buchla200:uA741','Buchla200:LM301A','Device:Q_NJFET_SDG'; UN='not numbered on the original'
CM1=['Buchla drawing B2640-1, 12-3-70, revised 4/71','Scan via fluxmonkey.com (courtesy of Grant Richter)']; CM2=['Buchla drawing B2640-2 (polyphonic adaptor), 12-3-70, revised 4/71',CM1[1]]
def sheet(f,t,cm,paper='"A3"'): return Sheet(P,f'/{rid}/{sid[f]}',paper,t,cm,'2026-12-24')
def tools(s,b,ic):
    n=lambda r:re.sub(r'\d+',lambda m:str(int(m[0])+(ic if r[:2]=='IC' else b)),r,count=1); U=lambda k:(lambda r,v,p,q,**kw:s.two(k,n(r),v,p,q,**kw))
    G=lambda t,x,y,a=0:s.glabel(t,x,y,a,'passive'); return [n]+[U(k) for k in('R','C','CP','D')]+[s.w,G,s.pwr]
def npn(s,r,v,x,y,m=None): return s.place('Device:Q_NPN_EBC',r,v,x,y,mirror=m,rp=(x-4,y+6,'right') if m=='y' and 0 else ((x-4,y-1,'right') if m=='y' else (x+4,y-1,'left')),vp=(x-4,y+1,'right') if m=='y' else (x+4,y+1,'left'))
def pnp(s,r,v,x,y): return s.place('Device:Q_PNP_EBC',r,v,x,y,mirror='x',rp=(x+4,y-1,'left'),vp=(x+4,y+1,'left'))
def section(c):
    s=sheet(f'sh_{c}',f'Buchla 264 Quad Sample and Hold: section {c}',CM1); b=100*(c-1); n,R,C,CP,D,W,G,V=tools(s,b,3*(c-1)); q=lambda k:k+2*(c-1)
    for t,x,y in(('A  PULSE INPUT AND ONE-SHOT',14,20),('B  VOLTAGE INPUT',26,98),('C  SAMPLING AMPLIFIER, SWITCH AND MEMORY',56,166),('D  OUTPUT AMPLIFIER',138,108),('E  IC SUPPLIES',206,30)): s.text(t,x,y,1.7,True)
    s.jack(f'J{c}','PULSE IN',18,60); W((18,60),(26,60)); R('R8','100k',(22,60),(22,74)); V('GND',22,74); C('C2','910pF',(26,60),(42,60)); s.place('Switch:SW_SPST',f'S{c}','TRACK (closed)',34,50,rp=(34,46,'c'),vp=(34,53,'c'),note=UN); W((26,60),(26,50),(30,50)); W((38,50),(42,50),(42,60))
    R('R9','100k',(42,60),(56,60)); W((56,60),(68,60)); s.op(A,n('IC2'),'741',74,58,inv=True,unit=1); R('R11','1M',(60,26),(60,40)); V('+15V',60,26); W((60,40),(60,56),(68,56)); R('R10','10k',(46,42),(60,42)); V('GND',46,42)
    W((60,60),(60,64)); R('R12','10k',(60,64),(60,78)); V('GND',60,78); W((66,60),(66,72)); R('R12A','100k',(66,72),(80,72)); C('C3','910pF',(80,72),(92,72)); W((92,72),(92,58)); W((80,58),(96,58)); W((96,58),(96,74)); R('R19','1M',(96,74),(96,88)); W((96,88),(96,104))
    s.place('Switch:SW_SPDT',f'S{c+4}','IN / COMMON',22,112,mirror='y',rp=(28,107,'c'),vp=(28,117,'c'),note='one pole of a 4PDT switch; '+UN); W((18,110),(18,104)); G('COMMON',18,104,90); W((18,114),(18,128)); s.jack(f'J{c+4}','VOLTAGE IN',18,128,'B')
    R('R13','24.9k 1%',(26,112),(40,112),off=1); W((40,112),(48,112),(48,108),(58,108)); R('R14','100k 1%',(42,112),(42,126)); V('GND',42,126); s.op(LM,n('IC3'),'LM301A',64,110,inv=False,unit=1)
    W((58,112),(54,112),(54,156)); R('R15','10k',(54,156),(70,156)); W((70,156),(126,156),(126,118))
    W((64,114),(64,122)); C('C4','22pF',(64,122),(64,134)); W((64,134),(64,138),(76,138)); R('R16','470k',(76,122),(76,138)); W((76,122),(76,118),(66,118),(66,114)); W((76,118),(88,118)); s.two('D',f'D{q(1)}','1N457',(88,132),(88,118)); R('R17','2.2k',(88,132),(88,146)); V('GND',88,146); R('R20','10k',(88,132),(102,132)); V('-15V',102,132,180)
    R('R18','470',(70,110),(84,110)); W((84,110),(92,110)); s.place(NJ,f'Q{q(1)}','ITE4341',96,108,rot=270,rp=(102,103,'left') if 0 else (106,100,'c'),vp=(106,102,'c')); W((100,110),(112,110)); C('C5','.15uF',(106,110),(106,122)); V('GND',106,122)
    s.place(NJ,f'Q{q(2)}','ITE4339',116,110,rp=(120,109,'left'),vp=(120,111,'left')); R('R22','470',(118,90),(118,104)); V('+15V',118,90); W((118,104),(118,106)); W((118,114),(118,122)); R('R21','150k',(118,122),(118,136)); V('-15V',118,136,180); W((118,118),(144,118))
    s.op(A,n('IC4'),'741',150,120,inv=False,unit=1); W((144,122),(138,122)); R('R23','100k 1%',(138,122),(138,138)); G('OFFSET',138,138,270); W((144,122),(144,132)); R('R25','24.9k 1%',(144,132),(182,132)); R('R24','1k',(156,120),(168,120)); s.two('D',f'D{q(2)}','1N457',(168,120),(180,120)); W((180,120),(196,120)); W((182,120),(182,132)); R('R26','100k',(188,120),(188,134)); V('-15V',188,134,180); s.jack(f'J{c+8}','VOLTAGE OUT',196,120,'R')
    for i,(u,v,hi,lo) in enumerate((('IC2','741','+15V','-15V'),('IC3','LM301A','+15V','-15V'),('IC4','741','+24F','-5'))):
        x=214+22*i; p=s.place(LM if u=='IC3' else A,n(u),v,x,50,unit=2,rp=(x+2,49,'left'),vp=(x+2,51,'left')); a,bb=p['7'],p['4']
        if u=='IC4': G(hi,*a,90); G(lo,*bb,270)
        else: V(hi,*a); V(lo,*bb,180)
    s.write(f'{OUT}/sh_{c}.kicad_sch')
for c in(1,2,3,4): section(c)
s=sheet('common','Buchla 264 Quad Sample and Hold: offset, FM and supplies',CM1,'"A4"'); n,R,C,CP,D,W,G,V=tools(s,0,0)
for t,x,y in(('F  FINE TUNE AND F.M.',14,20),('G  SUPPLIES FOR THE OUTPUT AMPLIFIERS',126,20),('H  COMMON INPUT',126,90)): s.text(t,x,y,1.7,True)
s.pot('R1','10k',24,60,'R'); W((24,57),(24,52)); V('+15V',24,52); W((24,63),(24,68)); V('GND',24,68); R('R3','150k',(27,60),(43,60)); W((43,60),(48,60),(48,48),(74,48))
s.jack('J14','F.M. IN',18,84); W((18,84),(24,84),(24,89)); s.pot('R2','50k AUDIO',24,92,'R'); W((24,95),(24,98)); V('GND',24,98); R('R4','47k',(27,92),(43,92)); CP('C1','1uF',(56,92),(43,92)); W((56,92),(60,92),(60,48))
s.op(A,'IC1','741',80,50,inv=True,unit=1); W((74,52),(70,52),(70,66)); R('R5','6.8k',(70,66),(70,80)); V('GND',70,80); R('R7','33k',(70,64),(86,64)); V('+15V',86,64); W((74,48),(74,34)); R('R6','150k',(74,34),(92,34)); W((92,34),(92,50)); W((86,50),(100,50)); G('OFFSET',100,50)
p=s.place(A,'IC1','741',106,80,unit=2,rp=(108,79,'left'),vp=(108,81,'left')); V('+15V',*p['7']); V('-15V',*p['4'],180)
V('+24V',130,34); R('R401','100',(130,34),(144,34),note=UN); W((144,34),(166,34)); CP('C401','4.7uF',(150,34),(150,46),note=UN); V('GND',150,46); G('+24F',166,34); C('C402','.01uF',(162,34),(162,60),note=UN); W((162,60),(166,60)); G('-5',166,60); s.two('Z','D9','1N5240',(144,60),(158,60)); W((158,60),(162,60)); W((144,60),(140,60)); V('-15V',140,60,180)
s.jack('J13','COMMON IN',130,104); W((130,104),(142,104)); G('COMMON',142,104); s.write(f'{OUT}/common.kicad_sch')
# ---- polyphonic adaptor: original numbers + 500
s=sheet('adaptor_in','Buchla 264 Polyphonic Adaptor: input',CM2); n,R,C,CP,D,W,G,V=tools(s,500,500)
for t,x,y in(('J  STEP ONE-SHOT',30,20),('K  SUSTAIN LINE',30,98),('L  GATE SUPPLIES (inferred)',196,30)): s.text(t,x,y,1.7,True)
s.jack('J15','PULSE IN (KEYBOARD)',16,60); W((16,60),(24,60)); R('R7','10k',(24,60),(38,60)); W((38,60),(42,60)); R('R8','100k',(40,60),(40,74)); V('GNDPWR',40,74); C('C1','910pF',(42,60),(54,60)); W((54,60),(78,60)); R('R9','330k',(56,60),(56,74)); V('-15V',56,74,180); R('R10','33k',(68,60),(68,74)); V('GNDPWR',68,74)
npn(s,'Q503','2N3565',82,60); V('GNDPWR',84,64); W((84,56),(84,48)); R('R11','100k',(84,32),(84,48)); V('+15V',84,32); C('C2','100pF',(84,48),(104,48)); R('R12','10k',(104,32),(104,48)); V('+15V',104,32); W((104,48),(118,48)); W((104,48),(104,52)); R('R13','2.2k',(104,52),(104,66)); npn(s,'Q504','2N3565',106,70,'y'); R('R14','4.7k',(104,74),(104,88)); V('GNDPWR',104,88)
pnp(s,'Q505','2N4248',122,48); V('+15V',124,44); W((124,52),(124,56),(154,56)); W((110,70),(138,70)); C('C3','910pF',(138,56),(138,70)); R('R15','33k',(118,70),(118,84)); V('GNDPWR',118,84); R('R16','47k',(130,70),(130,84)); V('-15V',130,84,180); R('R17','5.6k',(154,56),(154,72)); R('R18','15k',(154,72),(154,88)); V('-15V',154,88,180); W((154,72),(164,72)); G('EMITTERS',164,72)
W((24,60),(24,110)); R('R1','100k',(24,110),(38,110)); W((38,110),(50,110)); R('R2','47k',(40,110),(40,124)); V('GND',40,124); npn(s,'Q501','2N3565',54,110); W((56,114),(56,120)); V('GND',56,120); W((56,106),(56,104),(76,104)); R('R3','22k',(76,88),(76,104)); V('+5V',76,88); R('R4','22k',(76,104),(76,120)); R('R5','22k',(76,120),(76,134)); V('GND',76,134); W((76,120),(84,120)); npn(s,'Q502','2N3565',88,120); W((90,124),(90,130)); V('GND',90,130); R('R6','4.7k',(90,98),(90,112)); V('+5V',90,98); W((90,112),(90,116)); W((90,112),(102,112)); G('SUSTAIN',102,112)
for i in(1,2): p=s.place('74xx:74LS00',f'IC50{i}','MC846',190+24*i,60,unit=5,rp=(194+24*i,59,'left'),vp=(194+24*i,61,'left')); V('+5V',*p['14']); V('GNDPWR',*p['7'])
s.write(f'{OUT}/adaptor_in.kicad_sch')
def voice(s,k,o):
    n,R,C,CP,D,W,G,V=tools(s,500,500); m=11*(k-2); r=lambda x:f'R{x+m if k>1 else x-(10 if x<33 else 11)}'; X=lambda *p:tuple((a+o,b) for a,b in p); H=lambda F,ref,v,a,b,**kw:F(ref,v,(a[0]+o,a[1]),(b[0]+o,b[1]),**kw); w=lambda *p:W(*X(*p)); v=lambda t,x,y,a=0:V(t,x+o,y,a)
    q=lambda x:f'Q{506+3*(k-1)+x}'; cc=3*(k-1); ref2=lambda t,x:f'{t}{500+x}'; NU='value not repeated on the original for voices 3 and 4' if k>2 else ''
    s.text(f'VOICE {k}',14+o,20,2,True)
    w((34,70),(40,70)); 
    if k==1: H(R,'R19','330k',(34,32),(34,48)); v('+15V',34,32); w((34,48),(34,70)); H(R,'R20','6.8k',(34,82),(34,94)); 
    else:
        G(f'STEP{k-1}',12+o,70,180); H(C,f'C{cc+3}','910pF',(12,70),(28,70),note=NU); w((28,70),(34,70)); H(R,r(30),'6.8k',(34,82),(34,94),note=NU); H(R,r(33),'150k',(62,60),(62,76),note=NU); w((62,76),(62,78),(34,78))
    w((34,70),(34,82)); v('GNDPWR',34,94); npn(s,q(0),'2N3565',44+o,70); w((46,74),(46,90)); G('EMITTERS',46+o,90,270); H(R,r(32),'4.7k',(46,50),(46,66),note=NU); H(R,r(31),'10k',(46,32),(46,46),note=NU); v('+15V',46,32); w((46,46),(46,50)); w((46,50),(56,50)); pnp(s,q(1),'2N4248',60+o,50); w((62,46),(62,32)); v('+15V',62,32); w((62,54),(62,60),(114,60))
    if k>2: s.jack(f'J{17+k}',f'STOP {k}',22+o,47); w((22,47),(46,47))
    H(C,f'C{4+cc}','.01uF',(80,60),(80,72),note=NU); H(R,r(34),'22k',(80,72),(80,86),note=NU); v('GNDPWR',80,86); s.two('D',f'D{501+2*(k-1)}','1N457',(80+o,72),(92+o,72)); w((92,72),(92,142)); H(R,f'R{66+k}','4.7k',(100,60),(100,74),note=NU); v('GNDPWR',100,74)
    H(R,r(35),'10k',(114,60),(114,74),note=NU); H(R,r(36),'47k',(114,74),(114,88),note=NU); v('-15V',114,88,180); w((114,74),(124,74)); npn(s,q(2),'2N3566',128+o,74); v('GNDPWR',130,78); w((130,70),(130,56)); H(R,r(37),'1k',(130,40),(130,56),note=NU); v('+5V',130,40); w((130,60),(138 if k<4 else 136,60)); 
    if k<4: G(f'STEP{k}',138+o,60)
    w((136,60),(136,108)); H(R,r(38),'100',(136,108),(136,122),note=NU); s.two('LED',f'D{508+k}','MV50',(136+o,138),(136+o,122)); v('+5V',136,138,180)
    H(C,f'C{5+cc}','910pF',(120,102),(136,102),note=NU); H(R,r(39),'10k',(104,102),(120,102),note=NU); v('+5V',104,102); w((120,102),(120,114),(50,114),(50,124))
    ic=f'IC{501+(k-1)//2}'; odd=k%2==1; s.place('74xx:74LS00',ic,'MC846',34+o,128,unit=4 if odd else 1,mirror='x' if odd else None,rp=(34+o,122,'c'),vp=(34+o,134,'c')); s.place('74xx:74LS00',ic,'MC846',56+o,126,unit=3 if odd else 2,mirror=None if odd else 'x',rp=(56+o,120,'c'),vp=(56+o,132,'c'))
    w((40,128),(50,128)); w((22,126),(28,126)); G('SUSTAIN',22+o,126,180); w((62,126),(70,126),(70,146)); w((70,138),(24,138),(24,130),(28,130)); H(R,r(40),'15k',(54,146),(70,146),note=NU); v('+15V',54,146); s.two('D',f'D{502+2*(k-1)}','1N457',(70+o,132),(84+o,132)); w((84,132),(92,132))
    H(R,f'R{62+k}','470k',(92,142),(92,156),note=NU); v('-15V',92,156,180); w((92,142),(108,142)); s.jack(f'J{15+k}',f'PULSE OUT {k}',108+o,142,'R')
for f,(a,b) in(('adaptor_12',(1,2)),('adaptor_34',(3,4))):
    s=sheet(f,f'Buchla 264 Polyphonic Adaptor: voices {a} and {b}',CM2); voice(s,a,8); voice(s,b,164); s.write(f'{OUT}/{f}.kicad_sch')
s=Sheet(P,'/'+rid,'"A4"','Buchla 264 Quad Sample and Hold, Polyphonic Adaptor',CM1[:1]+CM2,'2026-12-24'); s.uuid=rid
s.text('ALL SHEETS',16,18,2,True)
for i,(t,f) in enumerate(SH): s.subsheet(t,f+'.kicad_sch',16+52*(i%4),26+28*(i//4),44,14,sid[f],i+2)
s.text('''NOTES
Sample and hold 1 keeps the numbers of drawing B2640-1. Sections 2, 3 and 4 add 100, 200 and 300 to R and C.
IC1 to IC13, Q1 to Q8 and D1 to D9 are the original numbers for all four sections.
The polyphonic adaptor (drawing B2640-2) has its own R1, C1, Q1... so 500 is added to every number: its R7 is R507.
Voices 3 and 4 are drawn without values. They repeat voice 2, and the part counts on the drawing (70 R, 14 C, 17 Q) agree.
S, J, R401, C401 and C402 are not numbered on the original.
Inferred: 0 V at the bottom of R1 and R2 (no symbol drawn), supply pins of the ICs, the switch wiring at STOP 3 and STOP 4.
GND is "0" and "0V". GNDPWR is "0 (noisy)" on the adaptor board, kept apart as on the original.''',16,88,1.5)
s.write(f'{OUT}/{P}.kicad_sch'); project(OUT,P,'',[[rid,""]]+[[sid[f],t] for t,f in SH])
