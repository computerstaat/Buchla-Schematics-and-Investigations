import sys,os; sys.path.insert(0,os.environ.get('KISCH',os.path.dirname(os.path.abspath(__file__))))
from kisch import *
unsure({
 'R12': 'Far end has no label. 0 V is assumed.',
 'VT1 VT2 VT3 VT4 VT5 VT6 VT7 VT8': 'Vactrol data is assumed in the simulation.',
 'IC1 IC2 IC3 IC4 IC5 IC6 IC7 IC8 IC9 IC10': 'Pin numbers are not on the drawing. The usual ones are used.',
})
P='buchla-291'; OUT=sys.argv[1]; os.makedirs(OUT,exist_ok=True); rid=str(uuid.uuid5(NS,P)); UN='not numbered on the original'
SH=[x for h in(1,2) for x in((f'Filter {h}: audio',f'audio{h}'),(f'Filter {h}: control',f'control{h}'))]+[('Supply','supply')]; sid={f:str(uuid.uuid5(NS,P+f)) for _,f in SH}
CM=['Buchla drawing B2910, 12-15-70, revised 1971 and 12-75','Scan via fluxmonkey.com']; A,OP='Buchla200:uA741','Buchla200:OPTO'
def new(f,t):
    global s,W,V,G,R,C,CP,Z,D; s=Sheet(P,f'/{rid}/{sid[f]}','"A3"',f'Buchla 291 Dual Bandpass Filter: {t}',CM,'2026-12-24'); W=s.w; V=s.pwr; G=lambda t,x,y,a=0:s.glabel(t,x,y,a,'passive'); R,C,CP,Z,D=[(lambda r,v,p,q,_k=k,**kw:s.two(_k,r,v,p,q,**kw)) for k in('R','C','CP','Z','D')]
def names(h):
    k=h-1; return (lambda n:f'R{n+50*k}'),(lambda n:f'C{n+10*k}'),(lambda n:f'IC{n+5*k}'),(lambda n:f'VT{n+4*k}'),(lambda n:n+4*k)
def fet(ref,x,y): s.place('Device:Q_NJFET_SDG',ref,'2N3958',x,y,rp=(x+4,y-1,'left'),vp=(x+4,y+1,'left'),note='half of a dual transistor')
def vt(ref,x,y): s.place(OP,ref,'VTL2C3',x,y,rp=(x-4,y+10,'c'),vp=(x+4,y+10,'c'))
def audio(h):
    r,c,ic,v,q=names(h); new(f'audio{h}',f'filter {h}, audio'); s.text('A  INPUT AMPLIFIER',22,112,1.7,True); s.text('B  FIRST TUNED STAGE',138,140,1.7,True); s.text('C  SECOND TUNED STAGE',222,140,1.7,True)
    s.jack(f'J{h}1','AUDIO IN',18,40); W((18,40),(26,40),(26,44)); s.pot(r(47),'100k lin',26,47,'R'); V('GND',26,50); W((29,47),(32,47)); R(r(1),'47k',(32,47),(46,47)); W((46,47),(66,47)); W((20,40),(20,80),(40,80)); W((30,80),(30,66),(41,66)); R(r(2),'2.2M',(41,66),(55,66)); W((55,66),(62,66)); vt(v(1),48,84); W((56,80),(62,80),(62,47)); W((40,88),(34,88),(34,94)); V('+15V',34,94,180); W((56,88),(62,88)); G(f'LED A{h}',62,88)
    R(r(3),'6.8k',(66,47),(80,47)); W((80,47),(98,47)); W((84,47),(84,52)); R(r(48),'1k',(84,52),(84,66),left=True,note='added 12-75, only if needed'); V('GND',84,66); s.op(A,ic(1),'uA741',104,49,inv=True); W((98,51),(94,51),(94,56)); R(r(5),'10k',(94,56),(94,70)); V('GND',94,70)
    W((90,47),(90,24),(94,24)); C(c(1),'910pF',(94,24),(108,24)); W((90,34),(94,34)); R(r(4),'33k',(94,34),(108,34)); W((108,34),(114,34)); W((108,24),(114,24),(114,49)); W((110,49),(120,49))
    W((118,49),(118,44)); R(r(6),'5.6k',(118,30),(118,44)); W((118,30),(118,21)); s.pot(r(7),'5k trim',118,18,'R'); W((121,18),(126,18),(126,26),(118,26)); W((118,15),(250,15),(250,44)); C(c(6),'470pF',(250,44),(250,58)); W((250,58),(250,72))
    C(c(2),'.022uF',(120,49),(134,49)); W((134,49),(142,49)); W((138,49),(138,24),(142,24)); W((138,32),(142,32)); R(r(8),'6.8k',(142,24),(156,24)); C(c(3),'220pF',(142,32),(156,32)); W((156,32),(160,32),(160,24)); W((156,24),(310,24),(310,120)); W((226,24),(226,30),(230,30)); C(c(5),'.022uF',(230,30),(244,30)); W((244,30),(250,30))
    for qq,x,y,ra,rb,val in((1,146,49,9,10,'680'),(2,260,72,16,17,'150')):
        n=q(qq) if qq<3 else 0; n={1:1,2:2}[qq]+4*(h-1); X=x+2; fet(f'Q{n}1',x,y); W((X,y-4),(X,y-8)); V('+15V',X,y-8); W((X,y+4),(X,y+7)); R(r(ra),val,(X,y+7),(X,y+21)); W((X,y+21),(X,y+27)); fet(f'Q{n}2',x,y+31); W((X,y+35),(X,y+37)); R(r(rb),val,(X,y+37),(X,y+51)); W((X,y+51),(X,y+53),(X,y+55)); W((x-4,y+31),(x-8,y+31),(x-8,y+53),(X,y+53)); V('-15V',X,y+55,180)
    W((148,74),(164,74)); W((160,74),(160,66),(166,66)); R(r(11),'10M',(166,66),(180,66)); W((180,66),(186,66),(186,74)); vt(v(2),172,78); W((164,82),(160,82),(160,90)); V('+15V',160,90,180); W((180,74),(198,74)); W((190,74),(190,78)); R(r(15),'10k',(190,78),(190,92)); CP(c(4),'15uF',(190,92),(190,106)); V('GND',190,106)
    s.op('Buchla200:uA741',ic(2),'MC1456CG',204,72,inv=True); W((198,70),(194,70),(194,52)); R(r(12),'6.8k',(194,52),(194,38),left=True,note='the far end has no label on the original; 0 V assumed'); V('GND',194,38,180); W((194,56),(198,56)); R(r(13),'33k',(198,56),(212,56)); W((212,56),(216,56),(216,72)); W((210,72),(226,72)); W((222,72),(222,64),(226,64)); R(r(14),'10M',(226,64),(240,64)); W((240,64),(246,64),(246,72)); vt(v(3),234,76); W((242,72),(256,72)); W((180,82),(182,82),(182,118),(222,118),(222,80),(226,80)); W((242,80),(246,80)); G(f'LED C{h}',246,80)
    W((262,96),(266,96)); R(r(18),'4.7k',(266,96),(280,96)); W((280,96),(290,96)); s.op('Buchla200:uA741',ic(3),'MC1456CG',296,94,inv=False); W((290,92),(286,92),(286,88)); R(r(19),'4.7k',(286,88),(286,74)); V('GND',286,74,180); W((302,94),(310,94),(314,94)); s.jack(f'J{h}2','OUT',314,94,'R'); W((286,96),(286,120),(290,120)); W((286,108),(290,108)); C(c(7),'47pF',(290,108),(304,108)); W((304,108),(310,108)); vt(v(4),298,124); W((306,120),(310,120)); W((286,114),(272,114),(272,116)); R(r(49),'1k',(272,116),(272,130),left=True,note='added 12-75, only if needed'); V('GND',272,130); G(f'LED A{h}',290,128,180); G(f'LED B{h}',306,128)
    s.text(f'{r(7)}: "trim for no osc. @ 2kc, with 2kc sig. in and min. bandwidth"\n{r(48)}, {r(49)}: "add as necessary to suppress high freq. osc."\nQ{2+4*(h-1)}1/Q{2+4*(h-1)}2: "select for IDSS >= 3 mA, to eliminate clipping"',22,170,1.5)
    for i in range(5):
        x=120+24*i; o=s.place(A,ic(i+1),'uA741' if i in(0,3,4) else 'MC1456CG',x,180,unit=2,rp=(x+3,179,'left'),vp=(x+3,181,'left')); up=o['7'][1]<o['4'][1]; V('+15V',*o['7'],0 if up else 180); V('-15V',*o['4'],180 if up else 0)
    s.write(f'{OUT}/audio{h}.kicad_sch')
def drv(h,ox,cf):
    r,c,ic,v,q=names(h); X=lambda x:x+ox; Y=lambda y:y+16; w=lambda *p:W(*[(X(a),Y(b)) for a,b in p]); rr=lambda n,val,a,b,**k:R(r(n),val,(X(a[0]),Y(a[1])),(X(b[0]),Y(b[1])),**k); vv=lambda n,x,y,a=0:V(n,X(x),Y(y),a)
    N=dict(knob=37,rk=38,att=40,rj=39,p=20,m=21,o=22,fb=26,b=25,col=27) if cf else dict(knob=41,rk=42,att=44,rj=43,p=28,m=29,o=30,fb=31,b=32,col=33)
    if cf:
        s.jack(f'J{h}3','FM IN',X(18),Y(28)); w((18,28),(26,28),(26,31)); s.pot(r(46),'50k',X(26),Y(34),'R'); vv('GND',26,37); w((29,34),(30,34)); C(c(8),'.47uF',(X(30),Y(34)),(X(44),Y(34))); rr(45,'47k',(44,34),(58,34)); w((58,34),(104,34))
    else: w((60,34),(104,34))
    s.pot(r(N['knob']),'10k',X(26),Y(70),'R'); vv('+15V',26,67); vv('GND',26,73); w((29,70),(32,70)); rr(N['rk'],'62k' if cf else '68k',(32,70),(46,70)); w((46,70),(60,70),(60,34)); w((60,70),(60,81)); s.pot(r(N['att']),'10k',X(60),Y(84),'L'); s.jack(f'J{h}{4 if cf else 5}','CENTRE FREQ CV' if cf else 'BANDWIDTH CV',X(18),Y(96)); w((18,96),(34,96),(34,84),(38,84)); rr(N['rj'],'62k' if cf else '68k',(38,84),(52,84)); w((52,84),(57,84)); w((60,87),(60,92),(68,92),(68,46),(102,46))
    s.text('+',X(63),Y(82),1.8,True); s.text('-',X(63),Y(89),1.8,True)
    w((76,34),(76,30)); rr(N['p'],'1.5k',(76,30),(76,16)); vv('GND',76,16,180); w((86,46),(86,50)); rr(N['m'],'1.5k',(86,50),(86,64),left=True); vv('GND',86,64); w((97,46),(97,50)); rr(N['o'],'1M' if cf else '4.7M',(97,50),(97,64)); vv('-15V' if cf else '+15V',97,64,180); w((104,38),(100,38),(100,46)); rr(N['fb'],'15k' if cf else '6.8k',(102,46),(116,46)); w((116,46),(140,46))
    s.place(A,ic(4 if cf else 5),'uA741',X(110),Y(36),rp=(X(109),Y(28),'left'),vp=(X(109),Y(30),'left')); w((116,36),(118,36)); rr(N['b'],'10k',(118,36),(132,36)); w((132,36),(134,36)); n=(3 if cf else 4)+4*(h-1); s.place('Device:Q_NPN_EBC',f'Q{n}','2N3566',X(138),Y(36),rp=(X(143),Y(35),'left'),vp=(X(143),Y(37),'left')); w((140,32),(140,28)); rr(N['col'],'1k',(140,28),(140,14)); w((140,14),(140,12),(136,12)); G(f'LED {"C" if cf else "B"}{h}',X(136),Y(12),180)
    w((140,40),(140,50)); d=(1 if cf else 2)+2*(h-1)
    if cf: w((126,46),(126,50)); rr(23,'15k',(126,50),(126,64),left=True); vv('GND',126,64); rr(24,'68',(140,50),(140,64)); Z(f'D{d}','1N5228',(X(140),Y(80)),(X(140),Y(66))); w((140,64),(140,66)); vv('GND',140,80)
    else:
        w((117,46),(117,50)); rr(34,'1k',(117,50),(117,64),left=True); vv('GND',117,64); w((129,46),(129,50)); rr(35,'100k',(129,50),(129,64),left=True); vv('-15V',129,64,180); rr(36,'220',(140,50),(140,64)); w((140,64),(140,66)); D(f'D{d}','1N457',(X(140),Y(66)),(X(140),Y(80))); vv('GND',140,80)
for h in(1,2):
    audio(h); new(f'control{h}',f'filter {h}, control'); s.text('D  CENTRE FREQUENCY',14,18,1.7,True); s.text('E  BANDWIDTH',176,18,1.7,True); drv(h,0,True); drv(h,160,False); s.write(f'{OUT}/control{h}.kicad_sch')
new('supply','supply'); s.text('SUPPLY',14,20,1.7,True)
for j,(n,y,a) in enumerate((('+15V',34,0),('GND',54,0),('-15V',74,180))): s.jack(f'J5{j+1}',{'GND':'0V'}.get(n,n),30,y); W((30,y),(50,y)); V(n,50,y,a)
s.write(f'{OUT}/supply.kicad_sch')
s=Sheet(P,'/'+rid,'"A4"','Buchla 291 Dual Voltage Controlled (Bandpass) Filter',CM,'2026-12-24'); s.uuid=rid; s.text('ALL SHEETS',16,18,2,True)
for i,(t,f) in enumerate(SH): s.subsheet(t,f+'.kicad_sch',16+100*(i%2),26+26*(i//2),84,12,sid[f],i+2)
s.text('''NOTES
The original shows one of two equal filters. IC, Q, D and VT numbers of the second filter are the original's.
Its R and C numbers are not given: here they add 50 (R) and 10 (C).
Q1 and Q2 are dual transistors (2N3958), drawn as Q11 + Q12 and Q21 + Q22 (filter 2: Q51 + Q52, Q61 + Q62).
The changes of 1971 and 12-75 are included. The far end of R12 has no label on the original; 0 V is assumed.
IC pin numbers and J numbers are added. The four VTL2C3 of a filter work in two pairs, each pair in series.''',16,112,1.6)
s.write(f'{OUT}/{P}.kicad_sch'); project(OUT,P,'',[[rid,""]]+[[sid[f],t] for t,f in SH])
