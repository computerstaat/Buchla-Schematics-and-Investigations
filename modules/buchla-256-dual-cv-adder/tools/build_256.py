import sys,os; sys.path.insert(0,os.environ.get('KISCH',os.path.dirname(os.path.abspath(__file__))))
from kisch import *
unsure({
 'IC1 IC2 IC3 IC4': 'Supply pins are not on the drawing. The usual ones are used.',
 'C101 C102 C103 C104': 'Only on the layout, not on the schematic. Number added.',
})
P='buchla-256'; OUT=sys.argv[1]; rid=str(uuid.uuid5(NS,P))
s=Sheet(P,'/'+rid,'"A3"','Buchla 256 Dual Control Voltage Adder',['Buchla drawings B2560 (9/27/70, revised 4/71) and B2561 (layout)','Scan via fluxmonkey.com (courtesy of Grant Richter)'],'2026-12-24'); s.uuid=rid
U7='Buchla200:uA741'
for ch in(0,1):
    oy=ch*76; n=lambda r:'R%d'%(int(r[1:])+21*ch); ic=lambda i:f'IC{i+2*ch}'; Y=lambda y:y+oy
    s.text(f'CHANNEL {ch+1}',14,Y(24),2,True)
    if ch==0:
        for t,x in(('A  INPUT SCALING',38),('B  INVERTER',124),('C  SUMMER',156),('D  OUTPUT STAGE',222)): s.text(t,x,Y(24),1.6,True)
    R=lambda r,v,a,b,**k:s.two('R',n(r),v,(a[0],Y(a[1])),(b[0],Y(b[1])),**k); W=lambda *p:s.w(*[(x,Y(y)) for x,y in p]); pw=lambda m,x,y,r=0:s.pwr(m,x,Y(y),r)
    for k in range(4):
        x=40+20*k; s.pot(n(f'R{k+1}'),'10k',x,Y(50),'L'); W((x,47),(x,40)); W((x,53),(x,60)); W((x-3,50),(x-8,50),(x-8,64)); R(f'R{k+5}','100k 1%',(x-8,64),(x-8,76)); s.jack(f'J{k+1+5*ch}',f'IN {k+1}',x-8,Y(78),'B'); W((x-8,76),(x-8,78))
    W((40,40),(130,40),(130,46),(136,46)); W((40,60),(164,60)); s.text('BLU +',104,Y(39),1.2); s.text('GRN -',104,Y(59),1.2)
    s.op(U7,ic(1),'741',142,Y(48)); W((136,50),(134,50),(134,62)); R('R13','2.2k',(134,62),(134,74)); pw('GND',134,74)
    R('R11','24.9k 1%',(130,40),(154,40)); W((154,40),(154,48),(148,48)); R('R12','24.9k 1%',(154,48),(154,60))
    s.pot(n('R9'),'10k OFFSET',112,Y(82),'R'); pw('+15V',112,79); pw('GND',112,85); W((115,82),(122,82),(122,78)); R('R10','49.9k 1%',(122,66),(122,78)); W((122,66),(122,40))
    R('R14','49.9k 1%',(164,60),(178,60)); s.op(U7,ic(2),'741',176,Y(78),inv=False); W((160,60),(160,76),(170,76)); W((170,80),(166,80),(166,82)); R('R18','2.2k',(166,82),(166,94)); pw('GND',166,94)
    R('R19','33k',(182,78),(196,78)); W((196,78),(196,46),(200,46)); R('R15','6.8k',(196,30),(196,44)); W((196,44),(196,46)); pw('+24V',196,30)
    s.place('Device:Q_PNP_EBC',f'Q{1+ch}','2N4248',204,Y(46),mirror='x',rp=(208,Y(45),'left'),vp=(208,Y(47),'left'))
    R('R16','1k',(206,30),(206,42)); pw('+24V',206,30); R('R17','3.3k',(220,30),(220,42)); pw('+15V',220,30); W((220,42),(206,42))
    W((206,50),(206,62)); W((178,60),(206,60)); W((206,54),(220,54)); R('R21','2.2M',(220,54),(220,68)); pw('-15V',220,68,180); R('R20','220',(206,62),(206,76)); W((206,76),(206,82),(226,82)); s.jack(f'J{5+5*ch}','VOLTAGE OUT (VIO)',226,Y(82),'R')
    s.two('D',f'D{1+ch}','1N457',(184,Y(60)),(184,Y(46))); pw('+15V',184,46)
s.text('IC SUPPLIES (inferred)',252,24,2,True)
for i in range(4):
    x=258+(i%2)*30; y=44+(i//2)*32; p=s.place(U7,f'IC{i+1}','741',x,y,unit=2,rp=(x+1,y-1,'left'),vp=(x+1,y+1,'left')); s.pwr('+15V',*p['7']); s.pwr('-15V',*p['4'],180)
    s.two('C',f'C{101+i}','.01uF',(x+10,y-6),(x+10,y+6),note='on the layout drawing without a number'); s.w((x-2,y-6),(x+10,y-6)); s.w((x-2,y+6),(x+10,y+6))
s.text('''NOTES
Original part numbers. Channel 2: R22 to R42, IC3, IC4, Q2.
D2 and C101 to C104 have no numbers on the original.
C101 to C104 are on the layout only; wiring across the supplies inferred.
R10, R14, R21 are the 4/71 revised values. The older layout shows
R14 as 100k and R21 as 47k.
Wire colours in brackets are from the original.''',246,132,1.5)
s.write(f'{OUT}/{P}.kicad_sch') if os.makedirs(OUT,exist_ok=True) is None else 0
project(OUT,P,'',[[rid,""]])
