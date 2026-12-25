import sys,os; sys.path.insert(0,os.environ.get('KISCH',os.path.dirname(os.path.abspath(__file__))))
from kisch import *
unsure({
 'D102': 'Reads 1N5240 (10 V), but the line is marked -3 V, which would fit 1N5242.',
 'R11 R211 R411 R611': 'First digit is smudged. Read as 10k.',
 'S1 S201 S401 S601': 'Which position is which is inferred.',
 'IC1 IC2 IC3 IC201 IC202 IC203 IC401 IC402 IC403 IC601 IC602 IC603': 'Pin numbers are not on the drawing. The usual ones are used.',
})
A='Buchla200:uA741'; UN='not numbered on the original'
def npn(s,r,v,x,y): return s.place('Device:Q_NPN_EBC',r,v,x,y,rp=(x+4,y-1,'left'),vp=(x+4,y+1,'left'))
def pnp(s,r,v,x,y): return s.place('Device:Q_PNP_EBC',r,v,x,y,mirror='x',rp=(x+4,y-1,'left'),vp=(x+4,y+1,'left'))
def tools(s,b):
    n=lambda r:re.sub(r'\d+',lambda m:str(int(m[0])+b),r); U=lambda k:(lambda r,v,p,q,**kw:s.two(k,n(r),v,p,q,**kw))
    return [n]+[U(k) for k in('R','C','CP','D','Z','LAMP')]+[s.w,lambda t,x,y,a=0:s.glabel(t,x,y,a,'passive'),s.pwr]
P='buchla-280B'; OUT=sys.argv[1]; os.makedirs(OUT,exist_ok=True); rid=str(uuid.uuid5(NS,P)); sid={c:str(uuid.uuid5(NS,P+str(c))) for c in(1,2,3,4)}
CM=['Buchla drawing B2800B, 6/21/71','Scan via fluxmonkey.com (courtesy of Grant Richter)']; N='GNDPWR'
def channel(c):
    s=Sheet(P,f'/{rid}/{sid[c]}','"A3"',f'Buchla 280B Quad Envelope Generator: channel {c}',CM,'2026-12-24'); n,R,C,CP,D,Z,LA,W,G,V=tools(s,200*(c-1)); J=lambda k:f'J{k+3*(c-1)}'
    for t,x,y in(('A  INPUT AND MODE SWITCH',14,24),('B  ATTACK / DECAY MEMORY',98,24),('C  RATE CONTROLS',118,162),('D  INTEGRATOR AND PEAK LIMIT',190,24),('E  LAMP',290,20),('F  END PULSE',254,118),('G  IC SUPPLIES',204,152)): s.text(t,x,y,1.7,True)
    s.jack(J(1),'PULSE IN',20,72); W((20,72),(32,72)); s.place('Switch:SW_SPDT',n('S1'),'TRANSIENT / SUSTAINED',36,70,mirror='y',rp=(38,63,'c'),vp=(38,65,'c')); W((40,70),(50,70)); R('R1','100k',(48,70),(48,84)); W((48,84),(48,98)); R('R2','100k',(48,98),(48,112)); V(N,48,112); W((48,96),(110,96))
    D('D2','1N457',(64,70),(50,70)); W((64,70),(66,70)); C('C1','910pF',(66,70),(80,70)); R('R3','100k',(64,70),(64,84)); V(N,64,84); W((24,72),(24,124),(84,124),(84,70)); W((80,70),(90,70)); R('R4','100k',(90,70),(90,84)); V(N,90,84)
    W((32,68),(32,56),(50,56)); D('D1','1N457',(64,56),(50,56)); W((64,56),(98,56)); G('+15F',98,34,90); R('R5','10M',(98,34),(98,48)); W((98,48),(98,60)); C('C2','.01uF',(98,60),(98,72)); V(N,98,72)
    s.op(A,n('IC1'),'741',116,94,inv=False,unit=1); W((110,92),(106,92),(106,100)); R('R6','10k',(106,100),(106,114)); V(N,106,114); W((106,92),(106,50)); R('R7','470k',(106,78),(126,78)); W((126,78),(126,94)); W((122,94),(126,94)); R('R9','100k',(106,50),(140,50)); W((140,50),(160,50)); R('R8','1k',(126,78),(140,78)); D('D3','1N457',(140,78),(140,92)); W((140,92),(140,123)); D('D4','1N457',(156,78),(142,78)); W((140,78),(142,78)); W((156,78),(160,78))
    R('R10','2.2k',(160,50),(160,64)); W((160,64),(160,123)); W((160,50),(176,50)); s.place('Device:Q_PNP_EBC',n('Q1'),'2N4248',180,48,rot=90,mirror='x',rp=(188,45,'c'),vp=(188,47,'c')); G('+15F',180,26,90); R('R19','2.2k',(180,26),(180,40)); W((180,40),(180,44)); W((184,50),(232,50))
    s.pot(n('R11'),'10k DECAY',140,126,'R'); W((143,126),(148,126)); W((148,114),(148,128)); R('R12','1k',(148,128),(148,142)); W((140,129),(140,142),(184,142)); Z('D5','1N5228B',(148,102),(148,114),left=True); W((148,100),(148,102)); W((148,114),(154,114)); R('R101','220k',(154,102),(154,114),note=UN); W((154,102),(154,100))
    s.pot(n('R13'),'10k ATTACK',160,126,'R'); W((160,129),(160,142)); W((163,126),(170,126)); W((170,114),(170,128)); R('R14','1.5k',(170,128),(170,142)); Z('D6','1N5228B',(170,114),(170,102),left=True); W((170,102),(170,100)); W((170,114),(178,114)); R('R16','220k',(178,102),(178,114)); W((178,102),(178,100)); R('R15','68',(184,142),(184,156)); V(N,184,156)
    W((148,100),(200,100),(200,60)); s.op(A,n('IC2'),'741',216,76,inv=True,unit=1); W((200,74),(210,74)); W((210,78),(206,78),(206,84)); R('R17','10k',(206,84),(206,98)); V(N,206,98); CP('C3','.47uF',(232,60),(200,60)); W((222,76),(232,76)); W((232,84),(232,40)); D('D7','1N457',(232,84),(232,96)); W((232,96),(232,130)); s.jack(J(2),'C.V. OUT',232,130,'B'); W((232,98),(222,98)); R('R18','100k',(222,98),(222,112)); V(N,222,112)
    W((232,76),(250,76)); s.op(A,n('IC3'),'741',256,78,inv=True,unit=1); W((250,80),(246,80)); W((246,64),(246,88)); R('R20','10k',(246,88),(246,102)); V(N,246,102); R('R102','1M',(246,64),(266,64),note=UN); W((266,64),(266,78)); W((262,78),(266,78)); C('C4','.01uF',(266,78),(280,78)); W((280,78),(302,78)); R('R21','100k',(284,78),(284,92)); V(N,284,92); R('R22','100k',(294,78),(294,92)); G('-15F',294,92,270); D('D8','1N457',(302,78),(302,92)); W((302,92),(302,130)); s.jack(J(3),'PULSE OUT',302,130,'B')
    W((232,40),(250,40)); npn(s,n('Q2'),'2N3565',254,40); V('+24V',256,18); R('R25','10k',(256,18),(256,32)); W((256,32),(256,36)); W((256,34),(266,34)); pnp(s,n('Q3'),'2N4248',270,34); W((272,30),(272,18)); V('+24V',272,18); W((272,38),(272,40)); R('R24','4.7k',(272,40),(272,50)); W((272,50),(272,54)); W((256,44),(256,52),(272,52)); R('R23','5.6k',(272,54),(272,66)); V(N,272,66); W((272,40),(288,40)); LA('LA1','LAMP',(288,40),(288,54),note=UN); V(N,288,54)
    for i in range(3):
        p=s.place(A,n(f'IC{i+1}'),'741',212+24*i,174,unit=2,rp=(214+24*i,173,'left'),vp=(214+24*i,175,'left')); V('+24V',*p['7']) if i==1 else G('+15F',*p['7'],90); G('-3' if i==1 else '-15F',*p['4'],270)
    s.write(f'{OUT}/channel_{c}.kicad_sch')
for c in sid: channel(c)
s=Sheet(P,'/'+rid,'"A4"','Buchla 280B Quad Envelope Generator',CM,'2026-12-24'); s.uuid=rid; s.text('FOUR IDENTICAL CHANNELS',16,18,2,True); n,R,C,CP,D,Z,LA,W,G,V=tools(s,0)
for c in sid: s.subsheet(f'Channel {c}',f'channel_{c}.kicad_sch',16+52*(c-1),26,44,18,sid[c],c+1)
s.text('SUPPLY FILTERS (once per module)',16,58,1.7,True)
V('+15V',20,68); R('R103','2.2',(20,68),(34,68),note=UN); W((34,68),(62,68)); CP('C101','15uF 20V',(40,68),(40,80),note=UN); V('GND',40,80); G('+15F',62,68)
V('-15V',90,68); R('R104','2.2',(90,68),(104,68),note=UN); W((104,68),(180,68)); CP('C102','15uF 20V',(110,80),(110,68),note=UN); V('GND',110,80); G('-15F',180,68); Z('D102','1N5240',(150,68),(150,80),note=UN); W((150,80),(150,86)); W((150,84),(166,84)); G('-3',166,84); C('C103','.01uF',(150,86),(150,98),note=UN); V(N,150,98)
s.text('''NOTES
Channel 1 keeps the original numbers. Channels 2, 3 and 4 add 200, 400 and 600.
R101 to R104, C101 to C103, D102, J and LA are not numbered on the original.
D102 reads 5240 (10 V), which gives -5 V, but the drawing marks the line -3. A 1N5242 (12 V) would give -3 V. Either works.
"15/20" at C101 and C102 is taken as 15 uF, 20 V. R11 is read as 10K; the first digit is smudged.
GNDPWR is the circled "N" (noisy 0 V). C101 and C102 go to a circled letter that looks like "Q" (quiet 0 V), drawn as GND.
Which switch position is which, and the IC pin numbers, are inferred.''',16,106,1.6)
s.write(f'{OUT}/{P}.kicad_sch'); project(OUT,P,'',[[rid,""]]+[[sid[c],f"Channel {c}"] for c in sid])
