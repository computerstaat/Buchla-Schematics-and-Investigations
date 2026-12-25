import sys,os; H=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[os.environ.get('KISCH',H),H]
from cells import *
P='buchla-227'; OUT=sys.argv[1]; os.makedirs(OUT,exist_ok=True); rid=str(uuid.uuid5(NS,P)); TALL='"User" 420 380'
SH=[('Board 1: X and Y from the assign knob','b1a'),('Board 1: multiplier, corners C and D','b1b'),('Board 1: corners A and B','b1c'),('Board 1: sound path','b1d'),('Board 2: program 1','b2a'),('Board 2: second program, monitor switches','b2b'),('Board 2: reverb return','b2c'),('Board 2: monitor on and off, supplies','b2d'),('Board 4: program buffer','b4a'),('Board 4: level, monitor switches','b4b'),('Board 5: monitor buffer','b5a'),('Board 5: outputs, meters, level','b5b'),('Board 6: headphones and reverb','b6'),('Panel: one mono channel','pa'),('Panel: quad programs','pb'),('Panel: levels, headphones, meters','pc'),('Edge connectors, boards 1 and 2','e1'),('Edge connectors, boards 4 to 6','e2'),('Jacks','e3')]
sid={f:str(uuid.uuid5(NS,P+f)) for _,f in SH}
unsure({
 'R152':'33k, 37k or 47k, hard to read. The same place on board 2 has 33k',
 'R154':'33k, 39k or 83k, hard to read. 33k gives a gain of 2',
 'R155':'33k or 3.3k, there may be a point between the digits. 33k gives a gain of 2, 3.3k a gain of 11',
 'R120 R176 R119':'267k is hard to read in this row. A note beside it says: 200k 1% for 500 series 10 V systems',
 'R168':'150k, hard to read. 150k is what the curves on the drawing need','R169':'68k or 62k, hard to read',
 'R128':'3.3k or 3.9k, hard to read. 3.3k fits the 5 V written beside it',
 'R149':'the drawing has two parts called R47. This is the 330 ohm one, and R49 is the missing number',
 'R191':'the drawing has two parts called R75. This is the 10k one of the unused amplifier',
 'D101 D102 D103 D104':'no type on the drawing. Boards 2 and 5 use 1N457',
 'Q101 Q102 Q103 Q104':'the drawing says: matched Idss groups, FE5246. Any N-channel JFET of about 4 mA will do, the four must match',
 'VT101 VT102 VT103 VT104 VT105 VT106 VT201 VT202 VT203 VT204 VT401 VT402 VT403 VT404 VT501 VT502 VT503 VT504':'only "Vactec" on the drawing, no type number. Except for VT101 and VT102 the photoresistor has a tap in the middle',
 'R291 R292 R293 R294':'the drawing uses R35 to R38 twice. These are the ones of the 6 V divider. R291 looks like 3.3k or 3.9k',
 'R295':'reads R49, but R49 is also the 680k resistor',
 'R244 R238 R428 R540':'3.3k or 33k, hard to read. 3.3k gives a sensible lamp current',
 'R435':'the far end is only a dot on the drawing. I connected it to 0 V',
 'C401 C402 C403 C404 C405 C406 C407 C408':'the drawing shows 470 pF and 220 pF, but the parts list on the same sheet says 100 pF for C1 to C9',
 'R529 R531 R533 R535':'not readable. 18k is worked out from the note that 150k to ground gives 1 dB more',
 'R542':'value not readable. 10k is my guess',
 'R546':'a note beside it says: change to 22k',
 'IC505':'741 is struck out and LM341 is written instead. An LM341 is a voltage regulator, so that must be a slip. Drawn as a 741',
 'R517 R520 R523 R526':'12k on the drawing. A note says: fit 15k and trim for equal outputs',
 'R502 R505 R508 R511':'the old value is struck out, 20k 1% is written above',
 'R608':'1.5M on this drawing, 1.5k at the same place in the 208. 470 pF beside it only makes sense with 1.5M',
 'C616':'470 pF, the part number is not readable','C612':'drawn, but a note on the same sheet says there is no C12','C617':'the part number is hard to read',
 'IC603 IC604 IC602':'the drawing numbers the minus input 3 or 6. On the LM380 it is pin 6',
 'C701':'no readable value. 1 uF as on the quad inputs','R701':'no readable value. 50k as on the quad inputs','R712 R741 R742 R743 R803':'no value on the drawing. 1k as R36 on board 4',
 'J12 J14 J15':'the motherboard drawing joins the four monitor lines in a different order at board 2 than at boards 4 and 5. I connected A to A, B to B and so on',
 'J711 J712 J713 J714':'the drawing names these PROG 1A, 2A, 3A, 4A, but the second group 2A to 2D. I take the first group as 1A to 1D',
 'R744 R745 R801 R802':'no value on the drawing. 20k as the assign knob',
 'C801 C802':'1200 uF, the voltage beside it is hard to read','SW802':'the note at this switch is hard to read. I take it as the second half of the microphone switch, with a lamp',
 'SW803 SW804':'drawn as two poles, each with two contacts. I take it as front, all, rear','M801 M802 M803 M804':'no type on the drawing'})
DR={1:'B2270-1, 12-17-73',2:'B2270-2, 12-17-73',4:'B2270-4, 12-29-73',5:'B2270-5, 1-12-74',6:'B2270-6, 5/17/74','':'B2270-7 and B2270-8, 5/17/74'}
def new(f,b,**k):
    global s,p,A,T,W,J,X,V,U; s=Sheet(P,f'/{rid}/{sid[f]}',TALL,'Buchla 227: '+dict((b_,a) for a,b_ in SH)[f],[f'Buchla drawing {DR[b]}','Scan via fluxmonkey.com'],'2026-12-25')
    p=Page(s,b,**k); A=p.amp; T=p.strip; W=p.sw; J=p.bjt; X=p.supply; V=p.vt; U=p.vtt
def end(f): s.write(f'{OUT}/{f}.kicad_sch')
A4=lambda r,a='+15':(r,'Buchla200:RC4136','RC4136',5,{'11':a,'7':'-15'}); CM=lambda r:(r,'4xxx:4016','MC14016',5,{'14':'.+6V','7':'.-6V'}); U7=lambda r,a:(r,'Buchla200:uA741','uA741',2,{'7':a,'4':'-15'})
def six(a,b,c,d): T('+6 V AND -6 V FOR THE SWITCHES','+15',f'R{a} 3.3k','@.+6V',f'R{b} 2.2k','=0'); T('','-15',f'R{d} 3.3k','@.-6V',f'R{c} 2.2k','=0')
def enable(cap,net,a,b,c,out,v='+15'): T(cap,net,[f'R{a} 680k|{v}'],f'R{b} 91k',[f'R{c} 330k|-15'],out)
# ================= board 1
new('b1a',1)
A('P: FALLS FROM +10 V ON','A','IC1',3,'D2 1N457>|.P',m=['R2 100k 1%|ASSIGN','R3 200k 1%|.P','R68 150k 1%|-15'],pl=['R1 22k|0'],fb=['C1 100pF','D1 1N457<']); T('','ASSIGN','R69 68k','=+15')
A('MINUS X','A','IC1',4,'D4 1N457>|.NEG X',m=['.X SUM','R5 200k 1%|.P','R6 100k 1%|ASSIGN','R7 200k 1%|.NEG X','R74 10M|-15'],pl=['R4 22k|0'],fb=['C2 100pF','D3 1N457<'])
A('MINUS Y','A','IC1',1,'.NEG Y',m=['.Y SUM','R8 100k 1%|.P','R9 100k 1%|ASSIGN','R10 200k 1%|.NEG X','R75 4.7M|-15'],pl=['R18 22k|0'],fb=['R11 200k 1%','C3 100pF'])
A('KNOB AT ZERO: OUTSIDE X AND Y','A','IC1',2,'R15 330k|.OUTSIDE',m=['ASSIGN'],pl=['R12 1M|+15','R13 10k|0']); T('','.OUTSIDE','R14 330k','=0')
T('SHIFT BY 10 V, FROM THE KNOB ONLY','-15','R16 200k 1%','@.SHIFT','R17 100k 1%','.X SUM'); W('REMOVES THE SHIFT','IC4',1,'.SHIFT','0','.OUTSIDE')
T('OUTSIDE X','X IN','R19 267k 1%',['R21 47k|0'],'.X OUTSIDE'); W('','IC4',3,'.X OUTSIDE','.X SUM','.OUTSIDE')
T('OUTSIDE Y','Y IN','R76 267k 1%',['R22 47k|0'],'.Y OUTSIDE'); T('TAKES X OUT OF THE Y SUM','X IN','R20 267k 1%','.Y OUTSIDE'); W('','IC4',4,'.Y OUTSIDE','.Y SUM','.OUTSIDE'); end('b1a')
new('b1b',1)
A('MULTIPLIER: LAMP FOLLOWS Y','A','IC2',1,'.LAMP DRIVE',m=['.MUL IN','R24 2.2k|.TRIM'],pl=['R25 4.7k|0']); p.pot('X TIMES Y','R23','5k trim','.TRIM','.NEG Y','x')
V('SENSES THE LIGHT','VT1','.LAMP DRIVE','.LAMP MID','+15','.MUL IN'); V('MULTIPLIES X','VT2','.LAMP MID','R26 1k|N','.NEG X','.C SUM')
def corner(n,ic,u,m,plus,c,r,rn,led,vt,tap,o,q,jr,hr):
    A(f'CORNER {n}','A',ic,u,f'.LED {n}',m=[f'.{n} SUM']+m,pl=[f'{plus} 4.7k|0'],fb=[c+' 100pF',r]); U('','VT%d'%vt,f'.LED {n}',f'.HALF {n}','TONE OUT',tap+' 33k|0',f'{o} 6.8k|PROG BUS {n}')
    J('LAMP CURRENT',q,'FE5246',['N'],[f'.HALF {n}',f'{jr} 330|N'],['N']); T('PANEL LAMP',f'.LED {n}',f'{led} 1k',f'LAMP {n}')
corner('C','IC3',1,['R28 3.3k|.HALF C'],'R27','C6','R70 47k','','R57',3,'R30','R77','Q1','R29','')
corner('D','IC3',2,['R31 30k|.HALF C','R32 68k|.NEG X','R33 39k|.HALF D'],'R34','C7','R71 220k','','R58',4,'R36','R78','Q2','R35','')
end('b1b')
new('b1c',1)
corner('B','IC3',4,['R37 30k|.HALF C','R38 68k|.NEG Y','R39 39k|.HALF B'],'R40','C8','R72 220k','','R59',5,'R42','R79','Q3','R41','')
corner('A','IC3',3,['R43 100k 1%|-15','R44 30k|.HALF B','R45 30k|.HALF D','R46 27k|.HALF C','R47 39k|.HALF A'],'R48','C9','R73 150k','','R60',6,'R50','R80','Q4','R49','')
end('b1c'); new('b1d',1)
A('INPUT AMPLIFIER','A','IC2',3,'TONE DRIVE',m=['R55 33k|0'],pl=['R53 33k|MONO LEVEL'],fb=['R54 33k','C4 47pF']); A('TONE AMPLIFIER','A','IC2',2,'TONE OUT',m=['TONE SUM'],pl=['R56 4.7k|0'],fb=['C5 10pF'])
T('MONITOR','MONO HOT','R52 33k',['R51 4.7k|0'],'.MON'); W('','IC4',2,'.MON','MONO MON BUS','.MON ON'); enable('','MONO MON ENABLE',61,62,63,'.MON ON')
A('NOT USED','A','IC2',4,'.SPARE',pl=['R81 10k|0'],fb=['R91 10k']); six(64,65,66,67); X('SUPPLIES',[A4('IC1'),A4('IC2'),A4('IC3'),CM('IC4')]); end('b1d')
# ================= board 2
new('b2a',2); CH='ABCD'; UN={'A':1,'B':2,'C':3,'D':4}
for i,c in enumerate(CH):
    A(f'SUM {c}','A','IC1',i+1,f'R{4+5*i} 3.3k|PROG BUS {c}',m=[f'QUAD SUM {c}'],pl=[f'R{5+5*i} 4.7k|0'],fb=[f'R{3+5*i} 39k',f'C{i+1} 100pF'])
for i,c in enumerate(CH):
    T(f'MONITOR, PROGRAM 1{c}',f'QUAD 1{c} HOT',f'R{2+5*i} 33k',[f'R{1+5*i} 4.7k|0'],f'.M1{c}'); W('','IC2',(1,2,3,4)[i],f'.M1{c}',f'MON BUS {c}','.TAPE 1 ON')
end('b2a'); new('b2b',2)
for i,(c,u) in enumerate(zip(CH,(2,3,4,1))):
    T(f'MONITOR, PROGRAM 2{c}',f'QUAD 2{c} HOT',f'R{22+2*i} 33k',[f'R{21+2*i} 4.7k|0'],f'.M2{c}'); W('','IC3',u,f'.M2{c}',f'MON BUS {c}','.TAPE 2 ON')
for i,(c,u,a,b) in enumerate((('A',2,53,52),('B',3,55,54),('C',4,57,56),('D',1,58,59))):
    T(f'MONITOR, REVERB {c}',f'REVERB {c}',f'R{a} 33k',[f'R{b} 4.7k|0'],f'.MR{c}'); W('','IC5',u,f'.MR{c}',f'MON BUS {c}','.REVERB ON')
end('b2b'); new('b2c',2)
A('REAR LEVEL','A','IC4',3,'.REAR DRIVE',m=['.REAR'],pl=['R39 33k|REVERB REAR','R38 3.3k|0','R37 4.7M|-15'],fb=['C7 100pF','D2 1N457>']); T('LAMP CURRENT','.REAR','R36 330','=N'); T('','.REAR','R35 68','D1 1N457>','=N')
A('FRONT LEVEL','A','IC4',2,'.FRONT DRIVE',m=['.FRONT'],pl=['R42 33k|REVERB FRONT','R44 3.3k|0','R43 4.7M|-15'],fb=['C8 100pF','D4 1N457>']); T('LAMP CURRENT','.FRONT','R41 330','=N'); T('','.FRONT','R40 68','D3 1N457>','=N')
for c,v,a,k,r in(('A',1,'.REAR DRIVE','.REAR MID',45),('D',4,'.REAR MID','.REAR',48),('C',3,'.FRONT DRIVE','.FRONT MID',47),('B',2,'.FRONT MID','.FRONT',46)): U(f'REVERB {c}',f'VT{v}',a,k,f'PROG BUS {c}',f'R{r} 6.8k|0',f'REVERB {c}')
end('b2c'); new('b2d',2)
enable('TAPE 1 MONITOR','TAPE 1 ENABLE',31,30,29,'.TAPE 1 ON'); enable('TAPE 2 MONITOR','TAPE 2 ENABLE',34,33,32,'.TAPE 2 ON'); enable('REVERB MONITOR','REVERB ENABLE',49,50,51,'.REVERB ON')
A('NOT USED','A','IC4',1,'.SPARE 1',pl=['R60 10k|0'],fb=['R95 10k','C5 100pF']); A('','A','IC4',4,'.SPARE 2',pl=['R61 10k|0'],fb=['R62 10k','C6 100pF'])
six(91,92,93,94); X('SUPPLIES',[A4('IC1'),A4('IC4','+12'),CM('IC2'),CM('IC3'),CM('IC5')]); end('b2d')
# ================= board 4
new('b4a',4)
for i,(c,u) in enumerate(zip(CH,(1,2,4,3))): A(f'SUM {c}','A','IC1',u,f'.S{c}',m=[f'PROG BUS {c}'],pl=[f'R{2+2*i} 4.7k|0'],fb=[f'R{1+2*i} 6.8k',f'C{1+i} 470pF'])
for i,(c,a,k) in enumerate((('A','.DRIVE','.L1'),('B','.L1','.L2'),('C','.L2','.L3'),('D','.L3','.LEVEL'))): U(f'LEVEL {c}',f'VT{i+1}',a,k,f'.S{c}',f'R{9+i} 6.8k|0',f'.G{c}')
for i,(c,u) in enumerate(zip(CH,(1,3,4,2))): A(f'OUTPUT {c}','A','IC2',u,f'R{15+3*i} 220|PROG OUT {c}',m=[f'.G{c}',f'R{13+3*i} 12k|PROG OUT {c}'],pl=[f'R{14+3*i} 4.7k|0'],fb=[f'C{5+i} 220pF'])
end('b4a'); new('b4b',4)
A('PROGRAM LEVEL','7','IC4',1,'.DRIVE',m=['.LEVEL'],pl=['R27 33k|PROGRAM LEVEL','R28 3.3k|0','R29 4.7M|-15'],fb=['D2 1N457>','C9 100pF']); T('LAMP CURRENT','.LEVEL','R25 330','=N'); T('','.LEVEL','R26 68','D1 1N457>','=N')
J('IS ANY OTHER MONITOR ON?','Q1','2N4248',['SOLO BUS','R34 2.2k|+12'],['.NONE','R35 47k|0'],['+12'],pnp=True); J('MONITOR THE PROGRAM IF NOT','Q2','2N4248',['.NONE'],['.PROG MON'],['+12'],pnp=True); T('','.PROG MON','R36 1k','PROG MON LAMP')
enable('','.PROG MON',37,38,39,'.PROG ON','+12')
for i,(c,u) in enumerate(zip(CH,(4,2,1,3))): T(f'MONITOR, PROGRAM {c}',f'PROG OUT {c}',f'R{40+2*i} 39k',[f'R{41+2*i} 4.7k|0'],f'.M{c}'); W('','IC3',u,f'.M{c}',f'MON BUS {c}','.PROG ON')
six(30,31,32,33); X('SUPPLIES',[A4('IC1'),A4('IC2'),CM('IC3'),U7('IC4','+12')]); end('b4b')
# ================= board 5
new('b5a',5)
A('MONO SOUNDS AND MICROPHONE','7','IC5',1,'.MONO',m=['R44 10k|MONO MON BUS'],pl=['R45 10k|0'],fb=['C14 47pF']); T('','.MONO','R46 33k','MONO MON BUS'); T('MICROPHONE','MIC',['R42 10k|0'],'R43 680','MONO MON BUS')
for i,(c,u) in enumerate(zip(CH,(4,3,2,1))): A(f'SUM {c}','A','IC1',u,f'.S{c}',m=[f'MON BUS {c}',f'R{1+3*i} 33k|.MONO'],pl=[f'R{3+3*i} 10k|0'],fb=[f'R{2+3*i} 20k 1%',f'C{1+i} 47pF'])
for i,(c,a,k) in enumerate((('A','.DRIVE','.L1'),('B','.L1','.L2'),('C','.L2','.L3'),('D','.L3','.LEVEL'))): U(f'LEVEL {c}',f'VT{i+1}',a,k,f'.S{c}',f'R{13+i} 6.8k|0',f'.G{c}')
end('b5a'); new('b5b',5)
for i,(c,u) in enumerate(zip(CH,(2,3,4,1))): A(f'OUTPUT {c}','A','IC2',u,f'MONITOR OUT {c}',m=[f'.G{c}'],pl=[f'R{18+3*i} 4.7k|0'],fb=[f'R{17+3*i} 12k',f'C{5+i} 100pF'],rout=f'R{19+3*i} 220')
for i,(c,u) in enumerate(zip(CH,(2,3,1,4))): A(f'METER {c}','A','IC3',u,f'METER {c}',pl=[f'.S{c}'],fb=[f'R{29+2*i} 18k',f'C{9+i} 100pF'])
A('MONITOR LEVEL','7','IC4',1,'.DRIVE',m=['.LEVEL'],pl=['R39 33k|MONITOR LEVEL','R40 3.3k|0','R41 4.7M|-15'],fb=['D1 1N457>','C13 100pF']); T('LAMP CURRENT','.LEVEL','R37 330','=N'); T('','.LEVEL','R38 68','D2 1N457>','=N')
X('SUPPLIES',[A4('IC1'),A4('IC2'),A4('IC3'),U7('IC4','+12'),U7('IC5','+15')]); end('b5b')
# ================= board 6
new('b6',6)
for n,(c,ic,r,l,ci,cb) in enumerate((('A','IC3',17,1,9,10),('B','IC4',23,2,6,7))):
    T(f'HEADPHONES {c}',f'HEADSET IN {c}',f'R{r} 1k',[f'R{r+1} 6.8k|0'],f'.IN {c}'); A('','P',ic,1,f'.OUT {c}',m=[f'.IN {c}'],pl=[f'R{r+3} 6.8k|0',f'R{r+5} 200k|N'],fb=[f'R{r+2} 330k|C{ci} .01uF'],comp={'1':f'.BYP {c}'}); T('',f'.BYP {c}',f'R{r+4} 470',f'C{cb} 4.7uF+','=0'); T('',f'.OUT {c}',f'L{l} 2.2uH',f'HEADSET OUT {c}')
A('REVERB SUM','A','IC1',1,'REVERB SEND',m=['REVERB BUS'],pl=['R1 10k|0'],fb=['R2 33k','C13 100pF']); T('MORE TREBLE FOR THE SPRING','REVERB SEND','R3 100k','@.SPRING','R8 1.5M',['R4 6.8k|0'],'.SPRING IN'); T('','.SPRING','C16 470pF','.SPRING IN')
A('SPRING DRIVER','P','IC2',1,'C2 390uF-|SPRING DRIVE',m=['.SPRING IN'],pl=['R5 6.8k|0'],comp={'1':'.BYP S'}); T('','.BYP S','R6 470','C12 4.7uF+','=0')
A('SPRING PICK-UP','A','IC1',2,'SPRING OUT',m=['R16 10k|C3 4.7uF-|0'],pl=['SPRING PICKUP'],fb=['R15 470k','C17 100pF'])
A('NOT USED','A','IC1',3,'.SPARE 1',pl=['R7 10k|0'],fb=['R10 10k','C5 100pF']); A('','A','IC1',4,'.SPARE 2',pl=['R11 10k|0'],fb=['R14 10k','C4 100pF'])
X('SUPPLIES',[A4('IC1')]+[(f'IC{i}','Buchla200:LM380','LM380',2,{'14':'+12','3':'N'}) for i in(2,3,4)]); end('b6')
# ================= panel
def spst(cap,ref,a,b): X_,Y=p.room(16,cap); Q=s.place('Switch:SW_SPST',ref,'on/off',X_+44,Y+6,rp=(X_+44,Y+3,'c'),vp=(X_+44,Y+9,'c')); p.item(a,*Q['1'],'L'); p.item(b,*Q['2'],'R')
def pick(cap,ref,val,arm,a,b,c):
    X_,Y=p.room(26,cap); y=Y+10; x=X_+46; Q=s.place('Switch:SW_SP3T',ref,val,x,y,rp=(x,y-6,'c'),vp=(x,y+6,'c')); p.item(arm,*Q['3'],'L')
    for q,t in zip(sorted((Q['1'],Q['2'],Q['4']),key=lambda q:q[1]),(a,b,c)):
        if t=='x': s.nc(q)
        else: p.item(t,*q,'R')
new('pa','')
T('SOUND IN','MONO IN','C701 1uF-','MONO HOT'); p.pot('LEVEL','R701','50k','MONO HOT','MONO LEVEL','0'); p.pot('ASSIGN: WHERE THE SOUND IS','R702','20k','+15','ASSIGN','0'); p.pot('TO THE REVERB','R703','100k','TONE DRIVE','R704 33k|REVERB BUS','0')
p.pot('BASS','R707','100k','BASS LEFT','BASS WIPER','BASS RIGHT'); T('','TONE DRIVE','R705 22k','BASS LEFT'); T('','TONE OUT','R706 22k','BASS RIGHT'); T('','BASS LEFT','C702 .05uF','BASS WIPER'); T('','BASS WIPER','C703 .05uF','BASS RIGHT'); T('','BASS WIPER','R708 22k','TONE SUM')
p.pot('TREBLE','R711','100k','R709 12k|TONE DRIVE','C704 .0022uF|TONE SUM','R710 12k|TONE OUT')
for i,c in enumerate('ABCD'): T('CORNER LAMPS' if not i else '',f'LAMP {c}',f'LED{701+i} red>','=N')
spst('MONITOR THIS CHANNEL','SW701','SOLO BUS','MONO MON ENABLE'); T('','MONO MON ENABLE','R712 1k','LED705 red>','=N')
s.text('The module has four of these channels.\nOne is drawn here.',14+104*2+6,p.y[2]+10 if p.c==2 else 40,1.6,True); end('pa')
new('pb','')
for j in(1,2):
    for i,c in enumerate(CH): n=8*0+4*(j-1)+i; T(f'PROGRAM {j}{c}',f'QUAD {j}{c} IN',f'C{711+n} 1uF-',f'QUAD {j}{c} HOT'); p.pot('',f'R{721+n}','50k',f'QUAD {j}{c} HOT',f'R{731+n} 68k|QUAD SUM {c}','0')
for i,(a,c) in enumerate((('PROGRAM 1','TAPE 1 ENABLE'),('PROGRAM 2','TAPE 2 ENABLE'),('REVERB','REVERB ENABLE'))): spst(f'MONITOR {a}',f'SW{702+i}','SOLO BUS',c); T('',c,f'R{741+i} 1k',f'LED{706+i} red>','=N')
p.pot('REVERB, FRONT','R744','20k','+15','REVERB FRONT','0'); p.pot('REVERB, REAR','R745','20k','+15','REVERB REAR','0'); end('pb')
new('pc','')
p.pot('PROGRAM LEVEL','R801','20k','+15','PROGRAM LEVEL','0'); p.pot('MONITOR LEVEL','R802','20k','+15','MONITOR LEVEL','0')
for i,(c,h) in enumerate((('A','L'),('B','L'),('D','R'),('C','R'))): T(('HEADPHONE MIX, LEFT' if i==0 else 'HEADPHONE MIX, RIGHT' if i==2 else ''),f'MONITOR OUT {c}',f'R{811+2*i} 15k',f'@TAP {c}',f'R{812+2*i} 15k',f'MIX {h}')
pick('FRONT, ALL, REAR','SW803','3-way','0','TAP A','x','TAP B'); pick('(same switch)','SW804','3-way','0','TAP D','x','TAP C')
p.pot('HEADPHONES, LEFT','R819','10k lin','HEADSET IN A','MIX L','0'); p.pot('HEADPHONES, RIGHT','R820','10k lin','HEADSET IN B','MIX R','0')
T('','HEADSET OUT A','C801 1200uF+','HEADSET A'); T('','HEADSET OUT B','C802 1200uF+','HEADSET B')
spst('MICROPHONE','SW801','MIC JACK','MIC'); spst('(second half)','SW802','SOLO BUS','MIC LAMP'); T('','MIC LAMP','R803 1k','LED802 red>','=N'); T('PROGRAM IS MONITORED','PROG MON LAMP','LED801 red>','=N')
for i,c in enumerate(CH):
    X_,Y=p.room(13,'METERS' if not i else ''); Q=s.place('Connector_Generic:Conn_01x02',f'M{801+i}',f'VU meter {c}',X_+44,Y+4,rp=(X_+47,Y+3,'left'),vp=(X_+47,Y+6,'left')); p.net(f'METER {c}',*Q['1'],'L'); q=Q['2']; s.w(q,(q[0]-5,q[1])); p.net('0',q[0]-5,q[1],'D')
end('pc')
E1={1:(24,{1:'+15',2:'N',3:'-15',4:'+15',5:'0',6:'TONE SUM',7:'TONE OUT',8:'TONE DRIVE',9:'MONO MON BUS',10:'1.MON',11:'MONO LEVEL',12:'MONO MON ENABLE',14:'X IN',15:'Y IN',16:'ASSIGN',17:'PROG BUS C',18:'PROG BUS D',19:'PROG BUS A',20:'PROG BUS B',21:'LAMP D',22:'LAMP C',23:'LAMP B',24:'LAMP A'}),
2:(36,{1:'REVERB REAR',2:'+12',3:'N',6:'REVERB FRONT',7:'REVERB A',8:'REVERB D',9:'REVERB B',10:'REVERB C',11:'REVERB ENABLE',12:'QUAD 2D HOT',13:'QUAD 2A HOT',14:'TAPE 2 ENABLE',15:'QUAD 2B HOT',16:'QUAD 2C HOT',17:'QUAD 1B HOT',18:'QUAD 1C HOT',19:'MON BUS C',20:'MON BUS B',21:'TAPE 1 ENABLE',22:'MON BUS D',23:'MON BUS A',24:'QUAD 1A HOT',25:'QUAD 1D HOT',26:'0',27:'+15',28:'-15',29:'PROG BUS C',30:'PROG BUS D',31:'PROG BUS B',32:'PROG BUS A',33:'QUAD SUM C',34:'QUAD SUM D',35:'QUAD SUM B',36:'QUAD SUM A'}),
4:(24,{1:'N',2:'PROGRAM LEVEL',3:'+12',4:'PROG MON LAMP',5:'SOLO BUS',6:'MON BUS A',7:'MON BUS D',8:'MON BUS C',9:'MON BUS B',11:'PROG OUT C',12:'PROG OUT B',13:'PROG OUT D',14:'PROG OUT A',18:'0',19:'+15',20:'-15',21:'PROG BUS D',22:'PROG BUS C',23:'PROG BUS B',24:'PROG BUS A'}),
5:(24,{1:'N',2:'+12',3:'MONITOR LEVEL',5:'METER B',6:'METER D',7:'METER A',8:'METER C',9:'MONITOR OUT B',10:'MONITOR OUT C',11:'MONITOR OUT A',12:'MONITOR OUT D',16:'0',17:'+15',18:'-15',19:'MON BUS A',20:'MON BUS B',21:'MON BUS C',22:'MON BUS D',23:'MIC',24:'MONO MON BUS'}),
6:(18,{1:'HEADSET OUT B',2:'HEADSET IN B',4:'HEADSET IN A',5:'SPRING DRIVE',6:'REVERB SEND',7:'HEADSET OUT A',11:'REVERB BUS',12:'SPRING OUT',13:'SPRING PICKUP',14:'+12',15:'N',16:'0',17:'+15',18:'-15'})}
def edges(f,bs):
    new(f,'')
    for b in bs: n,d=E1[b]; p.edge(f'BOARD {b}',f'J{10+b}',d,n)
    for i,(t,v) in enumerate((('GND','0'),('GNDPWR','N'),('+15V','+15'),('-15V','-15'),('+12V','+12'))): T('SUPPLY NAMES' if not i else '','SUPPLY '+t,'='+v)
    end(f)
edges('e1',(1,2)); edges('e2',(4,5,6))
new('e3','')
def jl(title,base,L):
    p.room(8,title); p.y[p.c]-=2
    for i,(n,t) in enumerate(L): X_,Y=p.room(6,''); q=s.place('Connector_Generic:Conn_01x01',f'J{base+i+1}',n,X_+44,Y+2,rp=(X_+47,Y+2,'left'),vp=(X_+57,Y+2,'left')); p.net(t,*q['1'],'L')
jl('MONO CHANNEL',700,[('sound in','MONO IN'),('X','X IN'),('Y','Y IN')])
jl('QUAD PROGRAMS IN',710,[(f'program {j}{c}',f'QUAD {j}{c} IN') for j in(1,2) for c in CH])
jl('REVERB RETURN, FROM OUTSIDE',720,[('pin B','REVERB A'),('pin 2','REVERB B'),('pin D','REVERB C'),('pin 4','REVERB D')])
jl('PROGRAM OUT',800,[('pin E','PROG OUT A'),('pin 5','PROG OUT B'),('pin H','PROG OUT C'),('pin 7','PROG OUT D')]); jl('MONITOR OUT',810,[('pin J','MONITOR OUT A'),('pin 8','MONITOR OUT B'),('pin L','MONITOR OUT C'),('pin 10','MONITOR OUT D')])
jl('HEADPHONES, MICROPHONE',820,[('left','HEADSET A'),('right','HEADSET B'),('microphone','MIC JACK')]); jl('REVERB TO THE INTERFACE CARD',830,[('send','REVERB SEND'),('from the spring','SPRING OUT')])
X_,Y=p.room(24,'REVERB SPRING')
for i,(j,v,a,b) in enumerate((('J841','drive coil','SPRING DRIVE','N'),('J842','pick-up','SPRING PICKUP','0'))):
    Q=s.place('Connector_Generic:Conn_01x02',j,v,X_+30+46*i,Y+8,rp=(X_+33+46*i,Y+7,'left'),vp=(X_+33+46*i,Y+10,'left')); p.net(a,*Q['1'],'L'); q=Q['2']; s.w(q,(q[0]-6,q[1])); s.w((q[0]-6,q[1]),(q[0]-6,q[1]+4)); p.net(b,q[0]-6,q[1]+4,'D')
end('e3')
s=Sheet(P,f'/{rid}',TALL,'Buchla 227 System Interface',['Buchla drawings B2270-1, -2, -4, -5, -6, -7, -8 (1973 and 1974)','Scan via fluxmonkey.com'],'2026-12-25'); s.uuid=rid
for i,(t,f) in enumerate(SH): s.subsheet(t,f+'.kicad_sch',20+102*(i%3),24+18*(i//3),88,9,sid[f],i+2)
s.text('The number in front is the board: R305 would be R5 on board 3. Names that start with a number and a dot, such as 1.NEG X, stay on that board.\nParts from 701 up are on the panel and the motherboard. Lines with the same name are connected. GND is 0 or Q on the drawings, the quiet ground. GNDPWR is N, the lamp ground.\nThe module has four mono channels: board 1 and its panel sheet are drawn once. There is no drawing of board 3 on the site.',20,160,1.6)
s.write(f'{OUT}/{P}.kicad_sch'); project(OUT,P,'Buchla 227',[[rid,'']]+[[sid[f],t] for t,f in SH])
