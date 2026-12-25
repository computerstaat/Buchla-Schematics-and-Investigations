import sys,os,uuid; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','tools'))
from kisch import *
unsure({
 'IC3': 'Type and use as filter op amp hard to read on the scan.',
 'C101': 'Lower end is drawn open. 0 V is assumed.',
 'R39': 'Reads like a second R29. The number 39 is a guess.',
 'RV1 RV201': 'M pot: no value on the drawing.',
 'RV3 RV203': 'Offset pot: no value on the drawing.',
 'IC1 IC2 IC4 IC5 IC6 IC7': 'Supply pins are not on the drawing. The usual ones are used.',
})
P='buchla-257'; D='2026-12-24'; OUT=sys.argv[1]; os.makedirs(OUT,exist_ok=True)
C0=['Buchla drawing B 2570, 9-20-74 (scan via fluxmonkey.com)','R1xx, C1xx, RV, J, S: not numbered on the original']
rid=str(uuid.uuid5(NS,P+'root')); sid={c:str(uuid.uuid5(NS,P+c)) for c in 'AB'}
root=Sheet(P,'/'+rid,'"A3"','Buchla 257 Dual CV Processor: common circuits',C0,D); root.uuid=rid
s=root; R=lambda *a,**k:s.two('R',*a,**k); C=lambda *a,**k:s.two('C',*a,**k)
UN='unnumbered on the original'
s.text('TRIANGLE CARRIER, about 21 kHz, 0 to +10 V (one per module)',22,18,2,True)
s.place('Buchla200:RC4136','IC2','4136',60,50,unit=4,rp=(60,44,'left'),vp=(60,56,'left'))
s.w((54,48),(44,48),(44,28),(60,28)); R('R3','33k',(60,28),(72,28)); s.w((72,28),(112,28)); s.w((36,48),(44,48)); C('C1','.0015uF',(36,48),(36,56)); s.pwr('GND',36,56)
s.w((54,52),(50,52),(50,62)); s.w((24,62),(50,62)); R('R2','15k',(24,48),(24,62)); s.pwr('+15V',24,48); R('R1','6.8k',(24,62),(24,76)); s.pwr('GND',24,76)
R('R109','15k',(50,62),(70,62),note=UN); s.w((70,62),(70,50)); s.w((66,50),(76,50)); R('R4','47k',(76,50),(88,50)); s.w((88,50),(98,50))
s.w((74,50),(74,42)); s.glabel('TRI',74,42,90,'output')
s.place('Comparator:LM339','IC1','LM339',104,52,mirror='x',unit=4,rp=(103,46,'left'),vp=(103,59,'left'))
s.w((94,50),(94,40)); s.two('D','D2','1N457',(106,40),(94,40)); s.w((106,40),(130,40))
s.w((110,52),(112,52)); s.w((112,28),(112,70),(108,70)); R('R110','15k 1%',(112,28),(126,28),note=UN); s.pwr('+15V',126,28)
s.w((98,54),(92,54),(92,70)); R('R111','150k',(78,58),(90,58),note=UN); s.w((90,58),(92,58)); s.pwr('+15V',78,58)
R('R112','49.9k 1%',(78,70),(92,70),note=UN); s.pwr('GND',78,70); R('R113','3.3k',(92,70),(108,70),note=UN)
s.text('INPUT CLAMP, about +0.3 V',134,18,2,True)
s.place('Buchla200:RC4136','IC5','4136',150,50,rot=180,unit=4,rp=(148,44,'left'),vp=(148,56,'left'))
s.w((144,50),(130,50),(130,40)); R('R114','680',(130,40),(162,40),note=UN); s.w((162,40),(162,48),(156,48)); R('R115','33k',(162,40),(176,40),note=UN); s.pwr('+15V',176,40)
s.w((156,52),(164,52)); R('R116','33k',(164,52),(176,52),note=UN); s.pwr('+15V',176,52); s.w((162,52),(162,62)); s.two('D','D1','1N457',(162,62),(176,62)); s.pwr('GND',176,62)
s.w((130,50),(130,60)); s.glabel('CLAMP',130,60,270,'output')
s.text('CHANNELS (identical circuits)',190,18,2,True)
root.subsheet('Channel A','channel_a.kicad_sch',190,26,44,16,sid['A'],2); root.subsheet('Channel B','channel_b.kicad_sch',190,52,44,16,sid['B'],3)
s.text('IC SUPPLY PINS (not drawn on the original; inferred, see notes)',22,92,2,True)
x=30
for r,v in(('IC2','4136'),('IC3','4136'),('IC5','4136'),('IC6','4136')):
    p=s.place('Buchla200:RC4136',r,v,x,108,unit=5,rp=(x+2,107,'left'),vp=(x+2,109,'left')); s.pwr('+15V',*p['11']); s.pwr('-15V',*p['7'],180); x+=22
p=s.place('Comparator:LM339','IC1','LM339',x,108,unit=5,rp=(x+2,107,'left'),vp=(x+2,109,'left')); s.pwr('+15V',*p['3']); s.pwr('GND',*p['12']); x+=24
for r in('IC4','IC7'):
    p=s.place('4xxx:4016',r,'4016',x,108,unit=5,rp=(x+6,107,'left'),vp=(x+6,109,'left')); s.pwr('+15V',*p['14']); s.pwr('GND',*p['7']); x+=24
s.text('SPARE SECTIONS',206,92,2,True)
def spare(lid,r,v,x,y,u,rp):
    for q_ in s.place(lid,r,v,x,y,unit=u,rp=rp,vp=(rp[0],rp[1]+12 if 'C4136' in lid or 'LM' in lid else rp[1]+11,'left')).values(): s.nc(q_)
spare('Comparator:LM339','IC1','LM339',214,108,2,(212,102,'left')); spare('Buchla200:RC4136','IC3','4136',232,108,3,(230,102,'left'))
spare('Buchla200:RC4136','IC6','4136',214,126,3,(212,120,'left')); spare('4xxx:4016','IC4','4016',232,128,3,(236,122,'left')); spare('4xxx:4016','IC7','4016',232,146,3,(236,140,'left'))
s.text('NOTES',22,132,2,True)
s.text('''Same net name = connected. Crossing wires without a dot are not connected. GND is the original's "0".
GNDPWR is the circled "0" and +12V the circled "+12" on the original: read as the lamp supply, kept apart from audio 0.
Channel A is the circuit as drawn. Channel B is the "rest of circuit duped": its parts are the channel A numbers + 200,
except IC5, IC6, IC7, which are the original's IC2B, IC3B, IC4B.
INFERRED, not written on the original: supply pins; which 4136 the output filter uses (IC3 pins 4, 5, 6: the only
section left); C101's lower end (drawn open, taken as 0); D3 for channel B.
IC1 pins 4, 5, 2 for channel B are written in square boxes on the original.
For 10 V control voltages the original changes six resistors per channel: R101 68k, R103 200k, R14 and R18 49.9k,
R37 and R108 68k.''',22,152,1.6)
s.write(f'{OUT}/{P}.kicad_sch')

def channel(c):
    global s
    B=200 if c=='B' else 0; ic=(lambda n:f'IC{n+3}') if B else (lambda n:f'IC{n}')
    n=lambda r:re.sub(r'\d+',lambda m:str(int(m[0])+B),r)
    s=Sheet(P,f'/{rid}/{sid[c]}','"User" 482 238',f'Buchla 257 Dual CV Processor: channel {c}',C0+['Vout = K*Va + (1-M)*Vb + M*Vc + Voffset'],D)
    dy=-24
    T=lambda p:(p[0],p[1]+dy)
    def R(r,v,a,b,**k): return s.two('R',n(r),v,T(a),T(b),**k)
    def Cc(r,v,a,b,**k): return s.two('C',n(r),v,T(a),T(b),**k)
    W=lambda *p:s.w(*map(T,p)); pw=lambda nm,x,y,rot=0:s.pwr(nm,x,y+dy,rot)
    Tx=lambda t,x,y,z=2,b=True:s.text(t,x,y+dy,z,b)
    op=lambda lid,r,v,x,y,**k:s.place(lid,r,v,x,y+dy,rp=(x-1,y+(7 if 'mirror' in k else -6)+dy,'left'),vp=(x-1,y+(9 if 'mirror' in k else 7)+dy,'left'),**k)
    ed=lambda t,x,y:None if B else s.text(t,x,y+dy,1.2)
    Q='Buchla200:RC4136'
    def jack(r,nm,x,y,right=False):
        s.place('Connector_Generic:Conn_01x01',n(r),nm,x+(4 if right else -4),y+dy,rot=0 if right else 180,rp=(x+(1 if right else -7),y-5+dy,'left'),vp=(x+(1 if right else -7),y-3+dy,'left'),note=UN)
    # M control and PWM
    Tx('A  M CONTROL',22,42); Tx('B  PULSE-WIDTH MODULATOR',88,42)
    jack('J1','M IN',22,60); R('R101','91k',(22,60),(36,60),note='68k for 10 V CV; '+UN); W((36,60),(56,60)); ed('edge 8',41,59.5)
    s.place('Device:R_Potentiometer_US',n('RV1'),'M',24,78+dy,rp=(14,77+dy,'left'),vp=(14,79+dy,'left'),note='value not given; '+UN); pw('+15V',24,75); pw('GND',24,81)
    W((27,78),(28,78)); R('R102','100k 1%',(28,78),(38,78),note=UN); W((38,78),(38,60))
    op(Q,ic(2),'4136',62,62,mirror='x',unit=3); W((50,60),(50,44)); R('R7','68k 1%',(50,53),(72,53)); Cc('C2','100pF',(50,44),(72,44)); W((72,44),(72,62)); W((68,62),(76,62))
    W((56,64),(52,64)); R('R8','22k',(52,64),(52,76)); pw('GND',52,76)
    R('R9','10k 1%',(76,62),(88,62)); W((88,62),(104,62)); R('R10','10k 1%',(90,48),(90,62)); s.glabel('TRI',90,48+dy,90,'input')
    W((98,62),(98,52)); s.two('D',n('D3'),'1N457',T((112,52)),T((98,52))); s.glabel('CLAMP',112,52+dy,0,'input')
    op('Comparator:LM339','IC1','LM339',110,64,unit=1 if B else 3); W((104,66),(90,66)); R('R11','4.7k',(100,66),(100,78)); pw('GND',100,78)
    Cc('C101','100pF',(90,66),(90,78),note='lower end drawn open on the original; '+UN); pw('GND',90,78)
    W((116,64),(132,64)); R('R12','10k',(124,52),(124,64)); pw('+15V',124,52); R('R13','4.7k',(132,64),(132,78)); W((132,78),(132,96)); s.label('PWM'+c,132,80+dy)
    # Vb / Vc
    Tx('C  INPUT SCALING',22,92); Tx('D  CROSSFADE SWITCHES',106,92)
    jack('J2','Vb IN',22,100); W((22,100),(56,100)); ed('edge 5',47,99.5); W((44,100),(44,112)); R('R103','180k',(32,112),(44,112),note='200k for 10 V CV; '+UN)
    s.place('Switch:SW_SPST',n('S1'),'+.5',26,112+dy,rp=(26,109+dy,'c'),vp=(26,115+dy,'c'),note=UN); W((30,112),(32,112)); pw('+15V',22,112)
    jack('J3','Vc IN',22,140); W((22,140),(56,140)); ed('edge 6',47,139.5)
    for y,(a,b,g,f),(u,pp) in((100,('R14','R15','R16','R17'),(2,0)),(140,('R18','R19','R20','R21'),(1,0))):
        R(a,'91k',(56,y),(68,y),note='49.9k for 10 V CV'); W((68,y),(84,y)); R(b,'49.9k 1%',(72,y),(72,y+12),left=True); pw('GND',72,y+12)
        op(Q,ic(2),'4136',90,y+2,unit=u); W((84,y+4),(80,y+4),(80,y+14)); R(g,'49.9k 1%',(80,y+14),(80,y+26)); pw('-15V',80,y+26,180)
        R(f,'20k 1%',(80,y+14),(104,y+14)); W((104,y+14),(104,y+2)); W((96,y+2),(126,y+2))
    sw=lambda x,y,u,rx,ry:s.place('4xxx:4016',ic(4),'4016',x,y+dy,unit=u,rp=(rx,ry+dy,'left'),vp=(rx,ry+2+dy,'left'))
    sw(132,102,1,122,96); sw(132,142,2,122,136); sw(150,90,4,152,84)
    W((132,84),(150,84)); W((144,90),(140,90)); pw('GND',140,90); # pins 11/10
    W((156,90),(160,90),(160,130),(132,130),(132,136)); R('R22','22k',(160,76),(160,90)); pw('+15V',160,76); s.label('PWMN'+c,134,130+dy)
    W((138,102),(148,102)); R('R24','1k',(148,102),(148,114)); R('R23','1k',(148,114),(148,128)); W((148,128),(148,142),(138,142)); W((148,114),(166,114))
    # filter
    Tx('E  CARRIER FILTER',168,86); Tx('F  SUMMERS AND OUTPUT',256,42)
    R('R25','33k',(166,114),(178,114)); W((178,114),(182,114)); R('R26','33k',(182,114),(194,114)); W((194,114),(204,114)); Cc('C4','220pF',(196,114),(196,126)); pw('GND',196,126)
    Cc('C3','910pF',(180,96),(180,114)); W((180,96),(220,96),(220,112)); R('R27','68k',(200,96),(200,110)); W((200,110),(204,110)); op(Q,ic(3),'4136',210,112,mirror='x',unit=2); W((216,112),(222,112))
    R('R28','15k',(222,112),(234,112)); W((234,112),(238,112)); R('R29','15k',(238,112),(250,112)); W((250,112),(254,112)); R('R30','15k',(254,112),(266,112)); W((266,112),(280,112))
    Cc('C102','910pF',(236,112),(236,126),note=UN); Cc('C103','910pF',(252,112),(252,126),note=UN); W((236,126),(252,126)); Cc('C104','910pF',(252,126),(268,126),note=UN); W((268,126),(268,112))
    R('R104','1.5k',(236,126),(236,138),note=UN); pw('GND',236,138); R('R105','6.8k',(246,126),(246,138),note=UN); pw('GND',246,138)
    # summer 1
    op(Q,ic(3),'4136',286,114,mirror='x',unit=1); W((274,112),(274,84)); R('R33','49.9k 1%',(274,98),(298,98)); Cc('C7','470pF',(274,90),(298,90)); W((298,90),(298,114)); R('R34','680k',(274,72),(274,84))
    s.place('Device:R_Potentiometer_US',n('RV2'),'500k',274,62+dy,rp=(264,61+dy,'left'),vp=(264,63+dy,'left'),note='offset trimmer; '+UN); W((277,62),(280,62),(280,58),(274,58),(274,59)); pw('+15V',274,58); W((274,65),(274,72))
    W((280,116),(278,116),(278,118)); R('R32','4.7k',(278,118),(278,130)); pw('GND',278,130)
    W((292,114),(302,114)); R('R35','49.9k 1%',(302,114),(314,114)); W((314,114),(328,114))
    op(Q,ic(3),'4136',334,116,mirror='x',unit=4); W((328,118),(326,118),(326,120)); R('R36','4.7k',(326,120),(326,132)); pw('GND',326,132)
    W((322,114),(322,92)); R('R37','91k',(322,100),(346,100),note='68k for 10 V CV'); Cc('C8','220pF',(322,92),(346,92)); W((340,116),(346,116)); R('R38','220',(346,102),(346,116)); W((346,102),(346,64))
    W((346,84),(358,84)); jack('J4','VOLTAGE OUT',358,84,True); ed('edge 3',349,86.5)
    # LED
    R('R39','15k',(332,64),(346,64)); W((326,64),(332,64)); s.place('Device:Q_NPN_EBC',n('Q1'),'2N1711',322,64+dy,mirror='y',rp=(308,63+dy,'left'),vp=(308,65+dy,'left')); R('R40','33k',(330,64),(330,76)); pw('GND',330,76)
    R('R41','680',(320,68),(320,80)); pw('GNDPWR',320,80); s.two('LED',n('D4'),'LED',T((320,46)),T((320,60))); pw('+12V',320,46); ed('edge 4',321,59)
    # panel offset / K
    W((268,126),(268,154)); ed('edge 2',269,145); s.place('Device:R_Potentiometer_US',n('RV3'),'V OFFSET',240,154+dy,rp=(226,153+dy,'left'),vp=(226,155+dy,'left'),note='value not given; '+UN); pw('GND',240,151,180); pw('-15V',240,157,180)
    W((243,154),(246,154)); R('R107','100k 1%',(246,154),(260,154),note=UN); W((260,154),(287,154))
    s.place('Device:R_Potentiometer_US',n('RV4'),'K 10k',290,154+dy,rot=270,rp=(288,149+dy,'left'),vp=(288,151+dy,'left'),note=UN); W((293,154),(318,154),(318,114)); ed('edge 1',319,145)
    W((290,157),(290,164)); R('R108','91k',(290,164),(304,164),note='68k for 10 V CV; '+UN); jack('J5','Va IN',304,164,True)
    s.write(f'{OUT}/channel_{c.lower()}.kicad_sch')
for c in 'AB': channel(c)
write_custom_lib(f'{OUT}/Buchla200.kicad_sym')
open(f'{OUT}/sym-lib-table','w').write('(sym_lib_table\n  (lib (name "Buchla200")(type "KiCad")(uri "${KIPRJMOD}/Buchla200.kicad_sym")(options "")(descr "Symbols missing from the stock KiCad libraries"))\n)\n')
open(f'{OUT}/{P}.kicad_pro','w').write(json.dumps({"meta":{"filename":P+".kicad_pro","version":1},"schematic":{"legacy_lib_dir":"","legacy_lib_list":[]},"sheets":[[rid,""],[sid['A'],"Channel A"],[sid['B'],"Channel B"]],"text_variables":{}},indent=2))
