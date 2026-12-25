import sys,os; sys.path.insert(0,os.environ.get('KISCH',os.path.dirname(os.path.abspath(__file__))))
from kisch import *
unsure({
 'C5': 'Value worked out from the type number: 9200 uF, 15 V.',
 'C1 C2': 'Value worked out from the type number: 5500 uF, 40 V.',
 'T1 T2 T3': 'Secondary voltage is not on the drawing. 12.6 V centre tapped is assumed.',
})
P='buchla-215A'; OUT=sys.argv[1]; os.makedirs(OUT,exist_ok=True); rid=str(uuid.uuid5(NS,P)); UN='not numbered on the original'
SH=[('Mains, rectifiers and +5 V','raw'),('+15 V and -15 V regulators','regulators')]; sid={f:str(uuid.uuid5(NS,P+f)) for _,f in SH}; A='Buchla200:uA741'
CM=['Buchla drawing B2150A, 3/18/70, revised 6/10','Scan via fluxmonkey.com']
def new(f,t):
    global s,W,G,V,R,C,CP,D,Z,F,N; s=Sheet(P,f'/{rid}/{sid[f]}','"A3"',f'Buchla 215A Power Supply: {t}',CM,'2026-12-24'); W=s.w; V=s.pwr; N=s.nc; G=lambda t,x,y,a=0:s.glabel(t,x,y,a,'passive'); R,C,CP,D,Z,F=[(lambda r,v,p,q,_k=k,**kw:s.two(_k,r,v,p,q,**kw)) for k in('R','C','CP','D','Z','F')]
HI,LO='+24V RAW','-24V RAW'; tr=lambda t,r,v,x,y,**k:s.place(f'Device:Q_{t}_EBC',r,v,x,y,**k)
new('raw','mains, rectifiers and +5 V'); s.text('A  MAINS (DANGEROUS VOLTAGE)',14,18,1.7,True); s.text('B  RECTIFIERS AND +-24 V',112,18,1.7,True); s.text('C  +5 V',204,106,1.7,True); s.text('D  120 Hz REFERENCE',204,18,1.7,True)
s.jack('J1','MAINS',18,40); W((18,40),(20,40)); s.place('Switch:SW_SPST','S1','POWER',24,40,rp=(24,35,'c'),vp=(24,37,'c')); W((28,40),(48,40)); s.jack('J2','MAINS',18,60); W((18,60),(22,60)); F('F1','.5A slow',(22,60),(36,60)); W((36,60),(42,60)); W((48,40),(48,140)); W((42,48),(42,148))
for i,y in((1,44),(2,94),(3,144)):
    s.place('Device:Transformer_1P_SS',f'T{i}','Triad F25X',66,y,rp=(66,y+8,'c'),vp=(66,y+10,'c')); W((48,y-4),(58,y-4)); W((42,y+4),(58,y+4))
    if i!=2: N((74,y))
W((74,48),(82,48),(82,90),(74,90)); W((74,98),(82,98),(82,140),(74,140)); W((82,80),(92,80)); G('a',92,80); W((82,108),(92,108)); G('b',92,108); W((74,94),(154,94)); V('GND',154,94)
W((74,40),(120,40)); D('D1','1N4001',(120,40),(134,40)); W((134,40),(190,40)); W((74,148),(120,148)); D('D3','1N4001',(134,148),(120,148)); W((134,148),(190,148)); W((104,148),(104,60),(146,60)); W((146,60),(146,54)); D('D2','1N4001',(146,54),(146,40)); W((112,40),(112,130)); W((112,130),(140,130),(140,132)); D('D4','1N4001',(140,146),(140,132)); W((140,146),(140,148))
CP('C1','5500uF 40V',(160,66),(160,80)); W((160,40),(160,66)); V('GND',160,80); CP('C2','5500uF 40V',(160,118),(160,132)); W((160,132),(160,148)); W((160,118),(178,118),(178,120)); V('GND',178,120)
W((176,40),(176,32),(180,32)); G(HI,180,32); F('F2','1A slow',(190,40),(204,40)); W((204,40),(212,40)); s.jack('J6','+24V OUT (yellow)',212,40,'R'); W((176,148),(176,156),(180,156)); G(LO,180,156); F('F3','1A slow',(190,148),(204,148)); W((204,148),(212,148)); s.jack('J4','-24V OUT',212,148,'R')
W((92,40),(92,26),(240,26)); D('D8','1N4001',(240,26),(254,26)); W((254,26),(266,26)); W((146,60),(252,60)); D('D9','1N4001',(260,54),(260,40)); W((252,60),(260,60),(260,54)); W((260,40),(260,26)); R('R21','100 2W',(266,26),(280,26)); W((280,26),(286,26)); s.jack('J8','120 Hz REF (blue)',286,26,'R')
s.text('E  GROUND',14,176,1.7,True); s.jack('J3','0V OUT (black)',18,190); s.jack('J5','RETURN (brown)',18,204); W((18,190),(60,190)); W((18,204),(40,204),(40,190)); V('GND',60,190); W((50,190),(50,196)); R('R20','10 2W',(50,196),(50,210)); V('Earth',50,210)
O=lambda *p:[(x+190,y+80) for x,y in p]; w=lambda *p:W(*O(*p)); t=lambda f,r,v,a,b,**k:f(r,v,*O(a,b),**k); g=lambda n,x,y,a=0:V(n,x+190,y+80,a)
G('a',206,120,180); G('b',206,134,180); t(D,'D7','1N4001',(16,40),(30,40)); t(D,'D6','1N4001',(16,54),(30,54)); w((30,54),(36,54),(36,40)); w((30,40),(48,40)); t(CP,'C5','9200uF 15V',(36,58),(36,72)); w((36,54),(36,58)); g('GND',36,72); t(R,'R22','1 5W',(48,40),(62,40)); w((62,40),(76,40)); s.place('Device:Q_PNP_EBC','Q7','2N5194',80+190,42+80,rot=90,mirror='y',rp=(86+190,44+80,'left'),vp=(86+190,46+80,'left')); w((64,40),(64,52)); t(R,'R23','150',(64,52),(78,52)); w((78,52),(80,52)); w((80,46),(80,60)); tr('NPN','Q8','2N3566',82+190,64+80,mirror='y'); w((80,68),(80,76),(102,76),(102,40)); w((84,40),(122,40)); w((86,64),(108,64)); t(R,'R24','2.49k 1%',(108,48),(108,62)); g('+15V',108,48); w((108,62),(108,66)); t(R,'R25','1.5k',(108,66),(108,80)); g('GND',108,80); t(CP,'C6','15uF 20V',(118,40),(118,54)); g('GND',118,54); w((122,40),(122,36)); s.jack('J7','+5V OUT (orange)',122+190,40+80,'R'); g('+5V',122,36)
s.write(f'{OUT}/raw.kicad_sch')
new('regulators','+15 V and -15 V regulators')
def reg(y0,pos):
    y=lambda v:y0+v if pos else y0+88-v; S=lambda *p:[(x,y(v)) for x,v in p]; w=lambda *p:W(*S(*p)); n=pos
    def t(f,r,v,a,b,**k): f(r,v,*S(a,b),**k)
    gg=lambda x,v:V('GND',x,y(v)); s.text('F  +15 V' if pos else 'G  -15 V',14,y0-(2 if pos else 6),1.7,True); raw=HI if pos else LO
    G(raw,18,y(10),180); w((18,10),(86,10)); s.two('R','R1' if pos else 'R2','5 5W',*S((30,14),(30,28))); w((30,10),(30,14)); w((30,28),(30,38))
    q=('NPN','Q1','2N5191') if pos else ('PNP','Q2','2N5194'); tr(*q,32,y(42),mirror='y' if pos else 'xy' if 0 else '',rot=0 if pos else 180,rp=(24,y(42)-1,'right'),vp=(24,y(42)+1,'right')); w((30,46),(30,72)); w((18,72),(180,72)); s.jack('J9' if pos else 'J10','+15V OUT (red)' if pos else '-15V OUT (white)',18,y(72)); V('+15V' if pos else '-15V',46,y(72)+(0),0) if 0 else None
    w((36,42),(44,42),(44,4),(196,4),(196,10)); t(R,'R18' if pos else 'R19','100',(196,10),(196,24)); w((196,24),(196,42))
    # current limiter
    w((30,34),(52,34)); t(R,'R3' if pos else 'R13','1.5k',(52,34),(66,34)); w((66,34),(80,34)); q=('PNP','Q4','2N4248') if pos else ('NPN','Q5','2N3565'); tr(*q,84,y(34),mirror='x' if pos else '',rp=(90,y(34)-1,'left'),vp=(90,y(34)+1,'left')); w((86,30),(86,26)); (Z('D10','1N5233',*S((86,26),(86,12))) if pos else Z('D11','1N5233',*S((86,12),(86,26)))); w((86,12),(86,10)); w((86,28),(100,28)); t(R,'R15' if pos else 'R16','10k',(100,28),(114,28)); w((114,28),(120,28),(120,30) if pos else (120,28)); gg(120,30) if pos else (W((120,y(28)),(126,y(28)),(126,y(28)+2)),V('GND',126,y(28)+2)); w((86,38),(86,42),(92,42)); t(R,'R4' if pos else 'R14','1.5k',(92,42),(106,42)); w((106,42),(140,42))
    return y,w,t
y,w,t=reg(20,True)
W((74,30),(74,64)); R('R17','4.7k',(74,64),(74,78)); W((74,78),(74,92)); V('+15V',56,92); W((140,62),(172,62)); s.op(A,'IC1','SN72741P',178,64,inv=True); W((184,64),(196,64),(196,62)); R('R8','820',(130,74),(130,88)) if 0 else None
Z('D5','1N938 9V',(120,72),(120,86)); W((120,62),(120,72)); W((120,86),(120,92)); R('R8','820',(136,66),(136,80)); W((136,62),(136,66)); V('GND',136,80)
R('R5','6.81k 1%',(156,76),(156,90),left=True); W((156,90),(156,92)); s.pot('R6','1k',156,71,'R'); W((156,74),(156,76)); W((159,71),(166,71),(166,66),(172,66)); W((156,68),(156,56),(146,56),(146,46)); R('R7','4.99k 1%',(146,32),(146,46)); W((146,32),(136,32),(136,34)); V('GND',136,34)
CP('C7','4.7uF',(180,92),(180,106)); V('GND',180,106)
y,w,t=reg(124,False)
W((140,170),(152,170)); W((152,170),(152,156),(172,156)); s.op(A,'IC2','SN72741P',178,158,inv=True); W((184,158),(196,158),(196,170)); V('-15V',56,140,0) if 0 else None
R('R10','20k 1%',(120,142),(120,156)); W((120,140),(120,142)); W((120,156),(120,170)); R('R11','24.9k 1%',(136,150),(136,164)); W((136,164),(136,170)); V('+15V',136,150)
R('R9','10k 1%',(160,142),(160,156)) if 0 else None
CP('C8','4.7uF',(180,126),(180,140)); W((180,126),(188,126),(188,128)); V('GND',188,128)
W((172,160),(166,160),(166,180),(219,180)); s.pot('R26','1k',222,180,'L'); W((222,177),(222,172)); R('R9','10k 1%',(222,158),(222,172)); W((222,158),(222,140),(180,140)); W((222,183),(222,186)); R('R12','820',(222,186),(222,200)); V('GND',222,200)
for i,(hi,lo,c) in((1,(HI,'GND','C3')),(2,('GND',LO,'C4'))):
    x=230+44*(i-1); p=s.place(A,f'IC{i}','SN72741P',x,60,unit=2,rp=(x-3,59,'right'),vp=(x-3,61,'right')); a,b=p['7'],p['4']; W(a,(a[0],48),(x+14,48),(x+14,53)); W(b,(b[0],72),(x+14,72),(x+14,67)); C(c,'.01uF 50V',(x+14,53),(x+14,67))
    if hi=='GND': W((a[0],48),(a[0],44),(a[0]+8,44),(a[0]+8,46)) if 0 else None; W((x+14,48),(x+24,48),(x+24,50)); V('GND',x+24,50); G(lo,b[0],72,270)
    else: G(hi,a[0],48,90); V('GND',b[0],72)
s.text('H  IC SUPPLIES',210,30,1.7,True); s.write(f'{OUT}/regulators.kicad_sch')
s=Sheet(P,'/'+rid,'"A4"','Buchla 215A Power Supply',CM,'2026-12-24'); s.uuid=rid; s.text('ALL SHEETS',16,18,2,True)
for i,(t_,f) in enumerate(SH): s.subsheet(t_,f+'.kicad_sch',16+100*(i%2),26,84,14,sid[f],i+2)
s.text('''NOTES
MAINS VOLTAGE is present at S1, F1 and T1 to T3.
Original part numbers. There is no Q3 or Q6 (deleted in the revision of 6/10). J numbers are added; the output wires go to
Cinch Jones 8-pin sockets. C1 and C2 (Sprague 36D552G040) and C5 (36D922G015) are read from their type numbers.
The centre taps of T1 and T3 are not used. The board connector (pins 1, 2, 4, 5, 7 to 12, 15, 17, 19, 20, 22) is not drawn:
the 1971 layout B2151B puts the power transistors on the regulator board, without a connector.''',16,60,1.6)
s.write(f'{OUT}/{P}.kicad_sch'); project(OUT,P,'',[[rid,""]]+[[sid[f],t_] for t_,f in SH])
