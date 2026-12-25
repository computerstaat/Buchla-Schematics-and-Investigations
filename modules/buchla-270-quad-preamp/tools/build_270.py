import sys,os; sys.path.insert(0,os.environ.get('KISCH',os.path.dirname(os.path.abspath(__file__))))
from kisch import *
unsure({
 'IC3': 'Called "LM 341" on the drawing. LM741 is used.',
 'L1': 'No value on the drawing.',
 'IC1 IC2': 'Pin numbers are not on the drawing. The usual ones are used.',
})
P='buchla-270'; OUT=sys.argv[1]; os.makedirs(OUT,exist_ok=True); rid=str(uuid.uuid5(NS,P)); UN='not numbered on the original'
SH=[('Channels 1 and 2','ch12'),('Channels 3 and 4','ch34'),('All output and supply','outputs')]; sid={f:str(uuid.uuid5(NS,P+f)) for _,f in SH}
CM=['Buchla drawing B2700A, 9-12-73','Scan via fluxmonkey.com (courtesy of Dave Brown)']; Q4='Buchla200:RC4136'
def new(f,t):
    global s,W,G,V,R,C,CP; s=Sheet(P,f'/{rid}/{sid[f]}','"A3"',f'Buchla 270A Quad Preamp: {t}',CM,'2026-12-24'); W=s.w; V=s.pwr; G=lambda t,x,y,a=0:s.glabel(t,x,y,a,'passive'); R,C,CP=[(lambda r,v,p,q,_k=k,**kw:s.two(_k,r,v,p,q,**kw)) for k in('R','C','CP')]
def ch(n,y0):
    r=lambda k:f'R{k+11*(n-1)}'; c=lambda k:f'C{k+4*(n-1)}'; Y=lambda y:y+y0; ic=f'IC{1 if n<3 else 2}'; u=1+2*((n-1)%2)
    w=lambda *p:W(*[(x,Y(y)) for x,y in p]); g=lambda x,y:V('GND',x,Y(y)); s.text(f'CHANNEL {n}',14,Y(14),1.7,True)
    t=f'{n}'; s.jack(f'J{t}1','TIP',18,Y(30)); s.jack(f'J{t}2','RING',18,Y(48)); s.jack(f'J{t}3','SLEEVE',18,Y(70)); w((18,30),(74,30)); w((46,30),(46,36),(52,36)); w((18,48),(24,48))
    s.place('Switch:SW_SPDT',f'S{t}1','LO / HI',28,Y(48),rp=(28,Y(56),'c'),vp=(28,Y(58),'c'),note='one pole of S1, DPDT; '+UN); w((32,46),(46,46),(46,44),(52,44)); w((32,50),(38,50),(38,70)); w((18,70),(44,70)); G('SLEEVES',44,Y(70))
    s.place('Device:Transformer_1P_1S',f'T{n}','Microtran M1A',60,Y(40),rp=(60,Y(49),'c'),vp=(60,Y(51),'c')); w((68,36),(74,36),(74,34)); w((74,36),(82,36)); w((68,44),(68,60)); g(68,60); R(r(1),'68k',(82,Y(36)),(82,Y(50))); w((82,50),(82,60)); g(82,60)
    w((74,34),(88,34)); s.place('Switch:SW_SPDT',f'S{t}2','LO / HI',92,Y(32),mirror='y',rp=(92,Y(25),'c'),vp=(92,Y(27),'c'),note='the other pole of S1; '+UN); w((74,30),(88,30))

    for k,v,a,b in((2,'10k',(96,32),(110,32)),(3,'1.5M',(126,32),(126,48)),(5,'330k',(136,46),(164,46)),(4,'33k',(136,60),(136,74)),(6,'33k',(184,34),(198,34)),(8,'330k',(216,66),(250,66)),(9,'33k',(222,44),(222,58)),(11,'470',(254,38),(268,38)),(10,'33k',(254,24),(268,24))): R(r(k),v,(a[0],Y(a[1])),(b[0],Y(b[1])))
    C(c(1),'.05uF',(110,Y(32)),(124,Y(32))); w((124,32),(142,32)); g(126,48); s.op(Q4,ic,'RC4136',148,Y(34),inv=False,unit=u); w((142,36),(136,36),(136,60)); C(c(2),'10pF',(136,Y(56)),(164,Y(56))); w((164,56),(164,34),(154,34)); g(136,74); w((164,34),(170,34)); CP(c(3),'1uF',(170,Y(34)),(184,Y(34)))
    s.pot(r(7),'50k LEVEL',206,Y(34),'L'); w((198,34),(203,34)); w((206,37),(206,44)); g(206,44); w((206,31),(206,26),(216,26),(216,36),(230,36)); w((216,36),(216,74)); C(c(4),'10pF',(216,Y(74)),(250,Y(74))); w((250,74),(250,38)); s.op(Q4,ic,'RC4136',236,Y(38),inv=True,unit=u+1); w((230,40),(222,40),(222,44)); g(222,58); w((242,38),(254,38)); w((250,38),(250,24),(254,24)); G('ALL BUS',268,Y(24)); s.jack(f'J{t}4',f'OUT {n}',268,Y(38),'R')
for f,a in(('ch12',1),('ch34',3)):
    new(f,f'channels {a} and {a+1}'); ch(a,10); ch(a+1,100); s.write(f'{OUT}/{f}.kicad_sch')
new('outputs','all output and supply'); s.text('ALL OUTPUT',14,22,1.7,True); s.text('SUPPLY FILTER',130,22,1.7,True); s.text('GROUND CHOKE',14,110,1.7,True); s.text('IC SUPPLIES',200,22,1.7,True)
G('ALL BUS',24,50,180); W((24,50),(56,50)); W((40,50),(40,34),(44,34)); R('R45','33k',(44,34),(74,34)); W((74,34),(74,52),(68,52)); s.op('Buchla200:uA741','IC3','LM741',62,52,inv=True); W((56,54),(48,54),(48,60)); R('R46','15k',(48,60),(48,74)); V('GND',48,74); W((74,52),(80,52)); R('R47','470',(80,52),(94,52)); s.jack('J51','ALL OUT',94,52,'R')
for r,c,j,n,l,y in(('R48','C17','J52','+15V','+15V LINE',40),('R49','C18','J53','-15V','-15V LINE',70)):
    s.jack(j,l,134,y); R(r,'10',(134,y),(150,y)); W((150,y),(172,y)); V(n,172,y,0 if n[0]=='+' else 180); (CP(c,'4.7uF',(160,y),(160,y+15)) if n[0]=='+' else CP(c,'4.7uF',(160,55),(160,y)))
W((160,55),(180,55),(180,58)); V('GND',180,58)
G('SLEEVES',34,130,180); W((34,130),(49,130)); s.place('Device:L_Iron','L1','no value given',52,130,rot=90,rp=(52,124,'c'),vp=(52,126,'c'),note=UN); p=1
W((55,130),(70,130),(70,136)); V('GND',70,136)
s.text('One coil on a core, "common to all four stages":\nit joins the four input jack sleeves to the 0 V line.',14,148,1.4)
for i,(l,u,v) in enumerate(((Q4,5,'RC4136'),(Q4,5,'RC4136'),('Buchla200:uA741',2,'LM741'))):
    x=220+28*i; p=s.place(l,f'IC{i+1}',v,x,54,unit=u,rp=(x+3,53,'left'),vp=(x+3,55,'left')); hi,lo=('11','7') if i<2 else ('7','4'); V('+15V',*p[hi],180 if p[hi][1]>p[lo][1] else 0); V('-15V',*p[lo],0 if p[hi][1]>p[lo][1] else 180)
s.write(f'{OUT}/outputs.kicad_sch')
s=Sheet(P,'/'+rid,'"A4"','Buchla 270A Quad Preamp',CM,'2026-12-24'); s.uuid=rid; s.text('ALL SHEETS',16,18,2,True)
for i,(t,f) in enumerate(SH): s.subsheet(t,f+'.kicad_sch',16+100*(i%2),26+28*(i//2),84,14,sid[f],i+2)
s.text('''NOTES
The original draws one channel "x4". R1 to R11 and C1 to C4 are channel 1; each further channel adds 11 to R and 4 to C.
That is the original's own count: it goes on with R45 and C17. J, S and L numbers are added.
Handwritten changes on the scan ("Dec 1, D.B.") are used: R3 is 1.5M instead of 330k, C3 is 1 uF instead of 4.7 uF.
The original gives no IC pin numbers. The split of the two RC4136 between channels is a choice made here.
IC3 is written "LM 341" on the original, which is not an op-amp. An LM741 is drawn instead.
"Q" (quiet 0 V) and "0 V" are drawn as GND. T1 uses taps 2 and 4 (primary) and 6 and 7 (secondary) of the Microtran M1A.''',16,88,1.6)
s.write(f'{OUT}/{P}.kicad_sch'); project(OUT,P,'',[[rid,""]]+[[sid[f],t] for t,f in SH])
