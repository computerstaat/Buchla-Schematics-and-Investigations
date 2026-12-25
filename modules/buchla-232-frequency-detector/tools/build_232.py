import sys,os; sys.path.insert(0,os.environ.get('KISCH',os.path.dirname(os.path.abspath(__file__))))
from kisch import *
unsure({
 'C103': 'No value on the drawing. 2.2 nF works in the simulation.',
 'Z2': 'Type not on the drawing. 10 V is assumed.',
 'IC2 IC13': '+ and - inputs are exchanged against the drawing. As drawn it cannot work.',
 'U1 U2 U3 U4 U5 U6 U7': 'Type or data not on the drawing. The lamp and resistor values in the simulation are assumed.',
 'IC1 IC3 IC4 IC5 IC6 IC7 IC8 IC9 IC10 IC11 IC12 IC14': 'Pin numbers are not on the drawing. The usual ones are used.',
})
P='buchla-232'; OUT=sys.argv[1]; os.makedirs(OUT,exist_ok=True); rid=str(uuid.uuid5(NS,P)); UN='not numbered on the original'
SH=[('Level control and transfer gate','agc'),('Tracking filter, stages 1 and 2','filter12'),('Tracking filter, stages 3 and 4','filter34'),('Tracking filter, stage 5','filter5'),('Square wave and pulse','trigger'),('Frequency to voltage','logramp'),('IC supplies','supplies')]
sid={f:str(uuid.uuid5(NS,P+f)) for _,f in SH}; A,LM,OP='Buchla200:uA741','Buchla200:LM301A','Buchla200:OPTO'
CM=['Buchla drawing B2320, 2-20-72 (marked obsolete)','Scan via fluxmonkey.com']
def new(f,t):
    global s,W,G,V,R,C,CP,D,Z,N; s=Sheet(P,f'/{rid}/{sid[f]}','"A3"',f'Buchla 232 Frequency Detector: {t}',CM,'2026-12-24'); W=s.w; V=s.pwr; N=s.nc; G=lambda t,x,y,a=0:s.glabel(t,x,y,a,'passive'); R,C,CP,D,Z=[(lambda r,v,p,q,_k=k,**kw:s.two(_k,r,v,p,q,**kw)) for k in('R','C','CP','D','Z')]
def opto(ref,x,y): s.place(OP,ref,'OPTO',x,y,rp=(x,y+8,'c'),vp=(x,y+10,'c'),note='type and number not given on the original')
def bridge(x,y,d,c):
    "rectifier: (x,y) is fed by the signal, column x is negative, column x+30 positive"
    W((x,y),(x+30,y)); W((x,y),(x,y+4)); W((x+30,y),(x+30,y+4)); D(f'D{d}','1N457',(x,y+18),(x,y+4)); D(f'D{d+1}','1N457',(x+30,y+4),(x+30,y+18)); W((x,y+18),(x,y+38)); W((x+30,y+18),(x+30,y+38))
    D(f'D{d+2}','1N457',(x,y+38),(x,y+52)); D(f'D{d+3}','1N457',(x+30,y+52),(x+30,y+38)); V('GND',x,y+52); V('GND',x+30,y+52); CP(c,'56uF 6V',(x+22,y+20),(x+8,y+20)); W((x,y+20),(x+8,y+20)); W((x+22,y+20),(x+30,y+20))
# --- level control
new('agc','level control and transfer gate'); s.text('A  PHASE SHIFTER',14,14,1.7,True); s.text('B  CONSTANT LEVEL AMPLIFIER',104,14,1.7,True); s.text('C  LEVEL DETECTOR',216,14,1.7,True); s.text('D  TRANSFER GATE',14,112,1.7,True)
s.jack('J1','SIGNAL IN',18,40); W((18,40),(26,40)); C('C1','.1uF',(26,40),(40,40)); W((40,40),(50,40)); W((44,40),(44,42)); C('C2','.047uF',(44,42),(44,56)); W((44,56),(44,60)); R('R1','47k',(44,60),(44,74)); V('GND',44,74); R('R2','47k',(50,40),(64,40)); W((44,56),(74,56),(74,52),(78,52))
W((64,40),(76,40)); W((64,40),(64,60)); R('R3','2.2k',(64,60),(64,74)); V('GND',64,74); W((70,40),(70,48),(78,48)); s.op(A,'IC1','LM307N',84,50,inv=True); R('R4','2.2k',(76,40),(90,40)); W((90,50),(98,50),(98,40)); W((90,40),(104,40)); R('R5','2.2k',(104,40),(118,40)); W((118,40),(124,40)); s.op(A,'IC2','LM307N',130,42,inv=True); W((124,44),(112,44),(112,48)); V('GND',112,48)
W((118,40),(118,58),(122,58)); opto('U1',130,62); W((138,58),(142,58),(142,42)); W((136,42),(176,42)); W((156,42),(156,26)); R('R6','470',(156,26),(170,26)); s.jack('J2','CONSTANT AMPLITUDE OUT',170,26,'R'); W((176,42),(212,42)); G('AGC',212,42); R('R7','220',(176,42),(176,56)); bridge(176,56,1,'C3')
W((138,66),(156,66),(156,86),(176,86)); W((206,90),(196,90)); R('R8','220',(196,90),(182,90)); W((182,90),(166,90),(166,108),(108,108),(108,134),(122,134)); opto('U2',130,130); W((138,134),(150,134),(150,102),(112,102),(112,66),(122,66))
s.jack('J3','TRANSFER GATE IN',18,126); W((18,126),(28,126)); CP('C4','1uF',(28,126),(42,126)); R('R9','10k',(46,126),(60,126)); W((42,126),(46,126)); W((60,126),(122,126)); R('R10','2.2k',(80,126),(80,140)); V('GND',80,140); W((138,126),(170,126)); W((160,126),(160,144),(170,144)); R('R11','6.8k',(170,126),(184,126)); W((184,126),(190,126),(190,146)); s.op(A,'IC3','LM307N',176,146,inv=True); W((170,148),(156,148)); R('R12','10k',(142,148),(156,148)); W((142,148),(136,148),(136,152)); V('GND',136,152); W((182,146),(198,146)); R('R13','470',(198,146),(212,146)); s.jack('J4','TRANSFER GATE OUT',212,146,'R')
s.write(f'{OUT}/agc.kicad_sch')
# --- tracking filter
def stage(n,y0,src,dst):
    r=lambda k:f'R{14+k+8*(n-1)}'; Y=lambda *p:[(x,y+y0) for x,y in p]; w=lambda *p:W(*Y(*p)); t=lambda f,ref,v,a,b:f(ref,v,*Y(a,b)); g=lambda x,y:V('GND',x,y+y0); s.text(f'{"EFGHI"[n-1]}  STAGE {n}',14,y0+14,1.7,True)
    G(src,18,y0+30,180); w((18,30),(26,30)); t(R,r(0),'220k',(26,30),(40,30)); w((40,30),(84,30)); w((54,30),(54,34)); t(C,f'C{3+2*n}','.1uF',(54,34),(54,48)); w((54,48),(54,70)); t(R,r(1),'47k',(54,70),(54,84)); V('-15V',54,y0+84,180); w((54,66),(76,66))
    s.place('Device:Q_NPN_EBC',f'Q{n}','2N3565',78,y0+62,mirror='y',rp=(72,y0+61,'right'),vp=(72,y0+63,'right')); w((76,58),(76,54)); t(R,r(3),'1k',(76,40),(76,54)); V('+15V',76,y0+40); w((82,62),(110,62))
    s.op(A,f'IC{3+n}','LM307N',90,y0+32,inv=False); w((84,34),(82,34),(82,48),(124,48)); t(R,r(2),'2.2k',(124,48),(124,62)); g(124,62); w((96,32),(160,32)); t(R,r(4),'3.3k',(110,32),(110,48)); t(R,r(5),'15k',(110,48),(110,62)); w((110,62),(110,74),(116,74)); opto(f'U{2+n}',124,y0+78); w((132,74),(140,74),(140,78)); g(140,78)
    t(R,r(6),'220',(160,32),(160,46)); bridge(160,y0+46,1+4*n,f'C{4+2*n}'); w((190,76),(186,76)); t(R,r(7),'220',(186,76),(172,76)); w((172,76),(150,76),(150,92),(112,92),(112,82),(116,82)); w((132,82),(160,82)); w((160,32),(204,32)); G(dst,204,y0+32)
F=['AGC','F1','F2','F3','F4','SINE']
new('filter12','tracking filter, stages 1 and 2'); stage(1,0,F[0],F[1]); stage(2,104,F[1],F[2]); s.write(f'{OUT}/filter12.kicad_sch')
new('filter34','tracking filter, stages 3 and 4'); stage(3,0,F[2],F[3]); stage(4,104,F[3],F[4]); s.write(f'{OUT}/filter34.kicad_sch')
new('filter5','tracking filter, stage 5'); stage(5,0,F[4],F[5]); W((196,32),(196,20),(208,20)); R('R54','470',(208,20),(222,20)); s.jack('J5','FUNDAMENTAL OUT',222,20,'R'); s.write(f'{OUT}/filter5.kicad_sch')
# --- trigger
new('trigger','square wave and pulse'); s.text('J  SCHMITT TRIGGER',14,14,1.7,True); s.text('K  200 us PULSE',104,14,1.7,True)
def lm(ref,x,y): s.op(LM,ref,'LM301A',x,y,inv=False); N((x,y+4)); N((x+2,y+4))
G('SINE',18,40,180); W((18,40),(24,40)); R('R55','10k',(24,40),(38,40)); W((38,40),(56,40)); lm('IC9',62,42); W((46,40),(46,28),(50,28)); R('R56','68k',(50,28),(64,28)); W((64,28),(76,28),(76,42)); W((56,44),(50,44),(50,50)); R('R101','10k',(50,50),(50,64),note=UN); V('GND',50,64); W((68,42),(90,42)); W((84,42),(84,46)); R('R102','6.8k',(84,46),(84,60),note=UN); W((84,60),(84,66)); R('R103','1k',(84,66),(84,80),note=UN); V('GND',84,80); W((84,63),(94,63)); s.jack('J6','SQUARE WAVE OUT',94,63,'R')
C('C15','100pF',(90,42),(104,42)); W((104,42),(126,42),(126,50),(144,50)); R('R104','68k',(112,28),(112,42),note=UN); V('+15V',112,28); W((112,42),(112,58)); R('R57','15k',(112,58),(112,72)); V('GND',112,72); lm('IC10',150,48); W((144,46),(136,46),(136,70)); R('R105','68k',(136,70),(136,84),note=UN); V('GND',136,84); W((156,48),(190,48)); G('PULSE',190,48); C('C101','910pF',(172,48),(172,62),note=UN); W((172,62),(172,70)); W((136,66),(148,66)); R('R106','68k',(148,66),(162,66),note=UN); W((162,66),(172,66)); D('D26','1N457',(172,84),(172,70)); V('GND',172,84)
s.write(f'{OUT}/trigger.kicad_sch')
# --- log ramp
new('logramp','frequency to voltage'); s.text('L  LOGARITHMIC RAMP',14,12,1.7,True); s.text('M  SAMPLE AND HOLD',180,12,1.7,True); s.text('N  OUTPUT AMPLIFIER',204,112,1.7,True)
npn=lambda ref,v,x,y,**k:s.place('Device:Q_NPN_EBC',ref,v,x,y,**k); pnp=lambda ref,v,x,y,**k:s.place('Device:Q_PNP_EBC',ref,v,x,y,**k); nr=lambda r,v,a,b:R(r,v,a,b,note=UN); nn='one half of the matched pair Q7'
G('PULSE',14,40,180); W((14,40),(20,40)); D('D25','1N457',(20,40),(34,40)); W((34,40),(40,40)); nr('R107','22k',(40,40),(40,54)); W((40,54),(40,60)); nr('R108','1k',(40,60),(40,74)); V('GND',40,74); W((40,56),(54,56)); npn('Q71','2N2976',58,56,rp=(52,50,'right'),vp=(52,52,'right'),note=nn); nr('R109','150k',(60,24),(60,38)); V('+15V',60,24); W((60,38),(60,52)); W((60,44),(68,44))
pnp('Q6','2N4248',72,44,mirror='x',rp=(78,43,'left'),vp=(78,45,'left')); Z('Z1','1N5233',(74,40),(74,26)); V('+15V',74,26); W((74,48),(74,66)); W((60,60),(60,72)); W((60,66),(96,66),(96,60)); nr('R110','6.8k',(60,72),(60,86)); V('-15V',60,86,180); npn('Q72','2N2976',98,56,mirror='y',rp=(92,55,'right'),vp=(92,57,'right'),note=nn)
C('C102','.15uF poly',(96,24),(96,38),note=UN); V('+15V',96,24); W((96,38),(96,52)); pnp('Q8','2N4248',116,32,rot=180,rp=(110,31,'right'),vp=(110,33,'right')); W((114,28),(114,24)); V('+15V',114,24); W((114,36),(114,44)); W((96,44),(124,44)); nr('R112','1.5k',(126,18),(126,32)); V('+15V',126,18); W((120,32),(132,32)); nr('R113','15k',(132,32),(146,32)); C('C103','no value',(146,32),(160,32),note=UN+', and it has no value there'); G('PULSE',160,32)
s.place('Buchla200:LM302','IC11','LM302N',130,46,rp=(134,51,'left'),vp=(134,53,'left')); W((136,46),(142,46)); nr('R114','3.3k',(142,46),(156,46)); W((156,46),(214,46)); W((160,46),(160,48)); nr('R115','4.99k 1%',(160,48),(160,62)); W((160,62),(160,66)); nr('R116','150',(160,66),(160,80)); V('GND',160,80); W((102,56),(106,56),(106,62),(160,62)); W((120,62),(120,66)); nr('R111','15k',(120,66),(120,80)); V('-15V',120,80,180)
nr('R117','1M',(180,18),(180,32)); V('+15V',180,18); W((180,32),(180,60)); nr('R118','10k',(180,60),(180,74)); V('GND',180,74); lm('IC12',204,34); W((180,36),(198,36)); W((198,32),(192,32),(192,46)); W((210,34),(214,34)); D('D27','1N457',(228,34),(214,34)); W((228,34),(258,34),(258,42)); D('D28','1N457',(244,34),(244,20)); G('PULSE',244,20,90)
s.op(LM,'IC13','LM301A',220,48,inv=False); C('C104','22pF',(220,52),(220,66),note=UN,left=True); W((222,52),(240,52),(240,54)); nr('R121','470k',(230,52),(230,66)); W((220,66),(230,66)); D('D29','1N457',(240,68),(240,54)); W((240,68),(240,74)); nr('R122','2.2k',(226,74),(240,74)); V('-15V',226,74,180); nr('R123','10k',(240,74),(254,74)); V('GND',254,74)
W((226,48),(238,48)); W((232,48),(232,40),(233,40)); nr('R120','1M',(233,40),(245,40)); W((245,40),(248,40),(248,34)); nr('R119','470',(238,48),(252,48)); W((252,48),(254,48)); s.place('Device:Q_NJFET_SDG','Q9','2N4392',258,46,rot=270,rp=(262,40,'left'),vp=(262,42,'left')); W((262,48),(282,48)); C('C105','.15uF poly',(272,48),(272,62),note=UN); V('GND',272,62)
s.place('Device:Q_NJFET_SDG','Q10','2N4339',286,48,rp=(290,47,'left'),vp=(290,49,'left')); W((288,44),(288,40)); V('+15V',288,40); W((288,52),(288,92)); nr('R124','68k',(288,92),(288,106)); V('-15V',288,106,180); W((214,50),(208,50),(208,88),(288,88)); W((208,88),(208,122),(234,122))
s.op(A,'IC14','LM307N',240,124,inv=False); W((246,124),(252,124)); nr('R127','220',(252,124),(266,124)); W((266,124),(284,124)); s.jack('J7','FREQUENCY VOLTAGE OUT',284,124,'R'); W((234,126),(228,126),(228,144)); nr('R125','68k',(228,144),(228,158)); V('GND',228,158); W((228,140),(240,140)); nr('R126','47k',(240,140),(254,140)); W((254,140),(270,140),(270,124))
s.write(f'{OUT}/logramp.kicad_sch')
# --- supplies
new('supplies','IC supplies'); s.text('O  SUPPLIES (pin numbers inferred, except for +24 V and -5 V at IC11 and IC14)',14,14,1.7,True)
for i in range(1,15):
    x,y=30+34*((i-1)%7),46+50*((i-1)//7); l,v=(LM,'LM301A') if i in(9,10,12,13) else ('Buchla200:LM302','LM302N') if i==11 else (A,'LM307N'); p=s.place(l,f'IC{i}',v,x,y,unit=2,rp=(x+3,y-1,'left'),vp=(x+3,y+1,'left')); hi=i in(11,14); V('+24V' if hi else '+15V',*p['7']); V('-5V' if hi else '-15V',*p['4'],180)
W((30,150),(40,150)); V('-5V',30,150); Z('Z2','10V, no type given',(54,150),(40,150),note=UN); W((54,150),(64,150)); V('-15V',64,150,180)
s.write(f'{OUT}/supplies.kicad_sch')
s=Sheet(P,'/'+rid,'"A4"','Buchla 232 Frequency Detector',CM,'2026-12-24'); s.uuid=rid; s.text('ALL SHEETS',16,16,2,True)
for i,(t,f) in enumerate(SH): s.subsheet(t,f+'.kicad_sch',16+100*(i%2),22+22*(i//2),84,12,sid[f],i+2)
s.text('''NOTES
R1 to R57 (as far as marked), C1 to C15, Q, Z1 and IC numbers are the original's. R101 up, C101 up, D, U, J and Z2 numbers are added.
D1 to D29 are 1N457, as on the parts list: the count on the drawing is exactly 29. Q71 and Q72 are the halves of Q7.
IC2 and IC13: the original marks "+" at the input that is wired for negative feedback in IC2, and at the feedback input
of IC13. Neither can work that way, so both are drawn with the inputs exchanged. IC2's unused input goes to GND.
C103 has no value on the original. The five filter stages are equal ("values here are typ. for following four stages").
U1 to U7 are photoresistors with an LED; no type is given. "Q" (quiet 0 V) is drawn as GND.''',16,112,1.6)
s.write(f'{OUT}/{P}.kicad_sch'); project(OUT,P,'',[[rid,""]]+[[sid[f],t] for t,f in SH])
