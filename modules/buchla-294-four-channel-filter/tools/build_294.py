import sys,os; sys.path.insert(0,os.environ.get('KISCH',os.path.dirname(os.path.abspath(__file__))))
from kisch import *
unsure({
 'R9': 'Reads 1.8k or 18k. 18k is used, it puts the corner nearer to the panel text.',
 'R23': 'Hard to read. 180k is used, like R13.',
 'R43 R44 R45 R46 R47 R48 R49 R50 C28 C29 C30 C31 C32 C33 C34 C35': '"Typical, all stages" on the drawing. Which number belongs to which stage is chosen here.',
})
P='buchla-294'; OUT=sys.argv[1]; os.makedirs(OUT,exist_ok=True); rid=str(uuid.uuid5(NS,P))
SH=[('Input, mixer and supply','main'),('Filters at 4 kHz and 1 kHz','filtA'),('Filters at 250 Hz','filtB')]; sid={f:str(uuid.uuid5(NS,P+f)) for _,f in SH}
CM=['Buchla drawing B2940, 11-17-70, revised 5/71','Scan via fluxmonkey.com']; A='Buchla200:uA749'
def new(f,t):
    global s,W,V,G,R,C; s=Sheet(P,f'/{rid}/{sid[f]}','"A3"',f'Buchla 294 Four Channel Filter: {t}',CM,'2026-12-24'); W=s.w; V=s.pwr; G=lambda t,x,y,a=0:s.glabel(t,x,y,a,'passive'); R,C=[(lambda r,v,p,q,_k=k,**kw:s.two(_k,r,v,p,q,**kw)) for k in('R','C')]
def comp(x,y,n,d): # 22 ohm + .01 between the compensation pins; d=-1 up, 1 down
    a,b=sorted((y+d*8,y+d*22)); W((x,y+d*4),(x,y+d*8)); W((x+2,y+d*4),(x+2,y+d*6),(x+10,y+d*6),(x+10,y+d*8)); R(f'R{42+n}','22',(x,a),(x,b),left=True); C(f'C{27+n}','.01uF',(x+10,a),(x+10,b)); W((x,y+d*22),(x+10,y+d*22))
def load(q,x,y): # active load: JFET from the output at (x,y) to -15 V
    W((x,y),(x,y+8)); s.place('Device:Q_NJFET_SDG',q,'2N4340',x-2,y+12,rp=(x+3,y+11,'left'),vp=(x+3,y+13,'left')); W((x-6,y+12),(x-6,y+20),(x,y+20)); W((x,y+16),(x,y+22)); V('-15V',x,y+22,180)
def stage(x,y,t,src,hp,k,ic,unit,q,n,fb,out):
    S,H=(C,R) if hp else (R,C); s.text(t,x,y-38,1.7,True); G(src,x+4,y,180); W((x+4,y),(x+8,y)); S(*k[0],(x+8,y),(x+22,y)); W((x+22,y),(x+34,y)); W((x+28,y),(x+28,y+4)); H(*k[1],(x+28,y+4),(x+28,y+18)); V('GND',x+28,y+18)
    S(*k[2],(x+34,y),(x+48,y)); W((x+48,y),(x+58,y)); W((x+54,y),(x+54,y-32),(x+66,y-32)); H(*k[3],(x+66,y-32),(x+80,y-32)); W((x+80,y-32),(x+116,y-32),(x+116,y+2)); S(*k[4],(x+58,y),(x+72,y)); W((x+72,y),(x+92,y)); W((x+80,y),(x+80,y+4)); H(*k[5],(x+80,y+4),(x+80,y+18)); V('GND',x+80,y+18)
    s.place(A,ic,'uA749C',x+98,y+2,unit=unit,rp=(x+98,y+9,'left'),vp=(x+98,y+11,'left')); comp(x+98,y+2,n,-1); W((x+92,y+4),(x+88,y+4),(x+88,y+32)); W((x+104,y+2),(x+116,y+2),(x+116,y+32)); W((x+88,y+20),(x+92,y+20)); R(*fb[0],(x+92,y+20),(x+106,y+20)); W((x+106,y+20),(x+116,y+20)); W((x+88,y+32),(x+92,y+32)); C(*fb[1],(x+92,y+32),(x+106,y+32)); W((x+106,y+32),(x+116,y+32)); W((x+116,y+2),(x+134,y+2)); load(q,x+128,y+2); G(out,x+134,y+2)
P1='100pF'; new('filtA','4 kHz and 1 kHz')
stage(20,54,'BELOW 4 kHz','BUF',0,(('R8','18k'),('C3','.0047uF'),('R9','18k'),('C9','.022uF'),('R10','22k'),('C10','220pF')),'IC2',2,'Q4',4,(('R11','22k'),('C11',P1)),'LP 4K')
stage(172,54,'ABOVE 4 kHz','BUF',1,(('C4','.0015uF'),('R7','12k'),('C6','.0015uF'),('R12','1.5k'),('C7','.0015uF'),('R13','180k')),'IC2',1,'Q3',3,(('R14','68k'),('C8',P1)),'BAND 4')
stage(20,146,'BELOW 1 kHz','LP 4K',0,(('R18','33k'),('C16','.01uF'),('R19','39k'),('C17','.047uF'),('R20','39k'),('C18','470pF')),'IC3',2,'Q6',6,(('R21','68k'),('C19',P1)),'LP 1K')
stage(172,146,'ABOVE 1 kHz','LP 4K',1,(('C12','.01uF'),('R22','6.8k'),('C13','.01uF'),('R24','1.8k'),('C14','.01uF'),('R23','180k')),'IC3',1,'Q5',5,(('R25','68k'),('C15',P1)),'BAND 3'); s.write(f'{OUT}/filtA.kicad_sch')
new('filtB','250 Hz')
stage(20,54,'BELOW 250 Hz','LP 1K',0,(('R29','68k'),('C24','.022uF'),('R30','68k'),('C25','.1uF'),('R31','82k'),('C26','910pF')),'IC4',2,'Q8',8,(('R32','150k'),('C27',P1)),'BAND 1')
stage(172,54,'ABOVE 250 Hz','LP 1K',1,(('C20','.047uF'),('R33','4.7k'),('C21','.047uF'),('R35','1.5k'),('C22','.047uF'),('R34','91k')),'IC4',1,'Q7',7,(('R36','68k'),('C23',P1)),'BAND 2'); s.write(f'{OUT}/filtB.kicad_sch')
new('main','input, mixer')
def inverter(x,y,unit,n,rf,cf,rp,q):
    W((x,y),(x+20,y)); s.place(A,'IC1','uA749C',x+26,y+2,mirror='x',unit=unit,rp=(x+27,y-6,'left'),vp=(x+27,y-4,'left')); comp(x+26,y+2,n,1); W((x+6,y),(x+6,y-12),(x+10,y-12)); R(*rf,(x+10,y-12),(x+24,y-12)); W((x+24,y-12),(x+44,y-12),(x+44,y+2)); W((x+6,y-12),(x+6,y-24),(x+10,y-24)); C(*cf,(x+10,y-24),(x+24,y-24)); W((x+24,y-24),(x+44,y-24),(x+44,y-12)); W((x+20,y+4),(x+8,y+4),(x+8,y+10)); R(*rp,(x+8,y+10),(x+8,y+24)); V('GND',x+8,y+24); W((x+32,y+2),(x+44,y+2)); W((x+44,y+2),(x+58,y+2)); load(q,x+58,y+2)
s.text('INPUT AMPLIFIER',14,14,1.7,True); s.text('LEVEL KNOBS',14,96,1.7,True); s.text('SUM OUTPUT',160,14,1.7,True); s.text('IC SUPPLIES',160,100,1.7,True)
s.jack('J1','IN',18,46); W((18,46),(22,46)); C('C1','.47uF',(22,46),(36,46)); W((36,46),(40,46)); R('R1','33k',(40,46),(54,46)); W((54,46),(62,46)); inverter(62,46,2,2,('R2','39k'),('C2',P1),('R3','22k'),'Q2'); W((120,48),(132,48)); G('BUF',132,48)
G('SUM',174,46,180); W((174,46),(180,46)); inverter(180,46,1,1,('R4','56k'),('C5',P1),('R6','10k'),'Q1'); W((238,48),(250,48)); R('R5','220',(250,48),(264,48)); W((264,48),(270,48)); s.jack('J6','ALL OUT',270,48,'R')
for i,(b,t,ro,rk,rs) in enumerate(((4,'>4k OUT',15,16,17),(3,'1k-4k OUT',26,27,28),(2,'250-1k OUT',37,38,39),(1,'<250 OUT',40,41,42))):
    y=110+24*i; G(f'BAND {b}',30,y,180); W((30,y),(34,y)); R(f'R{ro}','220',(34,y),(48,y)); W((48,y),(110,y)); s.jack(f'J{i+2}',t,110,y,'R'); W((56,y),(56,y+5)); s.pot(f'R{rk}','50k',56,y+8,'R'); V('GND',56,y+11); W((59,y+8),(66,y+8)); R(f'R{rs}','33k',(66,y+8),(80,y+8)); W((80,y+8),(98,y+8))
W(*[(98,118+24*i) for i in range(4)],(98,198)); W((98,198),(110,198)); G('SUM',110,198)
for i in range(4):
    x=170+34*i; o=s.place(A,f'IC{i+1}','uA749C',x,124,unit=3,rp=(x+3,123,'left'),vp=(x+3,125,'left')); up=o['14'][1]<o['7'][1]; V('+15V',*o['14'],0 if up else 180); V('-15V',*o['7'],180 if up else 0)
for i,(j,l,v,a) in enumerate((('J51','+15V','+15V',0),('J52','0V','GND',0),('J53','-15V','-15V',180))): s.jack(j,l,170+36*i,160); W((170+36*i,160),(180+36*i,160)); V(v,180+36*i,160,a)
s.write(f'{OUT}/main.kicad_sch')
s=Sheet(P,'/'+rid,'"A4"','Buchla 294 Four Channel Filter',CM,'2026-12-24'); s.uuid=rid; s.text('ALL SHEETS',16,18,2,True)
for i,(t,f) in enumerate(SH): s.subsheet(t,f+'.kicad_sch',16+68*i,28,60,14,sid[f],i+2)
s.text('''NOTES
Part and pin numbers are the original's. J numbers are added.
The original gives the compensation parts R43 to R50 and C28 to C35 as "typical, all stages". Which number goes with
which stage is chosen here: 1a, 1b, 2a, 2b, 3a, 3b, 4a, 4b.
The uA749C has open outputs that can only pull up. Q1 to Q8 are the loads that pull them down.
Band names: BAND 4 = above 4 kHz, BAND 3 = 1 to 4 kHz, BAND 2 = 250 Hz to 1 kHz, BAND 1 = below 250 Hz.''',16,66,1.6)
s.write(f'{OUT}/{P}.kicad_sch'); project(OUT,P,'',[[rid,""]]+[[sid[f],t] for t,f in SH])
