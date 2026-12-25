import sys,os; sys.path.insert(0,os.environ.get('KISCH',os.path.dirname(os.path.abspath(__file__))))
from kisch import *
unsure({
 'R53': 'Reads "R43" on the scan, a number used twice.',
 'R54': 'Reads "R44" on the scan, a number used twice.',
 'IC1 IC2 IC3 IC4 IC5 IC6 IC7 IC8 IC9 IC10 IC11 IC12 IC13': 'Supply pins are not on the drawing. The usual ones are used.',
})
P='buchla-205'; OUT=sys.argv[1]; os.makedirs(OUT,exist_ok=True); rid=str(uuid.uuid5(NS,P)); sid={c:str(uuid.uuid5(NS,P+c)) for c in 'AB'}
CM=['Buchla drawing B2050, "Dual Matrix Mixer Model 205", 7-3-70','Scan via fluxmonkey.com (courtesy of Grant Richter)']; U7='Buchla200:uA741'
COL=[('BRN','GRN'),('RED','BLU'),('ORN','VIO'),('YEL','GREY')]; T='abcd'
def matrix(c):
    b=0 if c=='A' else 1
    s=Sheet(P,f'/{rid}/{sid[c]}','"A3"',f'Buchla 205 Matrix Mixer: mixer {c}',CM,'2026-12-24')
    R=lambda *a,**k:s.two('R',*a,**k); C=lambda *a,**k:s.two('C',*a,**k); g=lambda x,y,r=0:s.pwr('GND',x,y,r)
    s.text(f'5 INPUTS x 4 OUTPUTS, inputs {5*b+1} to {5*b+5}',14,14,1.8,True); s.text('MIX AMPLIFIERS',142,14,1.8,True)
    if b: s.text('COMMON OUTPUTS (A + B)',212,14,1.8,True)
    for k in range(5):
        x=16+24*k; i=5*b+k; s.w((x,42),(x,200)); s.jack(f'J{i+1}',f'IN {i+1}',x,200,'B')
        for r in range(4):
            y=42+36*r; q_=20*b+4*k+r; s.two('R',f'R{q_+1}','33k',(x,y),(x+10,y)); s.pot(f'R{q_+41}','50k',x+13,y,'L',note='audio taper'); s.w((x+13,y-3),(x+13,y-6)); s.w((x+13,y+3),(x+13,y+6))
        s.place('Switch:SW_SPST',f'S{i+1}','MON',x+6,188,rp=(x+6,185,'c'),vp=(x+6,191,'c')); s.w((x,188),(x+2,188)); s.w((x+10,188),(x+12,188),(x+12,184)); R(f'R{81+i}','68k',(x+12,172),(x+12,184)); s.w((x+12,172),(x+12,168))
    s.w((28,168),(136,168)); s.glabel('MON',136,168,0,'output')
    for r in range(4):
        y=42+36*r; s.w((29,y+6),(134,y+6)); g(134,y+6); s.w((29,y-6),(154,y-6),(154,y-2),(158,y-2)); s.text(COL[r][0],136,y-7,1.2)
        rf,rp,ro=[(92+2*r,93+2*r,100+r),(104+8*r,105+8*r,106+8*r)][b]
        s.op(U7,f'IC{1+r+4*b}','741',164,y); R(f'R{rp}','4.7k',(144,y+2),(158,y+2)); g(144,y+2)
        s.w((150,y-6),(150,y-20)); C(f'C{1+r+4*b}','100pF',(150,y-12),(176,y-12)); R(f'R{rf}','33k',(150,y-20),(176,y-20)); s.w((176,y-20),(176,y),(170,y)); s.w((176,y),(180,y))
        if not b:
            R(f'R{ro}','470',(180,y),(196,y)); s.jack(f'J{11+r}',f'A {r+1} OUT ({COL[r][1]})',196,y,'R'); s.w((180,y),(180,y+8)); s.glabel(T[r],180,y+8,270,'output')
        else:
            s.w((180,y),(180,y-10)); R(f'R{ro}','470',(180,y-10),(196,y-10)); s.jack(f'J{15+r}',f'B {r+1} OUT ({COL[r][1]})',196,y-10,'R')
            R(f'R{108+8*r}','15k',(180,y),(196,y)); s.w((196,y),(230,y)); s.glabel(T[r],184,y+8,180,'input'); R(f'R{107+8*r}','15k',(184,y+8),(200,y+8)); s.w((200,y+8),(212,y+8),(212,y))
            s.op(U7,f'IC{9+r}','741',236,y+2); R(f'R{109+8*r}','4.7k',(216,y+4),(230,y+4),below=True); g(216,y+4)
            s.w((222,y),(222,y-18)); C(f'C{9+r}','100pF',(222,y-10),(248,y-10)); R(f'R{110+8*r}','15k',(222,y-18),(248,y-18)); s.w((248,y-18),(248,y+2),(242,y+2)); R(f'R{111+8*r}','470',(248,y+2),(264,y+2)); s.jack(f'J{19+r}',f'A+B {r+1} OUT ({COL[r][1]})',264,y+2,'R')
    s.write(f'{OUT}/mixer_{c.lower()}.kicad_sch')
for c in 'AB': matrix(c)
s=Sheet(P,'/'+rid,'"A3"','Buchla 205 Matrix Mixer: overview, monitor, supplies',CM,'2026-12-24'); s.uuid=rid
R=lambda *a,**k:s.two('R',*a,**k); C=lambda *a,**k:s.two('C',*a,**k); g=lambda x,y,r=0:s.pwr('GND',x,y,r)
s.text('MIXERS',18,18,2,True); s.subsheet('Mixer A (inputs 1-5)','mixer_a.kicad_sch',18,24,46,16,sid['A'],2); s.subsheet('Mixer B (inputs 6-10) and common outputs','mixer_b.kicad_sch',18,50,46,16,sid['B'],3)
s.text('MONITOR MIX',110,18,2,True); s.glabel('MON',112,48,180,'input'); s.w((112,48),(128,48)); s.op(U7,'IC13','741',134,50); s.w((128,52),(124,52),(124,54)); R('R137','4.7k',(124,54),(124,66)); g(124,66)
s.w((120,48),(120,28)); C('C13','47pF',(120,28),(146,28)); R('R136','68k',(120,38),(146,38)); s.w((146,28),(146,50),(140,50)); s.w((146,50),(152,50)); s.w((152,40),(152,60)); R('R138','15k',(152,40),(168,40)); R('R139','15k',(152,60),(168,60)); s.jack('J23','L. MON (GRN/W)',168,40,'R'); s.jack('J24','R. MON (VIO/W)',168,60,'R')
s.text('GROUND',214,18,2,True); g(230,28,180); s.w((230,28),(230,30)); R('R91','2.2',(230,30),(230,44)); s.pwr('Earth',230,44)
s.text('SUPPLIES (13 x 741; pins inferred)',18,88,2,True)
s.pwr('+15V',18,102); R('R140','2.2',(18,102),(32,102)); s.pwr('-15V',18,134,180); R('R141','2.2',(18,134),(32,134)); s.w((32,102),(314,102)); s.w((32,134),(314,134)); s.label('+15 BOARD',34,102); s.label('-15 BOARD',34,134)
for i in range(13):
    x=44+22*i; p=s.place(U7,f'IC{i+1}','741',x,118,unit=2,rp=(x-1,117,'left'),vp=(x-1,119,'left')); s.w(p['7'],(p['7'][0],102)); s.w(p['4'],(p['4'][0],134)); C(f'C{14+i}','.01uF',(x+10-4,102),(x+10-4,134),left=False)
s.text('''NOTES
Original part numbers. GND is the original's "0V"; the Earth symbol is chassis, joined through R91.
Nets a, b, c, d carry mixer A's four sums to the common output amplifiers on the mixer B sheet. MON is the monitor bus.
On the scan, the fourth pots of rows 1 and 2 read "R43" and "R44". Those numbers are already used in column 1,
so they are R53 and R54 here, which fits the numbering of the other rows.
The pots' common line and the board's "0v" are taken as one net (inferred). J numbers are added here.''',18,176,1.6)
s.write(f'{OUT}/{P}.kicad_sch'); project(OUT,P,'',[[rid,""],[sid['A'],"Mixer A"],[sid['B'],"Mixer B"]])
