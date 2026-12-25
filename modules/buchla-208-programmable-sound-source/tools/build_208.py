import sys,os; H=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[os.environ.get('KISCH',H),H]
from cells import *
P='buchla-208'; OUT=sys.argv[1]; os.makedirs(OUT,exist_ok=True); rid=str(uuid.uuid5(NS,P)); TALL='"User" 420 380'
SH=[('1 Sequencer: inputs and steps','b1a'),('1 Sequencer: outputs','b1b'),('2 Random voltages','b2a'),('2 Keyboard interface, switches','b2b'),('3 Envelope generator','b3a'),('3 Envelope logic','b3b'),('3 Knob sum, 13.5 V supply','b3c'),('4 Pulser','b4a'),('4 Buffer, inverter, switches','b4b'),('5 Modulator','b5a'),('5 Modulator: mode','b5b'),('5 Modulator: switches','b5c'),('6 Mod oscillator: pitch','b6a'),('6 Mod oscillator: core','b6b'),('6 Mod oscillator: waves','b6c'),('7 Pitch inputs','b7a'),('7 Exponential converter','b7b'),('8 Sine and pulse shaping','b8a'),('8 Wave choice and output','b8b'),('9 Complex oscillator core','b9a'),('9 Timbre folder','b9b'),('9 Timbre folder: sums','b9c'),('10 Preamp, detector','b10a'),('10 Gate 1','b10b'),('11 Gate 2: input choice','b11a'),('11 Gate 2','b11b'),('12 Output amplifiers','b12'),('Panel: sequencer to pulser','pa'),('Panel: step switches, lamps','pd'),('Panel: oscillator and gate knobs','pb'),('Panel: switches, mixer, reverb','pc'),('Edge connectors 1 to 6','e1'),('Edge connectors 7 to 12','e2'),('Panel connectors','e3')]
sid={f:str(uuid.uuid5(NS,P+f)) for _,f in SH}; K=lambda p,*a:' '.join(f'{p}{i}' for x,y in a for i in range(x,y+1))
unsure({
 'SW2001':'in the middle position (4 steps) the current lies so close to the switching point that, in simulation, 3 steps can remain after switching from 3 to 4',
 'R921':'clearly 6.8k on the drawing, but then the sound is already folded with the timbre knob at zero (simulation). 68k would start with a clean sine. Try it if yours never sounds clean',
 'R785':'1.00 V/oct is written beside this trimmer. In simulation I get about 1.4 to 2.4 V per octave at a 120k input',
 'R906':'the drawing connects it to -15 V. Then the current for the oscillator can not flow. I used 0 V, as on board 6',
 'R745':'only the number is on the drawing, no symbol and no value. Drawn here as 0 ohms (a wire)',
 'R786':'100 ohms or 100k, hard to read. 100k makes sense as an offset trimmer',
 'R616':'62k or 82k, hard to read. 62k is the usual value for this chip','R1101 R1110 R1113':'the drawing leaves the top end open. I connected it to 0 V, so that the switch gets half the voltage',
 'R507':'the drawing gives two numbers, R7 and R10, to one shared resistor. Drawn once','R513 R531':'the drawing gives several numbers to one shared resistor (R13, 15, 24 and R31, 34, 41). Drawn once',
 'IC904':'the parts list has only one RC4136 on this board, but the drawing needs two',
 'C391':'the drawing has two parts called C11. This is the 910 pF one','R391':'the drawing has two parts called R41. This is the 10k one',
 'R691':'the drawing has two parts called R57. This is the 220 ohm one','R991':'the drawing has two parts called R17. This is the 68k one',
 'R658':'62k or 82k, at the edge of the scan, hard to read. 62k gives the .6 to 12.5 V range written beside it','C607':'470 pF, at the edge of the scan, hard to read',
 'R118':'as drawn, outputs 1A and 1B are fed through this 1M resistor','R846':'the drawing gives no number, R46 is the missing one',
 'R1206 C1212':'drawn, but a note on the same sheet says there is no R6 and no C12',
 'R2461 R2462':'50k on the output drawing, 10k on the panel drawing. I used 10k',
 'J4009':'the drawing gives the same number, S3-7, to two different points','J3004':'S2-4 or S3-4, hard to read',
 'IC106 IC107':'the set and reset pins are not on the drawing. They must be at 0 V',
 'IC604 IC704':'drawn as two transistors each. The supply pins of the AD811 are not on the drawing',
 'SW2006':'three positions: card only, both, panel only','R686':'39k or 33k, hard to read',
 'VT501 VT502 VT503 VT504 VT505 VT506 VT507 VT801 VT1001 VT1002 VT1101 VT1102':'no type number on the drawing, only "Vactrol" or "Vactec"',
 'R784 R684':'20k on one drawing, hard to read on the other'})
DR={1:'B2080-1A, 3-30-73',2:'B2080-2A, 3-28-73',3:'B2080-3A, 3-28-73',4:'B2080-4A, 6-5-73',5:'B2080-5A, 7-7-73',6:'B2080-6A, 7-7-73',7:'B2080-7A, 7-7-73',8:'B2080-8A, 7-7-73',9:'B2080-9A',10:'B2080-10A, 8-17-73',11:'B2080-11A, 8-10-73',12:'B2080-12A, 8-17-73','':'B2080-13 and B2080-14'}
def new(f,b,**k):
    global s,p,A,T,G,W,J,X; s=Sheet(P,f'/{rid}/{sid[f]}',TALL,'Buchla 208: '+dict((b_,a) for a,b_ in SH)[f],[f'Buchla drawing {DR[b]}','Scan via fluxmonkey.com'],'2026-12-25')
    p=Page(s,b,**k); A=p.amp; T=p.strip; G=p.gate; W=p.sw; J=p.bjt; X=p.supply
def end(f): s.write(f'{OUT}/{f}.kicad_sch')
A4=lambda r,a='+15',b='-15':(r,'Buchla200:RC4136','RC4136',5,{'11':a,'7':b}); N4=lambda r:(r,'Buchla200:LM3900','LM3900',5,{'14':'+15','7':'0'})
def CM(r,k,g='0',a='+15'): u={'4016':5,'4001':5,'4011':5,'4012':3,'4025':4,'4013':3}[k]; return (r,'4xxx:'+k,'MC1'+k,u,{'14':a,'7':g})
def ff(cap,ref,u,d,c,q,qn):
    X_,Y=p.room(32,cap); y=Y+13; x=X_+44; Q=s.place('4xxx:4013',p.ref(ref),'MC14013',x,y,unit=u,rp=(x+6,y-7,'left'),vp=(x+6,y+8,'left')); n={1:('5','3','1','2','6','4'),2:('9','11','13','12','8','10')}[u]
    p.item(d,*Q[n[0]],'L'); a=Q[n[1]]; s.w(a,(a[0]-2,a[1])); p.net(c,a[0]-2,a[1],'L'); p.item(q,*Q[n[2]],'R'); p.item(qn,*Q[n[3]],'R')
    for k in n[4:]: z=Q[k]; p.net('N',*z,'U' if z[1]<y else 'D')
# ================= board 1
new('b1a',1)
A('CLOCK PULSE IN','N','IC1',2,'.CLOCK',m=['R4 680k|+15','C4 470pF|N'],pl=['R3 1k|SEQ PULSE IN','R5 330k|.PULSE FB','C3 100pF|.PULSE FB'])
T('PULSE LENGTH','.PULSE FB','C2 470pF','.CLOCK'); T('SHORT DELAY','.CLOCK','R6 220k',['C1 100pF|N'],'.CLOCK LATE')
A('STEP PULSES','N','IC1',1,'.STEP SW',m=['R2 680k|+15'],pl=['R1 1k|STEP PULSES'])
A('STEP 4 ALLOWED?','N','IC1',4,'.N LOW',m=['R10 18k|STEPS','R17 470k|.N HIGH'],pl=['R11 680k|+15'])
p.inv('','IC9',5,'.N LOW','.N HIGH')
A('STEP 5 ALLOWED?','N','IC1',3,'.N3',m=['R7 15k|STEPS'],pl=['R9 100k|.N HIGH'])
T('STEP 3 ALLOWED IF 4 OR 5 IS','.N3','D1 1N457>',['R12 100k|N'],'.STAGE 3 ON'); T('','.N LOW','D2 1N457>','.STAGE 3 ON')
G('STEP PULSE GATE','4011','IC8',4,{'12':'.STEP SW','13':'.CLOCK LATE'},'.NOT PULSE','MC14011')
G('STAGE 1 IS ACTIVE WHEN NO OTHER IS','4012','IC5',1,{'2':'.Q1','3':'.Q2','5':'.Q3','4':'.Q4'},'.NOT S1','MC14012')
G('STEP 3 MAY FOLLOW STEP 2','4011','IC8',3,{'8':'.QN1','9':'.STAGE 3 ON'},'R14 1M|.D2','MC14011')
G('STEP 4 MAY FOLLOW STEP 3','4011','IC8',2,{'5':'.QN2','6':'.N LOW'},'R15 1M|.D3','MC14011')
G('STEP 5 MAY FOLLOW STEP 4','4011','IC8',1,{'1':'.QN3','2':'.N3'},'R16 1M|.D4','MC14011')
T('','.NOT S1','R18 1M','.D1')
for i,(ic,u) in enumerate((('IC6',2),('IC6',1),('IC7',2),('IC7',1)),1): ff(f'FLIP-FLOP {i}',ic,u,f'.D{i}','.CLOCK',f'.Q{i}',f'.QN{i}')
end('b1a')
new('b1b',1)
for k,(sig,ga,gb) in enumerate(((".NOT PULSE",('IC3',4,'13','12','SEQ PULSE'),('IC3',1,'1','2','SEQ PULSE B')),('.D1',('IC3',3,'8','9','SEQ 1A'),('IC3',2,'6','5','SEQ 1B')),('.Q1',('IC2',2,'5','6','SEQ 2A'),('IC4',4,'12','13','SEQ 2B')),('.Q2',('IC2',1,'2','1','SEQ 3A'),('IC4',3,'9','8','SEQ 3B')),('.Q3',('IC2',4,'12','13','SEQ 4A'),('IC4',1,'2','1','SEQ 4B')),('.Q4',('IC2',3,'8','9','SEQ 5A'),('IC4',2,'5','6','SEQ 5B')))):
    for g,e in((ga,'NOT EN A'),(gb,'NOT EN B')): G(('PULSES' if not k else f'STEP {k}')+(' TO THE PANEL' if g is ga else ' TO THE CARD'),'4001',g[0],g[1],{g[2]:sig,g[3]:e},g[4],'MC14001')
G('LAMP 1','4012','IC5',2,'.NOT S1','.S1','MC14012')
for i,(u,a) in enumerate(((6,'.S1'),(4,'.QN1'),(2,'.QN2'),(3,'.QN3'),(1,'.QN4')),1): p.inv(f'LAMP {i} DRIVER','IC9',u,a,f'SEQ LAMP {i}')
X('SUPPLIES',[N4('IC1')[:4]+({'14':'+15','7':'N'},)]+[CM(f'IC{i}',k,'N') for i,k in((2,'4001'),(3,'4001'),(4,'4001'),(5,'4012'),(6,'4013'),(7,'4013'),(8,'4011'))]+[('IC9','4xxx:4009','MC14009',7,{'16':'+15','1':'+5','8':'N'})]); s.text('A stage is active when its Q output is LOW. Stage 1 has no flip-flop:\nit is active when flip-flops 1 to 4 are all high.',222,250,1.4); end('b1b')
# ================= board 2
new('b2a',2)
A('CLOCK FROM THE PULSE INPUT','N','IC4',3,'R32 100k|.CLK GATE',m=['R26 680k|+15','C5 470pF|0'],pl=['R24 1k|RANDOM PULSE'])
W('CLOCK SWITCH','IC6',4,'+15','.CLOCK','.CLK GATE'); T('','.CLK GATE','C3 22pF',['R33 100k|N'],'.CLOCK')
for i,(u,d,c,r,qs,ns) in enumerate(((1,'7','9','6',('5','4','3','10'),('.S1','.S2','.S3','.S4')),(2,'15','1','14',('13','12','11','2'),('.S5','.S6','.S7','.S8')))):
    X_,Y=p.room(46,f'SHIFT REGISTER, STAGES {4*i+1} TO {4*i+4}'); x=X_+52; y=Y+22; Q=s.place('Buchla200:CD4015B','IC205','MC14015',x,y,unit=u,rp=(x-8,y-1,'left'),vp=(x-8,y+2,'left')); p.net(['.FEEDBACK','.S4'][i],*Q[d],'L'); p.net('.CLOCK',*Q[c],'L'); p.net('0',*Q[r],'R')
    for q,n in zip(qs,ns): z=Q[q]; p.net(n,*z,'D' if z[1]>y else 'U')
A('EXCLUSIVE OR OF STAGES 1 AND 7','N','IC4',2,'.SAME',m=['R17 2.2M|.S1','R18 2.2M|.S7'],pl=['R19 82k|.S1','R20 82k|.S7','R21 68k|-15'])
A('INVERTER, FEEDS THE REGISTER','N','IC4',1,'.FEEDBACK',m=['R22 1M|.SAME'],pl=['R23 2.2M|+15','R31 1M|.START'])
A('PUTS IN A FIRST 1 AT POWER-ON','N','IC4',4,'.START',m=['R28 2.2M|+15','R27 1M|.S4'],pl=['R29 1M|C1 .01uF|+15'],pfb=['R30 1M'])
A('RANDOM 1','N','IC3',4,'.RAN 1',fb=['R1 180k'],pl=['R10 680k|.S2','R11 330k|.S3','R8 680k|.RAN 4'])
A('RANDOM 2','N','IC3',3,'.RAN 2',fb=['R3 150k'],pl=['R9 330k|.S1','R12 680k|.S4','R2 680k|.RAN 1'])
A('RANDOM 3','N','IC3',1,'.RAN 3',fb=['R5 150k'],pl=['R13 680k|.S5','R16 330k|.S8','R4 680k|.RAN 2'])
A('RANDOM 4','N','IC3',2,'.RAN 4',fb=['R7 150k'],pl=['R14 330k|.S6','R15 680k|.S7','R6 680k|.RAN 3'])
end('b2a'); new('b2b',2)
for cap,ic,u,a,b,c in(('RANDOM 1 TO THE PANEL','IC1',4,'.RAN 1','RANDOM 1A','EN A'),('RANDOM 1 TO THE CARD','IC1',3,'.RAN 1','RANDOM 1B','EN B'),('RANDOM 2 TO THE PANEL','IC1',1,'.RAN 2','RANDOM 2A','EN A'),('RANDOM 2 TO THE CARD','IC1',2,'.RAN 2','RANDOM 2B','EN B'),('RANDOM 3','IC2',3,'.RAN 3','RANDOM 3A','EN A'),('RANDOM 4','IC2',4,'.RAN 4','RANDOM 4A','EN A'),('KEY PULSE TO THE PANEL','IC2',2,'KEY PULSE IN','KEY PULSE','EN A'),('KEY PULSE TO THE CARD','IC2',1,'KEY PULSE IN','KEY PULSE B','EN B'),('KEY PRESSURE TO THE PANEL','IC6',3,'PRESSURE IN','PRESSURE A','EN A'),('KEY PRESSURE TO THE CARD','IC6',2,'PRESSURE IN','PRESSURE B','EN B'),('KEY VOLTAGE TO THE CARD','IC6',1,'KEY VOLTS','KEY VOLTS B','EN B')): W(cap,ic,u,a,b,c)
T('BLOCKING','+15','C4 .01uF','=0'); X('SUPPLIES',[CM('IC1','4016'),CM('IC2','4016'),CM('IC6','4016'),N4('IC3'),N4('IC4'),('IC5','Buchla200:CD4015B','MC14015',3,{'16':'+15','8':'0'})]); end('b2b')
# ================= board 3
new('b3a',3)
A('INVERTER FOR THE FALLING SIDE','A','IC1',1,'.INVERTED',m=['.FALL IN'],pl=['R3 47k|0'],fb=['R2 75k 1%','C7 100pF']); T('','.INVERTED','R1 75k 1%','.RISE IN')
A('CONTROL AMPLIFIER','A','IC1',2,'R6 2.2k|.DRIVE',m=['.RISE IN'],pl=['R4 47k|0'],fb=['C1 100pF'])
T('LINEAR + EXPONENTIAL','.RISE IN','R5 28.7k 1%','@.LINEAR','R44 5.6k','.DRIVE'); T('SLOW TIMES','.LINEAR','R8 820k','.INT')
T('FAST TIMES','.DRIVE','D3 1N5228B>','R7 22','D4 1N5228B<','.INT')
A('INTEGRATOR','A','IC1',3,'.RAMP',m=['.INT'],pl=['R9 680k|0'],fb=['C2 .22uF'])
T('BIAS FOR THE LONGEST TIMES','.FALLING','R41 820k',['R40 1.5M|-15'],'R39 10M','R45 3.3M','.INT')
A('ABOVE 2 V?','N','IC4',1,'.ABOVE 2V',m=['R11 680k|+15'],pl=['R10 68k|.RAMP']); A('AT THE TOP?','N','IC4',2,'.TOP',m=['R14 120k|+15'],pl=['R12 68k|.RAMP'])
A('ENVELOPE OUTPUT, CLIPS AT THE TOP','A','IC1',4,'.ENVELOPE',m=['R16 68k|0'],pl=['R13 60.4k|.RAMP','R15 68k|+15'],fb=['R17 66k','C91 910pF'])
J('ENVELOPE LAMP','Q1','2N1711',['R19 6.8k|.ENVELOPE','R18 2.2k|N'],['ENV LAMP'],['R20 100|N'])
A('END OF THE ENVELOPE','N','IC4',3,'.ENDED',m=['R48 68k|+15','R47 62k|.RAMP'],pl=['R49 47k|0'],pfb=['R50 1.5M','C13 100pF']); T('END PULSE','.ENDED','C12 .01uF',['R51 1M|N','D1 1N457>|N'],'ENV PULSE OUT'); end('b3a')
new('b3b',3)
A('START PULSE IN','N','IC4',4,'.GATE IN',m=['R23 680k|+15'],pl=['R22 1k|ENV PULSE IN']); T('','.GATE IN','C3 .01uF',['R21 100k|0'],'.START')
G('LATCH','4001','IC6',1,{'1':'.RISING','2':'.START'},'.FALLING','MC14001'); G('LATCH','4001','IC6',4,{'12':'.FALLING','13':'.TOP'},'.RISING','MC14001')
G('NOT ABOVE 2 V','4025','IC5',2,'.ABOVE 2V','.BELOW 2V','MC14025'); T('','.BELOW 2V','C11 100pF','.RISE IN')
G('ATTACK TIME','4001','IC6',3,{'8':'.ABOVE 2V','9':'.FALLING'},'.ATTACK','MC14001'); G('DURATION, FIRST HALF','4001','IC6',2,{'5':'.FALLING','6':'.BELOW 2V'},'.DUR 1','MC14001')
G('DURATION, SECOND HALF','4025','IC5',1,{'8':'.BELOW 2V','1':'.RISING','2':'.RISING'},'.DUR 2','MC14025'); G('DECAY TIME','4025','IC5',3,{'13':'.RISING','11':'.ABOVE 2V','12':'.GATE IN'},'.DECAY','MC14025')
W('','IC3',3,'ENV ATTACK','.RISE IN','.ATTACK'); W('','IC3',2,'ENV DURATION','.RISE IN','.DUR 1'); W('','IC3',4,'ENV DURATION','.FALL IN','.DUR 2'); W('','IC3',1,'ENV DECAY','.FALL IN','.DECAY')
T('INPUT CLAMPS','ENV ATTACK','D5 1N457>','=0'); T('','ENV DURATION','D6 1N457>','=0'); T('','ENV DECAY','D7 1N457>','=0')
end('b3b')
new('b3c',3)
W('ENVELOPE TO THE PANEL','IC2',2,'.ENVELOPE','ENV CV A','EN A'); W('ENVELOPE TO THE CARD','IC2',1,'.ENVELOPE','ENV CV B','EN B')
A('SUM OF THE SEQUENCER KNOBS','A','IC7',1,'.SUM INV',m=['SEQ SUM'],pl=['R25 47k|0'],fb=['R24 91k','C4 100pF']); A('','A','IC7',2,'.SUM',m=['R26 100k 1%|.SUM INV'],pl=['R27 56k|0'],fb=['R28 120k','C10 100pF'])
W('','IC2',4,'.SUM','.SUM A','EN A'); W('','IC2',3,'.SUM','.SUM B','EN B')
A('SEQUENCER VOLTAGE, PANEL','A','IC7',3,'SEQ CV A',pl=['.SUM A','R29 10k|0'],fb=['R30 10k']); A('SEQUENCER VOLTAGE, CARD','7','IC8',1,'SEQ CV B',pl=['.SUM B','R91 10k|0'],fb=['R42 10k'])
A('13.5 V SUPPLY','A','IC7',4,'R34 10k|.REG',m=['R31 10k 1%|+15','R32 91k|0'],pl=['R33 10k|+13.5 V'],fb=['C5 .01uF'])
J('','Q2','2N2905',['.REG','R35 1k|+15','C6 .05uF|+13.5 V'],['+13.5 V','R52 100k|0'],['R46 68|+15'],pnp=True)
T('BLOCKING','+15','C9 .01uF','=0'); T('','+15','C8 .01uF','=-15')
X('SUPPLIES',[A4('IC1'),A4('IC7'),CM('IC2','4016'),CM('IC3','4016'),N4('IC4'),CM('IC5','4025'),CM('IC6','4001'),('IC8','Buchla200:uA741','uA741',2,{'7':'+15','4':'-15'})]); end('b3c')
# ================= board 4
new('b4a',4)
A('CONTROL AMPLIFIER','A','IC2',2,'.CV AMP',m=['R2 10k|PULSER PERIOD'],pl=['R3 10k|0']); T('','.CV AMP','R4 2.2k','.DRIVE'); T('','PULSER PERIOD','C4 910pF','.CV AMP')
T('LINEAR + EXPONENTIAL','PULSER PERIOD','R1 24.9k 1%','.TRIM'); p.pot('','R40','5k trim','.TRIM','x','.DRIVE',rh=True)
T('SLOW RATES','.DRIVE','R5 820k','.INT'); T('FAST RATES','.DRIVE','D2 1N5228B>','.INT'); T('BIAS FOR THE SLOWEST RATES','0','R36 390k',['R37 1.5M|-15'],'R38 6.8M','.INT')
A('INTEGRATOR','A','IC1',2,'.RAMP',m=['.INT'],pl=['R6 100k|0'],fb=['C1 .22uF']); T('CLAMP','0','D5 1N457>','.INT')
A('START','A','IC1',1,'.RESET',m=['R11 680k|+15','R12 6.8k|0'],pl=['R10 1k|PULSER PULSE IN','R8 6.8k|0','D4 1N457<|.RAMP'],pfb=['R9 4.7M']); T('PULLS THE RAMP DOWN','.RESET','R7 100','D3 1N457>','.INT')
A('RAMP TURNED OVER','A','IC1',4,'.PULSER CV',m=['R18 150k|.RAMP','R41 200k|-15'],pl=['.REF'],fb=['R17 150k','C5 100pF','D6 1N457>']); T('REFERENCE, .45 V','+15','R19 150k',['R20 4.7k|0'],'.REF')
A('END OF THE RAMP','A','IC1',3,'.AT END',m=['.REF'],pl=['R15 47k|.PULSER CV','C3 910pF|R39 100k|.AT END']); T('PULSE','.AT END','C2 910pF',['R13 220k|+15'],'R14 100k','.NOT PULSE')
J('PULSER LAMP','Q1','2N1711',['R21 6.8k|.PULSER CV','R22 2.2k|N'],['PULSER LAMP'],['R23 100|N']); end('b4a')
new('b4b',4)
G('','4001','IC3',3,'EN B','NOT EN B','MC14001'); G('','4001','IC3',4,'EN A','NOT EN A','MC14001'); G('PULSE TO THE PANEL','4001','IC3',1,{'2':'.NOT PULSE','1':'NOT EN A'},'PULSER PULSE','MC14001'); G('PULSE TO THE CARD','4001','IC3',2,{'5':'.NOT PULSE','6':'NOT EN B'},'PULSER PULSE B','MC14001')
W('PULSER VOLTAGE TO THE PANEL','IC4',2,'.PULSER CV','PULSER CV A','EN A'); W('PULSER VOLTAGE TO THE CARD','IC4',3,'.PULSER CV','PULSER CV B','EN B'); W('INVERTER TO THE CARD','IC4',4,'INVERTER SWITCH IN','INVERTER CV B','EN B'); W('DETECTOR TO THE CARD','IC4',1,'DETECTOR IN','DETECTOR CV B','EN B')
A('BUFFER','A','IC2',1,'.BUF INV',m=['R25 10k|BUFFER IN'],pl=['R26 47k|0'],fb=['C6 100pF']); T('','BUFFER IN','R24 100k 1%','.BUF INV'); A('','A','IC2',4,'BUFFER OUT',m=['R27 100k 1%|.BUF INV'],pl=['R29 56k|0'],fb=['R28 120k'],rout='R30 220')
A('INVERTER','A','IC2',3,'INVERTER OUT',m=['R32 91k|INVERTER IN','R31 100k|-15'],pl=['R33 33k|0'],fb=['R34 91k'],rout='R35 220')
T('BLOCKING','+15','C8 .01uF','=0'); T('','+15','C7 .01uF','=-15'); X('SUPPLIES',[A4('IC1'),A4('IC2'),CM('IC3','4001'),CM('IC4','4016')]); end('b4b')
# ================= board 5
new('b5a',5)
A('BALANCE FOR THE MODULATOR','A','IC4',1,'.LED MID',m=['R20 33k|0'],pl=['.BALANCE','R21 3.3k|MOD OSC'],fb=['C2 .01uF'])
p.vt('LAMP CHAIN: VT1, VT3, VT4, VT2','VT1','R22 7.5k|+15','.CHAIN 1','+15','.BALANCE'); p.vt('','VT3','.CHAIN 1','.LED MID','.MINUS SIG','.MOD SUM'); p.vt('','VT4','.LED MID','.CHAIN 2','.MOD SUM','.SIGNAL'); p.vt('','VT2','.CHAIN 2','R19 1.5k|N','.BALANCE','-15')
A('SELECTED SIGNAL','A','IC5',4,'.SIGNAL',m=['C1 4.7uF+|.SELECTED'],pl=['.COMMON 1'],fb=['R14 68k','C5 47pF'])
A('MINUS SIGNAL','A','IC4',2,'.MINUS SIG',m=['R17 6.8k|.NULL'],pl=['.COMMON 1'],fb=['R16 12k']); p.pot('CARRIER NULL','R18','20k trim','0','.NULL','.SIGNAL')
A('PRODUCT','A','IC4',3,'.PRODUCT',m=['.MOD SUM'],pl=['.COMMON 1'],fb=['R23 22k']); T('SHARED RESISTORS','0','R13 4.7k','.COMMON 1'); T('','0','R31 3.3k','.COMMON 2')
p.vt('CROSSFADE: PRODUCT','VT6','.INDEX LED','.INDEX MID','.PRODUCT','.MIX'); p.vt('CROSSFADE: PLAIN SIGNAL','VT7','.PLAIN LED','.INVERTED','.MIX','.SIGNAL'); p.vt('MODULATION OSCILLATOR TO FM','VT5','.INDEX MID','.LAMP END','MOD OSC','.FM')
A('INDEX CONTROL','A','IC5',2,'.PLAIN LED',m=['R40 1k|MOD INDEX','R39 130k|-15','R38 68k|.INVERTED'],pl=['.COMMON 2']); T('','.INVERTED','R37 3.3k','=N')
A('','A','IC5',1,'.INDEX LED',m=['R35 33k|.INVERTED','R36 68k|-15','R33 33k|.LAMP END'],pl=['.COMMON 2']); T('','.LAMP END','R32 3.3k','=N')
A('MIX','A','IC5',3,'R28 68k|.TO GATES',m=['R30 15k|.MIX'],pl=['.COMMON 2'],fb=['R29 33k']); end('b5a')
new('b5b',5)
T('MODE INPUT','MOD MODE','R2 1k',['R1 10k 1%|0'],'.MODE'); T('THRESHOLDS','+15','R5 330k','@.HIGH LIMIT','R4 6.8k',['R3 3.3k|0'],'.LOW LIMIT')
A('MODE 0: FM','A','IC1',2,'.IS 0',m=['.MODE'],pl=['.LOW LIMIT']); A('MODE 2: EXTERNAL','A','IC1',1,'.IS 2',m=['.HIGH LIMIT'],pl=['.MODE'])
T('0 OR 2','.IS 0','D1 1N457>',['R6 100k|-15'],'.NOT 1'); T('','.IS 2','D2 1N457>','.NOT 1')
A('MODE 1: AM','A','IC1',3,'.IS 1',m=['R9 150k|.NOT 1'],pl=['.COMMON 3'],fb=['R8 220k']); A('NOT 2','A','IC1',4,'.NOT 2',m=['R11 150k|.IS 2'],pl=['.COMMON 3'],fb=['R12 220k']); T('SHARED RESISTOR','0','R7 47k','.COMMON 3')
T('PREAMP LEVEL','PREAMP','R25 100k',['R26 47k|0'],'.PREAMP'); T('OSCILLATOR LEVEL','COMPLEX OSC','R27 68k','.COMPLEX')
end('b5b'); new('b5c',5)
W('PREAMP TO THE MODULATOR','IC2',1,'.PREAMP','.SELECTED','.IS 2'); W('OSCILLATOR TO THE MODULATOR','IC2',2,'.COMPLEX','.SELECTED','.IS 1'); W('OSCILLATOR TO GATE 1','IC2',4,'.COMPLEX','GATE 1 IN','.NOT 1'); W('FM','IC2',3,'.FM','FM','.IS 0'); T('','FM','R45 22k','=0')
W('PREAMP TO GATE 2','IC3',4,'.PREAMP','GATE 2 IN','.NOT 2'); W('MODULATOR TO GATE 2','IC3',3,'.TO GATES','GATE 2 IN','.IS 2'); W('MODULATOR TO GATE 1','IC3',1,'.TO GATES','GATE 1 IN','.IS 1')
A('SPARE SECTION','A','IC4',4,None,pl=['R44 10k|0'],fb=['R43 10k']); T('SUPPLY FOR THE SWITCHES','+15','D3 1N5236<','@.+7V','R42 10k','@.-7V','D4 1N5236<','=-15'); T('','.+7V','C3 1uF+','.-7V'); T('BLOCKING','+15','C4 .01uF','=-15')
X('SUPPLIES',[A4('IC1','.+7V','.-7V'),A4('IC4'),A4('IC5'),CM('IC2','4016','.-7V','.+7V'),CM('IC3','4016','.-7V','.+7V')]); end('b5c')
# ================= board 6
new('b6a',6)
p.pot('FINE TUNE','R81','10k','-15','.FINE','.FINE'); T('','.FINE','R82 68k','=0'); T('','.FINE','R83 240k','MOD FREQ')
p.pot('RANGE TRIM, KEYBOARD','R84','20k','KEY VOLTS','.KEY IN','.KEY IN')
J('KEYBOARD ON OR OFF','Q1','2N4341',['.KEY GATE'],['R5 180k|.KEY IN'],['MOD FREQ']); T('','MOD KEY SWITCH','R3 6.8M',['R4 10M|-15'],'.KEY GATE')
A('SUM OF THE PITCH CURRENTS','A','IC2',2,'.PITCH',m=['R6 1k|MOD FREQ'],pl=['R7 33k|0'],fb=['C6 100pF']); T('','MOD FREQ','R8 91k','.PITCH'); T('','-15','R9 240k','MOD FREQ')
T('RANGE','.PITCH','R10 15k','.RANGE'); p.pot('','R85','5k','.RANGE','.BASE','x'); p.pot('OFFSET','R87','20k','+15','.OFS','.OFS'); T('','.OFS','R86 39k','.BASE'); T('','.BASE','R12 330','R11 0 (short)','=0')
A('EXPONENTIAL CONVERTER','3','IC3',1,'.DRIVE',m=['.REF C','R13 330k|+15','C2 100pF|.COMP'],pl=['R14 6.8M|+15','R15 330k|0'],fb=['C1 22pF'],comp={'1':'.COMP'})
J('','Q41','uA726 1, 9, 10',['.BASE'],['.REF C'],['.EMITTERS']); J('','Q42','uA726 2, 4, 3',['0'],['.RATE'],['.EMITTERS']); T('','.EMITTERS','R17 4.7k','.DRIVE')
T('STRAIGHTENS THE HIGH END','.BASE','D1 1N457A>','R57 120k','.TRIM HF'); p.pot('','R51','100k','.TRIM HF','.DRIVE','.DRIVE')
X_,Y=p.room(28,'CHIP HEATER'); Q=s.place('Buchla200:HEATER','IC604','uA726',X_+44,Y+12,rp=(X_+53,Y+11,'left'),vp=(X_+53,Y+14,'left')); p.item('R16 62k|0',*Q['6'],'L'); p.net('+15',*Q['8'],'U'); p.net('-15',*Q['5'],'D'); end('b6a')
new('b6b',6)
T('UPPER RAIL','+15','R31 680','.RAIL'); T('','+15','C4 .05uF','.RAIL')
J('UP: CURRENT THROUGH THE MIRROR','Q2','2N3565',['.B2'],['.MIRROR'],['.RATE']); T('','+15','R19 100k',['R18 10k|0'],'.B2')
J('MIRROR','Q43','ITE3800',['.MIRROR'],['.MIRROR'],['R20 4.99k 1%|.RAIL'],pnp=True); J('','Q44','ITE3800',['.MIRROR'],['.INT'],['R21 4.99k 1%|.RAIL'],pnp=True)
J('DOWN: CURRENT STRAIGHT','Q3','2N3565',['R22 10k|.DIRECTION'],['.INT'],['.RATE'])
J('BUFFER','Q5','2N4339',['.INT'],['+15'],['.FOLLOW','R23 33k|-15']); A('INTEGRATOR','A','IC2',1,'.TRIANGLE',m=['.FOLLOW'],pl=['R25 68k|+15','R24 33k|0']); T('','.INT','C3 .0047uF','.TRIANGLE')
A('TURNS THE RAMP AROUND','C','IC6',1,'.SQUARE',m=['R30 4.7k|.TRIANGLE'],pl=['.HYST'],pfb=['R28 15k'],comp={'1':'0'}); T('','.HYST','R27 6.8k',['R26 6.8k|0'],'.DIRECTION'); T('','+15','R29 6.8k','.SQUARE'); T('','.RAIL','R32 150k','.SQUARE')
end('b6b')
new('b6c',6)
W('HALF OF THE SAW','IC5',1,'.TRIANGLE','R36 15k|.SAW PLUS','.SQUARE')
A('SAW, TWICE THE STEPS','A','IC2',3,'R54 10k|.SAW',m=['R33 30k|.TRIANGLE','R35 82k|-15'],pl=['.SAW PLUS','R37 27k|0','R53 4.7M|+15'],fb=['R34 15k'])
W('TRIANGLE','IC5',4,'.TRIANGLE','.WAVE','.PICK TRI'); W('SAW','IC5',3,'.SAW','.WAVE','.PICK SAW'); W('SQUARE','IC5',2,'R52 100k|.HYST','.WAVE','.PICK SQR')
A('OUTPUT AMPLIFIER','A','IC2',4,'MOD OSC',m=['R38 62k|+15'],pl=['.WAVE'],fb=['R39 15k'],rout='R40 220')
A('PICKS THE WAVE','N','IC1',2,'.OUT 4',m=['R49 33k|MOD WAVE'],pl=['R50 2.2M|+15']); T('','.OUT 4','R43 1M','.PICK TRI'); A('','N','IC1',1,'.OUT 5',m=['R47 820k|+15'],pl=['R48 33k|MOD WAVE']); T('','.OUT 5','R42 1M','.PICK SAW')
A('','N','IC1',3,'R41 1M|.PICK SQR',m=['R45 47k|.OUT 5','R46 47k|.OUT 4'],pl=['R44 100k|+15'])
A('VOLTAGE OUTPUT','N','IC1',4,'MOD CV OUT',pl=['R56 33k|MOD OSC','R55 120k|+15'],fb=['R58 62k','C7 470pF'],rout='R91 220')
T('BLOCKING','+15','C5 .01uF','=-15'); X('SUPPLIES',[N4('IC1'),A4('IC2'),('IC3','Buchla200:LM301A','LM301A',2,{'7':'+15','4':'-15'}),CM('IC5','4016'),('IC6','Buchla200:LM311','LM311',2,{'8':'+15','4':'-15'})]); end('b6c')
# ================= board 7
new('b7a',7)
p.pot('FINE TUNE','R81','10k','-15','.FINE','.FINE'); T('','.FINE','R82 68k','=0'); T('','.FINE','R83 240k','PITCH'); p.pot('RANGE TRIM, KEYBOARD','R84','20k','KEY VOLTS','.KEY IN','.KEY IN')
A('INVERTED PITCH INPUT','A','IC2',1,'.INVERTED',m=['R11 10k|NOT PITCH'],pl=['.COMMON'],fb=['C7 100pF']); T('','NOT PITCH','R10 100k 1%','.INVERTED'); T('','.INVERTED','R13 100k 1%','PITCH')
A('KEYBOARD TO THIS OSCILLATOR?','A','IC2',4,'.KEY ON',m=['R15 10k 1%|0','R18 330k|+15'],pl=['.KEY SW','R16 10k 1%|0']); T('','KEY CONTROL','R17 1k','.KEY SW')
A('KEYBOARD TO THE MODULATION OSCILLATOR?','A','IC2',3,'MOD KEY SWITCH',m=['R21 10k 1%|0','R92 1M|+15','R93 200k|.KEY ON D'],pl=['.KEY SW']); T('','.KEY ON','D1 1N457>','.KEY ON D')
J('KEYBOARD ON OR OFF','Q1','2N4341',['.KEY GATE'],['R14 120k|.KEY IN'],['PITCH']); T('','.KEY ON','R19 6.8M',['R20 10M|-15'],'.KEY GATE')
A('SUM OF THE PITCH CURRENTS','A','IC2',2,'.PITCH SUM',m=['R23 1k|PITCH'],pl=['.COMMON'],fb=['C9 100pF']); T('','PITCH','R22 100k 1%','.PITCH SUM'); T('SHARED RESISTOR','0','R12 22k','.COMMON'); T('','.PITCH SUM','R43 33k','.RANGE')
end('b7a')
new('b7b',7)
p.pot('RANGE, 1 V PER OCTAVE','R85','20k','.RANGE','.ADJ','.ADJ'); p.pot('OFFSET','R86','100k','.ADJ','.OFS','.OFS'); T('','+15','R87 180k','.OFS'); T('','.ADJ','R45 0 (no value)',['R26 500|0'],'.BASE')
A('EXPONENTIAL CONVERTER','3','IC3',1,'.DRIVE',m=['.REF C','R27 330k|+15','C4 100pF|.COMP','C5 56uF-|R32 68k|FM'],pl=['R30 6.8M|+15','R31 330k|0'],fb=['C3 22pF'],comp={'1':'.COMP'})
J('','Q41','AD811 1, 9, 10',['.BASE'],['.REF C'],['.EMITTERS']); J('','Q42','AD811 2, 4, 3',['0'],['OSC RATE'],['.EMITTERS']); T('','.EMITTERS','R29 6.8k','.DRIVE'); T('STRAIGHTENS THE HIGH END','.BASE','D2 1N457>','R44 330k','.DRIVE')
T('BLOCKING','+15','C6 .01uF','=-15'); X('SUPPLIES',[A4('IC2'),('IC3','Buchla200:LM301A','LM301A',2,{'7':'+15','4':'-15'})]); end('b7b')
# ================= board 8
new('b8a',8)
J('TRIANGLE TO SINE','Q1','2N4339',['.GATE'],['.DRAIN'],['.SOURCE','R38 680|0'])
T('','OSC TRIANGLE','R39 680','.DRAIN'); T('','OSC TRIANGLE','R37 330k',['R36 330k|0'],'.GATE'); T('','.GATE','D1 1N457>','OSC TRIANGLE'); T('','.GATE','D2 1N457>','=0'); T('','OSC TRIANGLE','R40 10k',['R41 6.8k|0'],'.SINE ADJ')
p.pot('SINE TRIM','R42','20k trim','.SINE ADJ','.SINE ADJ','.SINE SUM')
A('SINE AMPLIFIER','A','IC4',1,'OSC SINE',m=['.SINE SUM','R43 3.3k|0'],pl=['.SOURCE'],fb=['R44 15k','C2 100pF'])
T('SQUARE LEVEL','OSC SQUARE','R52 68k',['R81 33k|0'],'.SQUARE'); T('SPIKES','OSC SQUARE','R53 10k',['R54 470k|-15'],'C4 910pF','.SPIKES'); T('','.SPIKES',['C5 470pF|N','R55 47k|N','D4 1N457>|N','R82 2.2M|-15'])
end('b8a'); new('b8b',8)
for c,u,a,b,o,rr in(('FOLDED DRAIN SIGNAL',3,'.DRAIN','.PICK 1','.OUT 4','R51 4.7M'),('SPIKES',4,'.SPIKES','.PICK 2','.OUT 5','R50 4.7M'),('SQUARE',1,'.SQUARE','.PICK 3','.OUT 9','R49 4.7M')): W(c,'IC2',u,a,'.WAVE',b)
T('','.OUT 4','R22 1M',['R51 4.7M|-15'],'.PICK 1'); T('','.OUT 5','R21 1M',['R50 4.7M|-15'],'.PICK 2'); T('','.OUT 9','R20 1M',['R49 4.7M|-15'],'.PICK 3')
A('PICKS THE WAVE','N','IC3',2,'.OUT 4',m=['R27 33k|WAVE SELECT'],pl=['R28 2.2M|+15']); A('','N','IC3',1,'.OUT 5',m=['R25 820k|+15'],pl=['R26 33k|WAVE SELECT']); A('','N','IC3',3,'.OUT 9',m=['R23 47k|.OUT 4','R24 47k|.OUT 5'],pl=['R19 100k|+15'])
A('WAVE AMPLIFIER, TAKES AWAY THE SINE','A','IC4',4,'.SHAPED',m=['R58 390k|OSC SINE'],pl=['.WAVE'],fb=['R29 100k'])
p.vt('WAVESHAPE KNOB: HOW MUCH OF THE OTHER WAVE','VT1','R32 1.5k|.VT DRIVE','.VT END','.SHAPED','.MIX')
A('','A','IC4',3,'.VT DRIVE',m=['R33 10k|.VT END'],pl=['R31 1k|WAVESHAPE','R30 18k|N']); T('','.VT END',['R34 680|N','D3 1N457<|R35 220|N'])
T('','FOLDER OUT','R45 4.7k',['C6 910pF|N'],'.MIX'); A('OUTPUT','A','IC4',2,'COMPLEX OSC',m=['R46 15k|0'],pl=['.MIX'],fb=['R47 75k'],rout='R48 220')
T('SUPPLY FOR IC2 PIN 7','-15','R56 3.3k',['R57 1k|N'],'.-3V'); T('BLOCKING','+15','C3 .01uF','=-15'); X('SUPPLIES',[CM('IC2','4016','.-3V'),N4('IC3'),A4('IC4')]); end('b8b')
# ================= board 9
new('b9a',9)
T('UPPER RAIL','+15','R14 680','.RAIL'); T('','+15','C81 .05uF','.RAIL'); T('','+15','R4 100k',['R6 10k|0'],'.B1')
J('UP: CURRENT THROUGH THE MIRROR','Q1','2N3565',['.B1'],['.MIRROR'],['OSC RATE']); J('MIRROR','Q31','AD821',['.MIRROR'],['.MIRROR'],['R2 4.99k 1%|.RAIL'],pnp=True); J('','Q32','AD821',['.MIRROR'],['.INT'],['R3 4.99k 1%|.RAIL'],pnp=True)
J('DOWN: CURRENT STRAIGHT','Q2','2N3565',['.DIRECTION'],['.INT'],['OSC RATE']); J('BUFFER','Q4','2N4339',['.INT'],['+15'],['.FOLLOW','R7 33k|-15'])
A('INTEGRATOR','7','IC1',1,'OSC TRIANGLE',m=['.FOLLOW'],pl=['R5 68k|+15','R8 33k|0']); T('','.INT','C1 .0047uF','OSC TRIANGLE')
A('TURNS THE RAMP AROUND','C','IC2',1,'.SQUARE',m=['R11 4.7k|OSC TRIANGLE'],pl=['.HYST','R16 43.2k 1%|-15'],pfb=['R15 6.8k 1%'],comp={'1':'0'}); T('','+15','R12 10k 1%','.SQUARE'); T('','.RAIL','R13 150k','.SQUARE'); T('','.SQUARE','R10 1.8k',['R9 4.99k 1%|0'],'.DIRECTION'); T('','.SQUARE','R17 1k','OSC SQUARE')
X('SUPPLIES',[('IC1','Buchla200:uA741','uA741',2,{'7':'+15','4':'-15'}),('IC2','Buchla200:LM311','LM311',2,{'8':'+15','4':'-15'}),A4('IC3'),A4('IC4')]); end('b9a')
new('b9b',9)
J('TIMBRE CONTROL','Q5','2N4248',['0'],['.TIMBRE CV','C82 .01uF|0','R24 130k|-15'],['R23 1k|TIMBRE'],pnp=True); p.pot('TIMBRE TRIM','R81','100k trim','0','R22 10k|.Q6 GATE','.TIMBRE CV')
T('INPUT LEVEL','OSC SINE','R91 68k',['R19 33k|0'],'.FOLD IN'); T('LINEARISES Q6','.FOLD IN','R18 680k','.Q6 GATE'); A('VARIABLE GAIN','A','IC3',2,'.FOLD BUS',m=['C2 15uF-|.GAIN'],pl=['.FOLD IN'],fb=['R20 33k']); J('','Q6','2N4341',['.Q6 GATE'],['.GAIN','R21 6.8k|0'],['0'])
for i,(cap,ic,u,rin,rf) in enumerate((('FOLDER 1','IC3',1,'R25 10k 1%','R27 150k'),('FOLDER 2','IC3',4,'R28 49.9k 1%','R32 150k'),('FOLDER 3','IC3',3,'R31 91k','R34 150k'),('FOLDER 4','IC4',1,'R37 30k 1%','R42 150k'),('FOLDER 5','IC4',2,'R41 68k','R44 150k')),1): A(cap,'A',ic,u,None,m=[f'{rin}|.FOLD BUS',f'.F{i}'],pl=['.PLUS 1' if i<4 else '.PLUS 2'],fb=[rf])
end('b9b'); new('b9c',9); T('SUM OF FOLDERS 1 TO 3','.F1','R26 100k 1%','.SUM 1'); T('','.F2','R29 49.9k 1%','.SUM 1'); T('','.F2','R33 390k','.SUM 1'); T('','.F3','R35 18k','.SUM 1'); T('SUM OF FOLDERS 4 AND 5','.F4','R38 75k 1%','.SUM 2'); T('','.F4','R43 1.5M','.SUM 2'); T('','.F5','R45 33k','.SUM 2'); T('PLAIN SIGNAL','.FOLD BUS','R46 240k','.SUM 2')
A('','A','IC4',4,'R40 49.9k 1%|.SUM 1',m=['.SUM 2'],pl=['.PLUS 2'],fb=['R39 49.9k 1%']); A('FOLDER OUTPUT','A','IC4',3,'FOLDER OUT',m=['.SUM 1'],pl=['.PLUS 1'],fb=['R30 150k 1%','C3 47pF','D81 1N457>','D82 1N457<']); T('','0','R36 2.2k','.PLUS 1'); T('','0','R47 4.7k','.PLUS 2'); end('b9c')
# ================= boards 10 and 11
def gate(b,g):
    r=lambda a,c:a if b==10 else c
    i2=r('IC2','IC3'); i3=r('IC3','IC4')
    A(f'GATE {g} INPUT','A',i2,1,'.IN AMP',m=['R18 10k|'+r('GATE 1 IN','.IN')],pl=[r('R17','R20')+' 10k|0'],fb=[r('C11','C7')+' 47pF']); T('',r('GATE 1 IN','.IN'),'R19 33k',[r('R21','R22')+' 18k|.BOOST'],r('R20','R21')+' 33k','.IN AMP'); W('MORE GAIN AS A VCA',i3,1,'.BOOST','0','.VCA')
    p.vt('GATE','VT1','.LED 1','.LED 2','.IN AMP','.NODE 1'); p.vt('','VT2','.LED 2','.LAMP','.NODE 1','.NODE 2')
    T('CAPACITORS','.NODE 1',[r('C5','C1')+' 220pF|0']); T('','.NODE 2',[r('C6','C2')+' 910pF|0',r('R34','R33')+' 2.2M|0',r('R35','R34')+' 15k|.LOAD'])
    W('LOW-PASS: FEEDBACK CAPACITOR ON',i3,3,'.NODE 1','.CAP','.LPG'); T('','.CAP',[r('R33','R23')+' 2.2M|0'],r('C7','C3')+' .0047uF','.SOURCE'); W('VCA: 15K LOAD ON',i3,4,'.LOAD','0','.VCA')
    J('OUTPUT',r('Q2','Q1'),'2N4340',['.NODE 2'],['+15'],['.SOURCE',r('R36','R35')+' 15k|-15']); T('','.SOURCE',r('C8','C4')+' 1uF+',r('R45','R36')+' 220',f'GATE {g} OUT')
    A('MODE: LOW-PASS?','A',i2,2,'.LPG OUT',m=[r('R22','R25')+' 330k|+15',r('R23','R26')+' 10k 1%|0'],pl=['.MODE',r('R25','R27')+' 10k 1%|0']); T('','.LPG OUT','R24 2.2M','.LPG')
    A('MODE: VCA?','A',i2,3,r('R31','R32')+' 2.2M|.VCA',m=['.MODE'],pl=['R29 1M|+15','R30 10k 1%|0',r('R27','R28')+' 200k|'+r('D3','D1')+' 1N457>|.LPG OUT']); T('',f'GATE {g} MODE',r('R32','R31')+' 1k','.MODE')
    A('LAMP CURRENT','A',i2,4,r('R40','R40')+' 330|.LED 1',m=['R42 1k 1%|N','R41 3.3k|.LAMP'],pl=['R37 1k|'+f'GATE {g} LEVEL','R38 10k 1%|0','R39 10M|-15'],fb=[r('R1','R44')+' 68k']); T('','.LAMP',[r('C9','C5')+' 1uF-|N',r('D4','D2')+' 1N5228>|N'],r('C12','C6')+' 910pF',f'GATE {g} LED'); J('PANEL LED',r('Q1','Q2'),'2N1711',['.LAMP'],[f'GATE {g} LED'],['R43 100|N'])
new('b10a',10)
A('PREAMP','A','IC1',2,'.PRE',m=['C2 4.7uF-|.GAIN'],pl=['C1 .05uF|PREAMP IN','R2 2.2M|0'],fb=['R5 2.2M','C10 100pF']); T('','0','R3 6.8k',['R4 3.3k|PREAMP GAIN'],'.GAIN'); T('','.PRE','R7 470','@PREAMP','R6 62k','.GAIN')
A('ENVELOPE DETECTOR','A','IC1',1,'.MINUS PRE',m=['R11 33k|.PRE'],pl=['R10 10k|0'],fb=['R9 33k']); T('','.MINUS PRE','R8 470','D1 1N457>','.PEAK'); T('','.PRE','R12 470','D2 1N457>','.PEAK'); T('','.PEAK',['R13 100k|0','C3 1uF-|0'])
A('','A','IC1',4,'DETECTOR OUT',m=['R15 470k|0'],pl=['R14 470k|.PEAK','C4 .1uF|0'],fb=['R16 470k'])
A('SPARE SECTION','A','IC1',3,None,pl=['R47 10k|0'],fb=['R46 10k']); T('SUPPLY FOR THE SWITCHES','+15','R48 6.8k','@.+7V','R44 15k','@.-7V','R49 6.8k','=-15'); T('BLOCKING','+15','C13 .01uF','=-15'); T('','+15','C14 .01uF','=-15')
X('SUPPLIES',[A4('IC1'),A4('IC2'),CM('IC3','4016','.-7V','.+7V')]); end('b10a'); new('b10b',10,top=16,bottom=266); gate(10,1); end('b10b')
new('b11a',11)
A('WHERE FROM: GATE 1?','A','IC2',1,'.OUT 3',m=['.ROUTE','R4 10k 1%|0'],pl=['.LOW LIMIT']); A('WHERE FROM: GATE 2 IN?','A','IC2',2,'.OUT 4',m=['.HIGH LIMIT','R16 330k|+15'],pl=['.ROUTE']); T('','ROUTE','R17 1k','.ROUTE'); T('','.HIGH LIMIT','R9 6.8k',['R3 3.3k|0'],'.LOW LIMIT')
A('NEITHER: MODULATION OSCILLATOR','A','IC2',3,'.OUT 10',m=['R7 1M|.OUT 3','R8 1M|.OUT 4','R15 1M|+15'],pl=['R6 220k|0'])
for a,b,c,d in(('R2','R1','.OUT 3','.PICK 1'),('R11','R10','.OUT 10','.PICK 2'),('R14','R13','.OUT 4','.PICK 3')): T('',c,a+' 1M',[b+' 1M|0'],d)
T('','GATE 1 OUT','R5 68k',['R45 68k|0'],'.G1'); W('','IC1',3,'.G1','.IN','.PICK 1'); W('','IC1',4,'MOD OSC 120K','.IN','.PICK 2'); T('','MOD OSC 120K','R12 4.7k','=0'); W('','IC1',2,'GATE 2 IN','.IN','.PICK 3')
A('SPARE SECTION','A','IC2',4,None,pl=['R47 10k|0'],fb=['R46 10k']); T('SUPPLY FOR THE SWITCHES','+15','R48 6.8k','@.+7V','R49 15k','@.-7V','R50 6.8k','=-15'); T('BLOCKING','+15','C8 .01uF','=-15')
X('SUPPLIES',[A4('IC2'),A4('IC3'),CM('IC1','4016','.-7V','.+7V'),CM('IC4','4016','.-7V','.+7V')]); end('b11a'); new('b11b',11,top=16,bottom=266); gate(11,2); end('b11b')
# ================= board 12
new('b12',12)
A('SUM OF THE TWO GATES','A','IC1',1,'SUM OUT',m=['SUM IN'],pl=['R1 10k|0'],fb=['R2 33k','C18 100pF'])
T('REVERB DRIVE','SUM OUT','R30 100k','@.REV A','R31 1.5k',['R4 6.8k|0'],'.REV IN'); T('','.REV A','C16 470pF','.REV IN'); A('','P','IC2',1,'C2 390uF-|REVERB DRIVE',m=['.REV IN'],pl=['R5 6.8k|0'],comp={'1':'.BYP 2'}); T('','.BYP 2','R6 470','C12 4.7uF+','=0')
for n,ic,i,r1,r2,r3,cf,r4,r5,cb,l,cx in(('A',3,'HEADSET IN','R17','R18','R19','C9','R20','R21','C10','L1','C81'),('B',4,'HEADSET IN','R23','R24','R25','C6','R26','R27','C7','L2','C82')):
    A(f'HEADSET AMPLIFIER {n}','P',f'IC{ic}',1,f'.HS {n}',m=[r1+' 33k|'+i,r2+' 6.8k|0'],fb=[r3+' 330k|'+cf+' .01uF'],pl=[r4+' 6.8k|0'],comp={'1':f'.BYP {ic}'})
    T('',f'.BYP {ic}',r5+' 470',cb+' 4.7uF+','=0')
    X_,Y=p.room(18,''); y=Y+7; x=X_+24; p.net(f'.HS {n}',x,y,'L'); Q=s.place('Device:L',p.ref(l),'2.2uH',x+6,y,rot=90,rp=(x+6,y-3,'c'),vp=(x+6,y+3,'c')); a,b=sorted(Q.values()); s.w((x,y),a); s.w(b,(x+16,y)); s.w((x+16,y),(x+20,y)); p.net(f'HEADSET OUT {n}',x+20,y,'R'); T('',f'HEADSET OUT {n}',cx+' .05uF','=+12')
A('AUDIO OUT A','A','IC1',3,'R9 470|AUDIO OUT A',m=['R8 33k|AUDIO IN'],pl=['R7 10k|0'],fb=['R10 150k','C5 100pF']); A('AUDIO OUT B','A','IC1',4,'R13 470|AUDIO OUT B',m=['R12 33k|AUDIO IN'],pl=['R11 10k|0'],fb=['R14 150k','C4 100pF'])
A('REVERB RETURN','A','IC1',2,'REVERB OUT',m=['R16 10k|C3 4.7uF-|0'],pl=['REVERB RETURN'],fb=['R15 220k','C17 100pF'])
T('BLOCKING','+12','C13 .05uF','=N'); T('','N','C14 .05uF','=0'); T('','+15','C15 .01uF','=-15'); X_,Y=p.room(16,'0 V AND N JOINED ON THIS BOARD'); Q=s.place('Device:NetTie_2','NT1','0 V to N',X_+34,Y+7,rp=(X_+34,Y+4,'c'),vp=(X_+34,Y+16,'c')); p.net('0',*Q['1'],'L'); p.net('N',*Q['2'],'R')
X('SUPPLIES',[A4('IC1')]+[(f'IC{i}','Buchla200:LM380','LM380',2,{'14':'+12','3':'N'}) for i in(2,3,4)]); s.text('LM380: pins 4, 5, 7, 10, 11 and 12\nare also ground.',222,250,1.4); end('b12')
# ================= panel
kn=p.knob
def three(cap,ref,ra,va,rb,vb,net,top='EN A'):
    X_,Y=p.room(34,cap); y=Y+8; x=X_+24; p.net(net,x,y,'L'); s.w((x,y),(x+2,y)); s.two('R',ra,va,(x+2,y),(x+16,y)); s.w((x+16,y),(x+18,y)); s.two('R',rb,vb,(x+18,y),(x+32,y)); p.net(top,x+32,y,'R'); s.w((x+18,y),(x+18,y+14),(x+22,y+14)); Q=s.place('Switch:SW_SP3T',ref,'3 positions',x+26,y+14,rp=(x+26,y+8,'c'),vp=(x+26,y+20,'c')); a,b,c=Q['4'],Q['2'],Q['1']; a,b,c=sorted((a,b,c),key=lambda q:q[1]); s.w(a,(a[0]+2,a[1])); p.net(net,a[0]+2,a[1],'R'); s.nc(b); s.w(c,(c[0]+2,c[1])); p.net('0',c[0]+2,c[1],'R')
def pick(cap,ref,val,arm,a,b,c):
    X_,Y=p.room(26,cap); y=Y+10; x=X_+46; Q=s.place('Switch:SW_SP3T',ref,val,x,y,rp=(x,y-6,'c'),vp=(x,y+6,'c')); p.item(arm,*Q['3'],'L')
    for q,t in zip(sorted((Q['1'],Q['2'],Q['4']),key=lambda q:q[1]),(a,b,c)):
        if t=='x': s.nc(q)
        elif t=='+15': s.w(q,(q[0]+3,q[1]),(q[0]+3,q[1]+9)); p.net(t,q[0]+3,q[1]+9,'R')
        elif t=='0': s.w(q,(q[0]+9,q[1])); p.net(t,q[0]+9,q[1],'R')
        else: p.item(t,*q,'R')
def lamp(cap,ref,a,b): X_,Y=p.room(16,cap); s.two('LAMP',ref,'lamp',(X_+26,Y+6),(X_+42,Y+6)); p.net(a,X_+26,Y+6,'L'); p.net(b,X_+42,Y+6,'R')
def spst(cap,ref,a,b): X_,Y=p.room(16,cap); Q=s.place('Switch:SW_SPST',ref,'on/off',X_+44,Y+6,rp=(X_+44,Y+3,'c'),vp=(X_+44,Y+9,'c')); p.item(a,*Q['1'],'L'); p.item(b,*Q['2'],'R')
new('pa','',top=16,bottom=266); kn=p.knob
for i in range(1,6): kn(f'STEP {i} VOLTAGE',2000+i,f'SEQ {i}A','SEQ SUM')
kn('ATTACK',2006,'EN A','ENV ATTACK'); kn('DURATION',2007,'EN A','ENV DURATION'); kn('DECAY',2008,'EN A','ENV DECAY'); kn('PULSER PERIOD',2009,'EN A','PULSER PERIOD'); kn('PERIOD, FROM THE JACK',2010,'PERIOD CV','PULSER PERIOD')
three('NUMBER OF STEPS: 3, 4, 5','SW2001','R2301','200k','R2302','200k','STEPS')
pick('SEQUENCER PULSES FROM','SW2002','key / pulser / off','R2303 390k|SEQ PULSE IN','KEY PULSE','PULSER PULSE','x'); pick('RANDOM VOLTAGE PULSES FROM','SW2003','key / pulser / off','R2304 390k|RANDOM PULSE','KEY PULSE','PULSER PULSE','x')
pick('ENVELOPE: SUSTAIN, TRANSIENT, OFF','SW2004','sustain / trans / off','ENV PULSE IN','ENV SUSTAIN','ENV TRANSIENT','x'); _T=lambda cap,start,*q:p.strip(cap,start,*q); _T('','ENV SOURCE','R2305 120k','ENV SUSTAIN'); _T('','ENV SOURCE','R2306 390k','ENV TRANSIENT'); pick('ENVELOPE PULSES FROM','SW2005','key / pulser / sequencer','ENV SOURCE','KEY PULSE','PULSER PULSE','SEQ PULSE')
pick('PROGRAM: PANEL','SW2006','card / both / panel','+13.5 V','x','EN A','EN A'); pick('PROGRAM: CARD (same switch)','SW2007','card / both / panel','+13.5 V','EN B','EN B','x')
pick('PULSER: TRIGGER, OFF, ONE','SW2008','trig / off / one','R2307 390k|PULSER PULSE IN','PULSER SOURCE','x','+15'); pick('PULSER PULSES FROM','SW2009','key / pulser / sequencer','PULSER SOURCE','KEY PULSE','PULSER SELF','SEQ PULSE'); 
_T('PULSER STARTS ITSELF','PULSER PULSE','D2001 1N457>',['C2001 910pF|0'],'PULSER SELF')
end('pa'); new('pd','')
for i in range(1,6): spst('STEP PULSES' if i==1 else '',f'SW{2010+i}',f'R{2310+i} 390k|SEQ {i}A','STEP PULSES')
for i in range(1,6): _T('STEP LAMPS' if i==1 else '','+5',f'R{2320+i} 220',f'LED{2000+i} red>',f'SEQ LAMP {i}')
lamp('ENVELOPE LAMP','LA2001','ENV LAMP','+12'); lamp('PULSER LAMP','LA2002','PULSER LAMP','+12'); end('pd')
new('pb','',top=16,bottom=266); kn=p.knob
for n,(c,t,o) in enumerate((('MODULATION INDEX','EN A','MOD INDEX'),('INDEX, FROM THE JACK','INDEX CV','MOD INDEX'),('MODULATION FREQUENCY','EN A','MOD FREQ'),('FREQUENCY, FROM THE JACK','MOD FREQ CV','MOD FREQ'),('PITCH','EN A','PITCH'),('PITCH, FROM THE JACK','PITCH CV','PITCH JACK'),('TIMBRE','EN A','TIMBRE'),('TIMBRE, FROM THE JACK','TIMBRE CV','TIMBRE'),('WAVESHAPE','EN A','WAVESHAPE'),('GATE 1 LEVEL','EN A','GATE 1 LEVEL'),('GATE 1, FROM THE JACK','GATE 1 CV','GATE 1 LEVEL'),('GATE 2 LEVEL','EN A','GATE 2 LEVEL'),('GATE 2, FROM THE JACK','GATE 2 CV','GATE 2 LEVEL'))): kn(c,2011+n,t,o)
end('pb')
new('pc','',top=16,bottom=250)
for i,(c,a,b,n) in enumerate((('MODULATION TYPE','200k','200k','MOD MODE'),('MODULATION OSCILLATOR WAVE','200k','200k','MOD WAVE'),('SECOND WAVE','200k','200k','WAVE SELECT'),('GATE 1 MODE','300k','100k','GATE 1 MODE'),('GATE 2 MODE','300k','100k','GATE 2 MODE'),('GATE 2 INPUT FROM','200k','200k','ROUTE'))): three(c,f'SW{2016+i}',f'R{2331+2*i}',a,f'R{2332+2*i}',b,n)
spst('KEYBOARD TO THE OSCILLATORS','SW2022','R2343 390k|KEY CONTROL','EN A'); spst('','SW2023','R2344 200k|KEY CONTROL','EN A')
pick('PITCH JACK: PLUS OR MINUS','SW2024','plus / - / minus','PITCH JACK','PITCH','x','NOT PITCH') 
_T('','MOD OSC','R2345 120k','MOD OSC 120K'); pick('PREAMP GAIN','SW2025','low / mid / high','PREAMP GAIN','R2346 15k|PREAMP','x','0')
_T('','+5','LED2006 gate 1>','GATE 1 LED'); _T('','+5','LED2007 gate 2>','GATE 2 LED')
p.pot('GATE 1 LOUDNESS','R2461','10k','GATE 1 OUT','R2347 33k|SUM IN','0'); p.pot('GATE 2 LOUDNESS','R2462','10k','GATE 2 OUT','R2348 33k|SUM IN','0')
p.pot('REVERB','R2463','10k lin','SUM OUT','MIXED','REVERB OUT'); p.pot('PROGRAM LEVEL','R2464','10k audio','R2349 10k|MIXED','AUDIO IN','0'); p.pot('MONITOR LEVEL','R2465','10k audio','R2350 10k|MIXED','HEADSET IN','0')
_T('HEADSET CAPACITORS','HEADSET OUT A','C2002 500uF+','HEADSET A'); _T('','HEADSET OUT B','C2003 500uF+','HEADSET B')
X_,Y=p.room(24,'REVERB SPRINGS')
for i,(j,v,a,b) in enumerate((('J1','drive coil','REVERB DRIVE','N'),('J2','pick-up coil','REVERB RETURN','0'))):
    Q=s.place('Connector_Generic:Conn_01x02',j,v,X_+30+46*i,Y+8,rp=(X_+33+46*i,Y+7,'left'),vp=(X_+33+46*i,Y+10,'left')); p.net(a,*Q['1'],'L'); q=Q['2']; s.w(q,(q[0]-6,q[1])); s.w((q[0]-6,q[1]),(q[0]-6,q[1]+4)); p.net(b,q[0]-6,q[1]+4,'D')
end('pc')
PW={'0':'GND','N':'GNDPWR'}
E1={1:(30,{1:'STEPS',7:'STEP PULSES',8:'SEQ PULSE IN',11:'SEQ PULSE',9:'SEQ PULSE B',13:'SEQ 1A',6:'SEQ 1B',14:'SEQ 2A',5:'SEQ 2B',15:'SEQ 3A',4:'SEQ 3B',16:'SEQ 4A',3:'SEQ 4B',17:'SEQ 5A',2:'SEQ 5B',10:'NOT EN B',12:'NOT EN A',22:'SEQ LAMP 1',21:'SEQ LAMP 2',20:'SEQ LAMP 3',19:'SEQ LAMP 4',18:'SEQ LAMP 5',24:'N',25:'+15',26:'+5'}),
2:(24,{7:'KEY PULSE',1:'KEY PULSE B',24:'PRESSURE A',5:'PRESSURE B',3:'KEY VOLTS B',17:'KEY PULSE IN',16:'PRESSURE IN',18:'KEY VOLTS',15:'EN A',13:'EN B',6:'RANDOM 1B',19:'RANDOM 1A',4:'RANDOM 2B',23:'RANDOM 2A',21:'RANDOM 3A',20:'RANDOM 4A',2:'RANDOM PULSE',11:'+15',14:'-15',22:'0'}),
3:(18,{1:'SEQ SUM',2:'SEQ CV B',3:'ENV CV B',4:'+13.5 V',5:'ENV LAMP',6:'ENV PULSE IN',7:'ENV PULSE OUT',8:'EN B',9:'ENV ATTACK',10:'ENV DURATION',11:'+15',12:'ENV DECAY',13:'0',14:'-15',15:'EN A',16:'SEQ CV A',17:'ENV CV A',18:'N'}),
4:(24,{1:'PULSER PERIOD',2:'PULSER PULSE',3:'PULSER PULSE IN',4:'PULSER PULSE B',5:'PULSER CV B',6:'INVERTER CV B',7:'BUFFER IN',8:'PULSER LAMP',9:'EN B',10:'EN A',11:'NOT EN B',12:'NOT EN A',13:'DETECTOR CV B',14:'INVERTER SWITCH IN',15:'BUFFER OUT',16:'INVERTER OUT',17:'0',18:'INVERTER IN',20:'DETECTOR IN',21:'-15',22:'PULSER CV A',23:'N',24:'+15'}),
5:(12,{1:'MOD INDEX',2:'MOD OSC',3:'N',4:'MOD MODE',5:'GATE 2 IN',6:'GATE 1 IN',7:'PREAMP',8:'COMPLEX OSC',9:'FM',10:'0',11:'+15',12:'-15'}),
6:(12,{1:'6.KEY IN',2:'MOD WAVE',3:'MOD KEY SWITCH',4:'MOD OSC',5:'MOD FREQ',6:'6.RANGE',7:'-15',8:'+15',9:'0',11:'MOD CV OUT',12:'6.BASE'}),
7:(18,{1:'KEY CONTROL',2:'MOD KEY SWITCH',3:'PITCH',4:'7.KEY IN',5:'NOT PITCH',6:'TIMBRE',7:'7.RANGE',8:'7.ADJ',9:'FM',11:'OSC RATE',15:'N',16:'0',17:'+15',18:'-15'}),
8:(18,{1:'WAVESHAPE',2:'WAVE SELECT',4:'COMPLEX OSC',7:'N',9:'OSC TRIANGLE',10:'FOLDER OUT',11:'OSC SINE',14:'OSC SQUARE',16:'0',17:'+15',18:'-15'}),
9:(7,{1:'TIMBRE',3:'OSC SQUARE',4:'FOLDER OUT',5:'OSC TRIANGLE',6:'OSC RATE',7:'OSC SINE'}),
10:(18,{1:'GATE 1 LED',7:'N',8:'GATE 1 OUT',9:'GATE 1 LEVEL',10:'GATE 1 MODE',11:'GATE 1 IN',12:'PREAMP GAIN',13:'PREAMP IN',14:'DETECTOR OUT',15:'PREAMP',16:'0',17:'+15',18:'-15'}),
11:(12,{1:'GATE 2 LED',2:'N',3:'GATE 2 OUT',4:'GATE 2 LEVEL',5:'GATE 2 MODE',6:'ROUTE',7:'GATE 1 OUT',8:'0',9:'MOD OSC 120K',10:'GATE 2 IN',11:'+15',12:'-15'}),
12:(18,{1:'HEADSET OUT B',2:'HEADSET IN',3:'HEADSET OUT A',4:'HEADSET IN',5:'REVERB DRIVE',6:'SUM OUT',7:'AUDIO IN',8:'AUDIO OUT B',9:'AUDIO IN',10:'AUDIO OUT A',11:'SUM IN',12:'REVERB OUT',13:'REVERB RETURN',14:'+12',15:'N',16:'0',17:'+15',18:'-15'})}
def edges(f,bs):
    new(f,'')
    for b in bs: n,d=E1[b]; p.edge(f'BOARD {b}',f'J{10+b}',d,n)
    for i,(t,v) in enumerate((('GND','0'),('GNDPWR','N'),('+15V','+15'),('-15V','-15'),('+5V','+5'),('+12V','+12'))): _T('SUPPLY NAMES' if not i else '','SUPPLY '+t,'='+v)
    end(f)
edges('e1',range(1,7)); edges('e2',range(7,13))
new('e3','',top=20,bottom=250)
def jl(title,pre,base,L):
    p.room(8,title); p.y[p.c]-=2
    for i,(n,t) in enumerate(L): X_,Y=p.room(6,''); q=s.place('Connector_Generic:Conn_01x01',f'J{base+i+1}',f'{pre}{n}',X_+44,Y+2,rp=(X_+47,Y+2,'left'),vp=(X_+57,Y+2,'left')); p.net(t,*q['1'],'L')
jl('PROGRAM CARD, CONNECTOR S1','S1-',2000,[('4','SEQ 2B'),('7','SEQ 1B'),('8','SEQ 3B'),('9','SEQ 4B'),('10','SEQ 5B'),('11','STEPS'),('12','STEP PULSES'),('13','SEQ SUM'),('14','RANDOM PULSE'),('15','SEQ CV B'),('16','RANDOM 2B'),('17','ENV PULSE IN'),('18','PULSER PULSE B'),('19','ENV DURATION'),('20','PULSER CV B'),('21','ENV DECAY'),('22','GATE 1 LEVEL'),('23','MOD WAVE'),('24','KEY CONTROL'),('25','GATE 2 LEVEL'),('26','DETECTOR CV B'),('27','GATE 2 MODE'),('28','BUFFER IN'),('J','RANDOM 1B'),('K','PULSER PERIOD'),('L','MOD INDEX'),('M','MOD FREQ'),('N','SEQ PULSE IN'),('P','PITCH'),('R','KEY PULSE B'),('S','KEY VOLTS B'),('T','PULSER PULSE IN'),('U','TIMBRE'),('V','ENV ATTACK'),('W','PRESSURE B'),('X','ENV CV B'),('Y','SEQ PULSE B'),('Z','MOD MODE'),('~{A}','INVERTER CV B'),('~{B}','WAVESHAPE'),('~{C}','WAVE SELECT'),('~{D}','GATE 1 MODE'),('~{E}','EN B'),('~{F}','ROUTE')])
jl('PANEL JACKS, CONNECTOR S2','S2-',3000,[('1','RANDOM 4A'),('2','RANDOM 3A'),('3','RANDOM 2A'),('4','INDEX CV'),('5','PRESSURE A'),('6','RANDOM 1A'),('7','KEY VOLTS'),('8','KEY PULSE IN'),('9','PRESSURE IN'),('10','SEQ CV A'),('11','PERIOD CV'),('12','ENV CV A'),('13','PULSER CV A'),('14','MOD FREQ CV'),('15','PITCH CV'),('16','TIMBRE CV')])
jl('PANEL JACKS, CONNECTOR S3','S3-',4000,[('1','HEADSET B'),('2','AUDIO OUT B'),('3','INVERTER IN'),('5','DETECTOR OUT'),('6','PREAMP IN'),('7 (detector)','DETECTOR IN'),('8','GATE 2 CV'),('9','GATE 1 CV'),('7 (inverter)','INVERTER SWITCH IN'),('10','MOD CV OUT'),('13','INVERTER OUT'),('14','BUFFER OUT'),('15','AUDIO OUT A'),('16','HEADSET A')])
end('e3')
# ================= top sheet
s=Sheet(P,f'/{rid}',TALL,'Buchla 208 Programmable Sound Source',['Buchla drawings B2080-1A to -12A, -13, -14 (1973, revised 1974)','Scan via fluxmonkey.com'],'2026-12-25'); s.uuid=rid
for i,(t,f) in enumerate(SH): s.subsheet(t,f+'.kicad_sch',20+102*(i%3),24+18*(i//3),88,9,sid[f],i+2)
s.text('The number in front is the board: R305 is R5 on board 3, IC1002 is IC2 on board 10. Names that start with a number and a dot, such as 3.RAMP, stay on that board.\nParts from 2000 up are on the panel. Lines with the same name are connected. GND is 0 or Q on the drawings, the quiet ground. GNDPWR is N, the lamp and pulse ground.\nEN A is on when the panel is in use, EN B when the program card is in use.',20,236,1.5)
s.write(f'{OUT}/{P}.kicad_sch'); project(OUT,P,'Buchla 208',[[rid,'']]+[[sid[f],t] for t,f in SH])
