import sys,os; sys.path.insert(0,os.environ.get('KISCH',os.path.dirname(os.path.abspath(__file__))))
from kisch import *
unsure({
 'R40': 'Hard to read. 220k is used.',
 'R94': 'The part number is not readable. R94 is a guess.',
 'R95 R96': 'No part number on the drawing. Number added.',
 'IC1 IC2 IC3 IC4 IC5 IC6 IC7 IC8 IC9 IC10 IC11 IC12 IC13 IC14': 'Pins are not on the drawing. Those of the 8-pin N5556V are used.',
})
P='buchla-295'; OUT=sys.argv[1]; os.makedirs(OUT,exist_ok=True); rid=str(uuid.uuid5(NS,P)); UN='not numbered on the original'
SH=[('Input, lowest and highest band','input'),('Bands b, d, f, h','bandsA'),('Bands i, g, e, c','bandsB'),('Mixer, outputs and supply','mixer')]; sid={f:str(uuid.uuid5(NS,P+f)) for _,f in SH}
CM=['Buchla drawing B2950A, 11-16-70, revised 1971','Scan via fluxmonkey.com']; A='Buchla200:uA741'; IC='N5556V'
def new(f,t):
    global s,W,V,G,R,C; s=Sheet(P,f'/{rid}/{sid[f]}','"A3"',f'Buchla 295 Ten Channel Filter: {t}',CM,'2026-12-24'); W=s.w; V=s.pwr; G=lambda t,x,y,a=0:s.glabel(t,x,y,a,'passive'); R,C=[(lambda r,v,p,q,_k=k,**kw:s.two(_k,r,v,p,q,**kw)) for k in('R','C')]
def inverter(x,y,ic,rf,rv,cf,rp,rpv): # summing point at (x,y), output at (x+34,y+2)
    W((x,y),(x+20,y)); s.op(A,f'IC{ic}',IC,x+26,y+2,inv=True); W((x+6,y),(x+6,y-12),(x+8,y-12)); R(rf,rv,(x+8,y-12),(x+22,y-12)); W((x+22,y-12),(x+40,y-12),(x+40,y+2)); W((x+6,y-12),(x+6,y-24),(x+8,y-24)); C(cf,'100pF',(x+8,y-24),(x+22,y-24)); W((x+22,y-24),(x+40,y-24),(x+40,y-12)); W((x+20,y+4),(x+16,y+4),(x+16,y+8)); R(rp,rpv,(x+16,y+8),(x+16,y+22)); V('GND',x+16,y+22); W((x+32,y+2),(x+40,y+2))
def ladder(x,y,r1,r2,r3,t1,t2): # from (x,y) down
    W((x,y),(x,y+8)); R(r1,'3.3k',(x,y+8),(x,y+22)); W((x,y+22),(x,y+30)); W((x,y+26),(x+6,y+26)); G(t1,x+6,y+26); R(r2,'150',(x,y+30),(x,y+44)); W((x,y+44),(x,y+52)); W((x,y+48),(x+6,y+48)); G(t2,x+6,y+48); R(r3,'330',(x,y+52),(x,y+66)); V('GND',x,y+66)
new('input','input'); s.text('A  INPUT AMPLIFIER',14,10+4,1.7,True); s.text('B  INVERTER FOR THE OTHER HALF',150,14,1.7,True); s.text('C  BAND a: BELOW 100 Hz',14,126,1.7,True); s.text('D  BAND j: ABOVE 7 kHz',176,126,1.7,True)
s.jack('J1','IN',18,42); W((18,42),(22,42)); C('C1','.47uF',(22,42),(36,42)); W((36,42),(40,42)); R('R1','33k',(40,42),(54,42)); W((54,42),(64,42)); inverter(64,42,1,'R2','39k','C2','R3','33k'); W((104,44),(150,44)); W((130,44),(130,40)); G('BUF',130,40,90); ladder(114,44,'R9','R16','R69','TAP 1','TAP 2')
R('R35','33k',(150,44),(164,44)); W((164,44),(168,44)); inverter(168,44,7,'R36','33k','C19','R37','15k'); W((208,46),(236,46)); G('INV',236,46); ladder(218,46,'R43','R50','R68','TAP 3','TAP 4')
def third(x,src,k1,k2,ic,n,out): # third order low or high pass
    (ra,rav,rb,rbv,rc,rcv),(ca,cav,cb,cbv,cc,ccv)=k1,k2; S,H=(R,C) if out=='a' else (C,R); y=150
    G(src,x+4,y,180); W((x+4,y),(x+8,y)); S(ra,rav,(x+8,y),(x+22,y)); W((x+22,y),(x+34,y)); W((x+28,y),(x+28,y+4)); H(ca,cav,(x+28,y+4),(x+28,y+18)); V('GND',x+28,y+18); S(rb,rbv,(x+34,y),(x+48,y)); W((x+48,y),(x+58,y)); W((x+54,y),(x+54,y-16),(x+66,y-16)); H(cb,cbv,(x+66,y-16),(x+80,y-16)); W((x+80,y-16),(x+106,y-16),(x+106,y+2)); S(rc,rcv,(x+58,y),(x+72,y)); W((x+72,y),(x+92,y)); W((x+80,y),(x+80,y+4)); H(cc,ccv,(x+80,y+4),(x+80,y+18)); V('GND',x+80,y+18)
    s.op(A,f'IC{ic}',IC,x+98,y+2,inv=False); W((x+92,y+4),(x+88,y+4),(x+88,y+30)); W((x+104,y+2),(x+106,y+2),(x+106,y+30)); W((x+88,y+18),(x+90,y+18)); R(n[0],n[1],(x+90,y+18),(x+104,y+18)); W((x+104,y+18),(x+106,y+18)); W((x+88,y+30),(x+90,y+30)); C(n[2],'100pF',(x+90,y+30),(x+104,y+30)); W((x+104,y+30),(x+106,y+30)); W((x+106,y+2),(x+110,y+2)); R(n[3],'220',(x+110,y+2),(x+124,y+2)); W((x+124,y+2),(x+128,y+2)); G('BAND '+out,x+128,y+2)
third(20,'BUF',('R4','56k','R5','56k','R6','56k'),('C3','.047uF','C4','.22uF','C5','.0015uF'),2,('R7','150k','C6','R8'),'a')
third(176,'INV',('C20','.0022uF','C21','.0022uF','C22','.0022uF'),('R38','6.8k','R39','1.5k','R40','220k'),8,('R41','180k','C23','R42'),'j'); s.write(f'{OUT}/input.kicad_sch')
#      band, IC, tap, frequency, first R, first C, feedback C, input C, second C, R to trimmer, R at +
B=[('b',3,1,'200 Hz',10,7,'.047uF','.01uF','.047uF','68k','100k'),('d',4,2,'500 Hz',17,10,'.022uF','.0022uF','.022uF','91k','150k'),('f',5,2,'1 kHz',23,13,'.01uF','910pF','.01uF','150k','180k'),('h',6,2,'2 kHz',29,16,'.0047uF','470pF','.0047uF','150k','180k'),
   ('i',9,3,'3.5 kHz',44,24,'.0022uF','470pF','.0022uF','68k','100k'),('g',10,4,'1.4 kHz',51,27,'.0047uF','910pF','.0047uF','150k','180k'),('e',11,4,'700 Hz',57,30,'.01uF','.0015uF','.01uF','150k','180k'),('c',12,4,'350 Hz',63,33,'.022uF','.0047uF','.022uF','91k','150k')]
def band(ox,oy,b,ic,tap,f,r,c,ca,cb,cc,ra,rb):
    W=lambda *p:s.w(*[(x+ox,y+oy) for x,y in p]); P2=lambda K,ref,v,a,q,**k:K(ref,v,(a[0]+ox,a[1]+oy),(q[0]+ox,q[1]+oy),**k); last='R94' if b=='c' else f'R{r+5}'
    s.text(f'BAND {b}: {f}',ox,oy+4,1.7,True); G(f'TAP {tap}',ox+16,oy+24,180); W((16,24),(20,24)); P2(R,f'R{r}','15k',(20,24),(34,24)); W((34,24),(40,24)); P2(C,f'C{c+1}',cb,(40,24),(54,24)); W((54,24),(84,24)); s.op(A,f'IC{ic}',IC,ox+90,oy+26,inv=True)
    W((38,24),(38,10),(52,10)); P2(C,f'C{c}',ca,(52,10),(66,10)); W((66,10),(104,10),(104,26)); W((96,26),(104,26),(104,60)); W((66,24),(66,37)); s.pot(f'R{r+2}','100k trim',ox+66,oy+40,'L'); s.nc((ox+66,oy+43)); P2(R,f'R{r+1}',ra,(46,40),(60,40)); W((60,40),(63,40)); W((34,40),(46,40)); P2(C,f'C{c+2}',cc,(20,40),(34,40)); W((18,24),(18,40),(20,40))
    tr,bi=(r+4,r+3) if b=='b' else (r+3,r+4)
    s.pot(f'R{tr}','20k trim',ox+42,oy+54,'L'); W((36,40),(36,48),(42,48),(42,51)); W((39,54),(36,54),(36,48)); W((42,57),(42,60),(104,60)); W((84,28),(80,28),(80,32)); P2(R,f'R{bi}',rb,(80,32),(80,46)); V('GND',ox+80,oy+46); W((104,60),(110,60)); P2(R,last,'220',(110,60),(124,60),note='number not readable on the original' if b=='c' else ''); W((124,60),(128,60)); G(f'BAND {b}',ox+128,oy+60)
for k,(f,t) in enumerate((('bandsA','bands b, d, f, h'),('bandsB','bands i, g, e, c'))):
    new(f,t)
    for i in range(4): band(14+150*(i%2),14+96*(i//2),*B[4*k+i])
    s.write(f'{OUT}/{f}.kicad_sch')
new('mixer','mixer, supply'); s.text('E  LEVEL KNOBS AND BAND OUTPUTS',14,12,1.7,True); s.text('F  SUM OUTPUT',140,86,1.7,True); s.text('IC SUPPLIES',140,14,1.7,True)
F=dict(a='<100',b='200',c='350',d='500',e='700',f='1k',g='1.4k',h='2k',i='3.5k',j='>7k')
for i,b in enumerate('abcdefghij'):
    y=22+18*i; rp,rs=(76+2*i,77+2*i) if b!='j' else (95,96); G(f'BAND {b}',30,y,180); W((30,y),(40,y)); W((40,y),(100,y)); s.jack(f'J{i+2}',f'{F[b]} OUT',100,y,'R'); W((40,y),(40,y+3)); s.pot(f'R{rp}','50k audio',40,y+6,'R'); V('GND',40,y+9); W((43,y+6),(50,y+6)); R(f'R{rs}','39k' if b in'bh' else '33k',(50,y+6),(64,y+6),note=UN if b=='j' else ''); W((64,y+6),(90,y+6))
W(*[(90,28+18*i) for i in range(10)]); W((90,118),(142,118)); inverter(142,118,13,'R71','56k','C36','R70','4.7k'); W((182,120),(188,120)); C('C37','.47uF',(188,120),(202,120)); W((202,120),(206,120)); R('R72','33k',(206,120),(220,120)); W((220,120),(226,120)); inverter(226,120,14,'R73','33k','C38','R74','33k'); W((266,122),(270,122)); R('R75','220',(270,122),(284,122)); s.jack('J12','ALL OUT',284,122,'R'); s.text('A pencil note on the original adds 68k across R73: "reduces summing out gain to 2 dB from 6 dB".',146,160,1.4)
for i in range(14):
    x=146+24*(i%7); y=32+36*(i//7); o=s.place(A,f'IC{i+1}',IC,x,y,unit=2,rp=(x+1,y-1,'left'),vp=(x+1,y+1,'left')); up=o['7'][1]<o['4'][1]; V('+15V',*o['7'],0 if up else 180); V('-15V',*o['4'],180 if up else 0)
for i,(j,l,v,a) in enumerate((('J51','+15V','+15V',0),('J52','0V','GND',0),('J53','-15V','-15V',180))): s.jack(j,l,150+36*i,180); W((150+36*i,180),(160+36*i,180)); V(v,160+36*i,180,a)
s.write(f'{OUT}/mixer.kicad_sch')
s=Sheet(P,'/'+rid,'"A4"','Buchla 295 Ten Channel Comb Filter',CM,'2026-12-24'); s.uuid=rid; s.text('ALL SHEETS',16,18,2,True)
for i,(t,f) in enumerate(SH): s.subsheet(t,f+'.kicad_sch',16+100*(i%2),28+28*(i//2),84,14,sid[f],i+2)
s.text('''NOTES
Part numbers are the original's. Its band letters a to j are used in the names of the signals.
R94 is the output resistor of band c, whose number cannot be read. R95 and R96 are the level knob and resistor of band j,
which were added to the original by hand without numbers. J numbers are added.
The IC pins are those of the N5556V in its 8 pin case, the same as a 741. The pencilled pin numbers on the original
belong to an older version with the 739. IC supplies: +15 V and -15 V, as shown at IC6.''',16,92,1.6)
s.write(f'{OUT}/{P}.kicad_sch'); project(OUT,P,'',[[rid,""]]+[[sid[f],t] for t,f in SH])
