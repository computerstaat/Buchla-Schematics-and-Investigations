import sys,os; sys.path.insert(0,os.environ.get('KISCH',os.path.dirname(os.path.abspath(__file__))))
from kisch import *
unsure({
 'R22 R23 R122 R123 R222 R223 R322 R323': 'Assumed to exist once per channel. The drawing does not say.',
 'IC1 IC2 IC3 IC4 IC101 IC102 IC103 IC104 IC201 IC202 IC203 IC204 IC301 IC302 IC303 IC304': 'Pin numbers are not on the drawing. The usual ones are used.',
})
P='buchla-292'; OUT=sys.argv[1]; os.makedirs(OUT,exist_ok=True); rid=str(uuid.uuid5(NS,P)); UN='not numbered on the original'
SH=[(f'Channel {c}',f'ch{c}') for c in(1,2,3,4)]+[('Supply and shared parts','supply')]; sid={f:str(uuid.uuid5(NS,P+f)) for _,f in SH}
CM=['Buchla drawing B2920, 7-1-70 (marked "OBS")','Scan via fluxmonkey.com']; A='Buchla200:uA741'
def new(f,t):
    global s,W,V,G,R,C,CP,Z; s=Sheet(P,f'/{rid}/{sid[f]}','"A3"',f'Buchla 292 Lopass Filter: {t}',CM,'2026-12-24'); W=s.w; V=s.pwr; G=lambda t,x,y,a=0:s.glabel(t,x,y,a,'passive'); R,C,CP,Z=[(lambda r,v,p,q,_k=k,**kw:s.two(_k,r,v,p,q,**kw)) for k in('R','C','CP','Z')]
def ch(c):
    k=100*(c-1); r=lambda n:f'R{n+k}'; q=lambda n:f'C{n+k}'; d=lambda n:f'D{n+k}'; ic=lambda n:f'IC{n+k}'; pp,mm=f'+15 CH{c}',f'-15 CH{c}'; z='1N5228B'
    new(f'ch{c}',f'channel {c}'); s.text('A  CONTROL AND INPUT',14,18,1.7,True); s.text('B  DIODE CHAIN',122,18,1.7,True); s.text('C  FOLLOWER AND FEEDBACK',200,18,1.7,True); s.text('D  OUTPUT',262,40,1.7,True); s.text('E  MODE SWITCH (one switch, two poles)',150,166,1.7,True)
    s.pot(r(1),'10k',30,50,'R'); V('+15V',30,47); V('GND',30,53); W((33,50),(34,50)); R(r(2),'49.9k 1%',(34,50),(48,50)); W((48,50),(82,50)); s.jack(f'J{c}1','CV IN',18,74); W((18,74),(34,74)); R(r(3),'49.9k 1%',(34,74),(48,74)); W((48,74),(56,74),(56,50))
    W((66,50),(66,44)); R(r(6),'150k',(66,44),(66,30),left=True); G(pp,66,30,90); W((82,46),(78,46),(78,42)); R(r(7),'10k',(78,42),(78,28)); V('GND',78,28,180); s.op(A,ic(1),'SN72741P',88,48,inv=False)
    W((94,48),(110,48)); W((72,50),(72,64),(74,64)); R(r(11),'24.9k 1%',(74,64),(88,64)); W((88,64),(100,64)); W((100,48),(100,66)); R(r(12),'33k',(100,66),(100,80)); W((100,80),(100,87)); s.pot(r(13),'5k trim',100,90,'L'); W((100,93),(100,100)); R(r(14),'33k',(100,100),(100,114)); W((100,114),(100,122))
    W((72,64),(72,68)); R(r(8),'68k',(72,68),(72,82),left=True); W((72,82),(72,96)); R(r(9),'47k',(72,96),(72,110),left=True); W((72,110),(72,120),(82,120)); W((97,90),(78,90),(78,120)); s.op(A,ic(2),'SN72741P',88,122,inv=True); W((94,122),(110,122)); W((82,124),(78,124),(78,128)); R(r(10),'10k',(78,128),(78,142)); V('GND',78,142)
    s.jack(f'J{c}2','AUDIO IN',18,90); W((18,90),(24,90)); R(r(4),'15k',(24,90),(38,90)); W((38,90),(72,90)); W((50,90),(50,96)); R(r(5),'33k',(50,96),(50,110)); W((50,110),(50,152),(176,152))
    Z(d(1),z,(110,48),(124,48)); W((124,48),(136,48)); Z(d(2),z,(136,48),(150,48)); W((150,48),(170,48)); W((130,48),(130,60)); C(q(1),'.1uF',(130,60),(130,74)); W((130,74),(130,96)); W((130,85),(124,85)); V('GND',124,85); C(q(2),'.1uF',(130,96),(130,110)); W((130,110),(130,122))
    Z(d(6),z,(124,122),(110,122)); W((124,122),(136,122)); Z(d(5),z,(150,122),(136,122)); W((150,122),(170,122)); W((156,48),(156,56)); Z(d(3),z,(156,56),(156,70)); W((156,70),(156,98)); Z(d(4),z,(156,98),(156,112)); W((156,112),(156,122))
    CP(q(3),'.47uF tant',(184,48),(170,48)); CP(q(4),'.47uF tant',(170,122),(184,122)); W((184,48),(190,48),(190,122)); W((184,122),(214,122)); W((156,85),(226,85)); W((174,85),(174,90)); C(q(5),'.01uF',(174,90),(174,104)); V('GND',174,104)
    W((212,85),(212,78)); R(r(16),'10M',(212,78),(212,64),left=True); W((212,64),(212,56),(219,56)); s.pot(r(15),'100k trim',222,56,'L'); G(pp,222,53,90); G(mm,222,59,270)
    W((202,85),(202,92)); R(r(17),'680',(202,92),(202,106)); W((202,106),(202,140),(170,140),(170,148),(176,148)); s.op('Buchla200:LM302',ic(3),'LM302',232,87,inv=False); W((238,87),(252,87)); W((244,87),(244,150),(230,150)); C(q(6),'.022uF',(214,122),(228,122)); W((228,122),(244,122))
    s.place('Switch:SW_SP3T',f'S{c}1','GATE / 6 dB / 20 dB',180,150,mirror='y',rp=(180,157,'c'),vp=(180,160,'c'),note='S1 on the original, C&K 7211'); W((176,150),(168,150),(168,152)); W((184,150),(192,150)); G('SWITCH RETURN',192,150)
    p=s.place('Switch:SW_SP3T',f'S{c}2','GATE / 6 dB / 20 dB',226,150,mirror='y',rp=(226,157,'c'),vp=(226,160,'c'),note='the other pole of S1'); s.nc(p['1']); s.nc(p['2']); W((222,152),(208,152),(208,122))
    R(r(18),'15k',(252,87),(266,87)); W((266,87),(278,87)); W((270,87),(270,62),(276,62)); C(q(7),'100pF',(276,62),(290,62)); W((270,74),(276,74)); R(r(19),'82k',(276,74),(290,74)); W((290,62),(298,62),(298,89)); W((290,74),(298,74)); s.op(A,ic(4),'SN72741P',284,89,inv=True); W((290,89),(300,89)); W((278,91),(274,91),(274,96)); R(r(20),'10k',(274,96),(274,110)); V('GND',274,110); R(r(21),'220',(300,89),(314,89)); s.jack(f'J{c}3','OUT',314,89,'R')
    s.text('F  SUPPLY',14,176,1.7,True)
    for i,(n,l,a) in enumerate((('+15V',pp,0),('-15V',mm,180))): y=190+22*i; V(n,24,y,a); W((24,y),(30,y)); R(r(22+i),'10',(30,y),(44,y)); W((44,y),(50,y)); G(l,50,y)
    for i in range(4):
        x=100+30*i; o=s.place(A if i!=2 else 'Buchla200:LM302',ic(i+1),'SN72741P' if i!=2 else 'LM302',x,200,unit=2,rp=(x+3,199,'left'),vp=(x+3,201,'left')); hi,lo=o['7'],o['4']; G(pp,*hi,90 if hi[1]<lo[1] else 270); G(mm,*lo,270 if hi[1]<lo[1] else 90)
    s.write(f'{OUT}/ch{c}.kicad_sch')
for c in(1,2,3,4): ch(c)
new('supply','supply and shared parts'); s.text('SUPPLY',14,20,1.7,True)
for j,(n,y,a) in enumerate((('+15V',34,0),('GND',54,0),('-15V',74,180))): s.jack(f'J5{j+1}',{'GND':'0V QUIET'}.get(n,n),30,y); W((30,y),(50,y)); V(n,50,y,a)
s.text('SHARED BY ALL FOUR SWITCHES',90,20,1.7,True); G('SWITCH RETURN',110,34,180); W((110,34),(120,34),(120,40)); R('R24','10',(120,40),(120,54)); V('GND',120,54); s.text('R24 "occurs once" on the original.\nIts lower end goes to the panel (chassis), drawn here as GND.',90,70,1.4)
s.write(f'{OUT}/supply.kicad_sch')
s=Sheet(P,'/'+rid,'"A4"','Buchla 292 Lopass Filter (1970)',CM,'2026-12-24'); s.uuid=rid; s.text('ALL SHEETS',16,18,2,True)
for i,(t,f) in enumerate(SH): s.subsheet(t,f+'.kicad_sch',16+68*(i%3),26+28*(i//3),58,14,sid[f],i+2)
s.text('''NOTES
The original draws one channel "x4". Channel 1 keeps the original numbers; channels 2, 3 and 4 add 100, 200 and 300.
R22 and R23 are drawn once per channel, because the original says "occurs once" only at R24.
IC pin numbers are not on the original. The usual 8-pin numbers are used.
"0 V" and the chassis symbol are both drawn as GND. J numbers are added. S1 is drawn as its two poles, S11 and S12 (S21 and S22 in channel 2, and so on).
D1 to D6 are 3.9 V zener diodes used as voltage-controlled resistors; the direction of each is as on the original.''',16,96,1.6)
s.write(f'{OUT}/{P}.kicad_sch'); project(OUT,P,'',[[rid,""]]+[[sid[f],t] for t,f in SH])
