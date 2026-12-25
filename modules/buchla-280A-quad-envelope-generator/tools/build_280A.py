import sys,os; sys.path.insert(0,os.environ.get('KISCH',os.path.dirname(os.path.abspath(__file__))))
from kisch import *
unsure({
 'C101 C301 C501 C701': 'Timing capacitor has no value on the drawing. 1 uF is an estimate from the times.',
 'IC1 IC2 IC3 IC4 IC5 IC201 IC202 IC203 IC204 IC205 IC401 IC402 IC403 IC404 IC405 IC601 IC602 IC603 IC604 IC605': 'The drawing does not number the ICs. Order and pins chosen here.',
})
A='Buchla200:uA741'; UN='not numbered on the original'
def npn(s,r,v,x,y): return s.place('Device:Q_NPN_EBC',r,v,x,y,rp=(x+4,y-1,'left'),vp=(x+4,y+1,'left'))
def pnp(s,r,v,x,y): return s.place('Device:Q_PNP_EBC',r,v,x,y,mirror='x',rp=(x+4,y-1,'left'),vp=(x+4,y+1,'left'))
def tools(s,b):
    n=lambda r:re.sub(r'\d+',lambda m:str(int(m[0])+b),r); U=lambda k:(lambda r,v,p,q,**kw:s.two(k,n(r),v,p,q,**kw))
    return [n]+[U(k) for k in('R','C','CP','D','Z','LAMP')]+[s.w,lambda t,x,y,a=0:s.glabel(t,x,y,a,'passive'),s.pwr]
P='buchla-280A'; OUT=sys.argv[1]; os.makedirs(OUT,exist_ok=True); rid=str(uuid.uuid5(NS,P)); sid={c:str(uuid.uuid5(NS,P+str(c))) for c in(1,2,3,4)}
CM=['Buchla drawing B2800A, 3-23-71','Scan via fluxmonkey.com (courtesy of Grant Richter)']
def channel(c):
    s=Sheet(P,f'/{rid}/{sid[c]}','"A3"',f'Buchla 280A Quad Envelope Generator: channel {c}',CM,'2026-12-24'); n,R,C,CP,D,Z,LA,W,G,V=tools(s,200*(c-1)); J=lambda k:f'J{k+3*(c-1)}'
    for t,x,y in(('A  ATTACK CURRENT',56,26),('B  DECAY CURRENT',56,84),('C  TIMING CAPACITOR AND BUFFER',124,24),('D  END-POINT COMPARATOR',194,34),('E  ATTACK / DECAY MEMORY',240,28),('F  LAMP',194,78),('G  IC SUPPLIES',30,152)): s.text(t,x,y,1.7,True)
    V('+15V',40,30); R('R101','680',(40,30),(40,44)); W((40,44),(40,48)); R('R102','33k',(40,48),(40,62)); W((40,62),(40,76)); R('R103','33k',(40,76),(40,90)); W((40,90),(40,98)); R('R104','330',(40,98),(40,112)); V('GND',40,112)
    W((40,46),(60,46)); s.op(A,n('IC1'),'741',66,44,inv=True,unit=1); R('R105','4.7k',(72,44),(86,44)); W((86,44),(92,44)); pnp(s,n('Q1'),'2N4248',96,44); W((98,40),(98,32),(54,32),(54,42),(60,42)); W((98,32),(116,32)); R('R107','47',(116,32),(116,46)); W((116,46),(116,51)); s.pot(n('R109'),'250k ATTACK',116,54,'R'); W((119,54),(124,54),(124,59),(116,59)); W((116,57),(116,60)); V('+15V',116,60,180)
    W((40,96),(60,96)); s.op(A,n('IC2'),'741',66,98,inv=False,unit=1); R('R106','4.7k',(72,98),(86,98)); W((86,98),(92,98)); npn(s,n('Q2'),'2N3565',96,98); W((98,102),(98,112),(54,112),(54,100),(60,100)); R('R108','47',(98,112),(98,124)); W((98,124),(98,129)); s.pot(n('R110'),'250k DECAY',98,132,'R'); W((101,132),(108,132),(108,137),(98,137)); W((98,135),(98,138)); V('GND',98,138)
    W((98,48),(98,94)); W((98,72),(140,72)); C('C101','1uF',(108,72),(108,86),note='no value on the original; 1 uF chosen to give the published .001 to 10 s range'); V('GND',108,86)
    s.op(A,n('IC3'),'MC1456CG',146,74,inv=False,unit=1); V('+15V',134,30); R('R111','4.7M',(134,30),(134,44)); W((134,44),(134,88)); W((134,76),(140,76)); R('R112','4.7M',(134,88),(134,102)); V('GND',134,102); R('R113','100k',(134,86),(170,86)); R('R114','220',(152,74),(166,74)); W((166,74),(170,74)); D('D1','1N457',(170,74),(170,86)); W((170,86),(170,130)); s.jack(J(1),'C.V. OUT',170,130,'B')
    s.op(A,n('IC4'),'741',196,66,inv=False,unit=1); W((170,90),(182,90),(182,68),(190,68)); V('+15V',186,34); R('R115','33k',(186,34),(186,48),left=True); W((186,48),(186,64),(190,64)); R('R116','33k',(186,52),(208,52)); W((208,52),(208,66)); W((202,66),(208,66)); W((208,52),(212,52)); D('D101','1N457',(226,52),(212,52),note=UN); R('R117','1M',(226,52),(240,52)); W((240,52),(270,52))
    C('C102','.01uF',(208,66),(222,66)); W((222,66),(238,66)); D('D2','1N457',(228,66),(228,80)); W((228,80),(228,130)); s.jack(J(2),'PULSE OUT',228,130,'B'); R('R118','100k',(238,66),(238,80)); V('GND',238,80)
    s.op(A,n('IC5'),'741',276,50,inv=False,unit=1); R('R119','47k',(250,52),(250,66)); V('GND',250,66); R('R120','47k',(260,52),(260,66)); W((260,66),(260,76)); D('D3','1N457',(260,90),(260,76)); W((260,90),(260,130)); s.jack(J(3),'PULSE IN',260,130,'B')
    W((270,48),(266,48),(266,36)); R('R121','4.7k',(252,36),(266,36)); V('GND',252,36); R('R122','47k',(266,36),(288,36)); W((282,50),(288,50),(288,18),(28,18),(28,70),(40,70))
    W((170,104),(184,104)); npn(s,n('Q3'),'2N3565',188,104); V('+24V',190,82); R('R123','10k',(190,82),(190,94)); W((190,94),(190,100)); W((190,98),(198,98)); pnp(s,n('Q4'),'2N4248',202,98); W((204,94),(204,82)); V('+24V',204,82); W((204,102),(204,104)); R('R124','5.6k',(204,104),(204,116)); W((204,116),(204,120)); W((190,108),(190,118),(204,118)); R('R125','6.8k',(204,120),(204,132)); V('GND',204,132); W((204,104),(216,104)); LA('LA1','LAMP',(216,104),(216,118),note=UN); V('GND',216,118)
    for i in range(5):
        p=s.place(A,n(f'IC{i+1}'),'MC1456CG' if i==2 else '741',40+24*i,172,unit=2,rp=(42+24*i,171,'left'),vp=(42+24*i,173,'left')); V('+15V' if i==3 else '+24V',*p['7']); V('-15V' if i==3 else '-5V',*p['4'],180)
    s.write(f'{OUT}/channel_{c}.kicad_sch')
for c in sid: channel(c)
s=Sheet(P,'/'+rid,'"A4"','Buchla 280A Quad Envelope Generator',CM,'2026-12-24'); s.uuid=rid; s.text('FOUR IDENTICAL CHANNELS',16,18,2,True)
for c in sid: s.subsheet(f'Channel {c}',f'channel_{c}.kicad_sch',16+52*(c-1),26,44,18,sid[c],c+1)
s.text('''NOTES
IC1 to IC5, Q1 to Q4 and D1 to D3 are named in the part list of the original. Which IC is which is inferred:
IC3 is the buffer (the MC1456 has the low input current it needs) and IC4 makes the pulse (as a note on the drawing says).
R, C, J, LA and D101 are not numbered on the original and are numbered from 101 here.
Channels 2, 3 and 4 add 200, 400 and 600.
C101, the timing capacitor, is drawn without a value. 1 uF is an estimate from the published range of .001 to 10 seconds.
The IC pin numbers are inferred. The drawing shows no sustained / transient switch.''',16,66,1.6)
s.write(f'{OUT}/{P}.kicad_sch'); project(OUT,P,'',[[rid,""]]+[[sid[c],f"Channel {c}"] for c in sid])
