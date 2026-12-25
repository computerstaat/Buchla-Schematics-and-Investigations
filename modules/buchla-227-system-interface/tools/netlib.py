"""Reads a KiCad netlist; compares it with a hand-read net list; turns it into an ngspice deck."""
import re,sys,subprocess,os
from kisch import parse
g=lambda x,k:[i for i in x if isinstance(i,list) and i[0]==k]; st=lambda x:x.strip('"')
class Net:
    zener={'1N5228B':(3.9,9),'1N5228':(3.9,9),'1N5236':(7.5,30),'1N5240':(10,60),'1N5233':(6,40),'1N938 9V':(9,100),'1N938':(9,100)}
    noise='0'; lamp_r=700; lamp_ldr=50e3; ujt_k=.05; ujt_c='5u'; opto_k=10e3; tap_k=40e3; opto_tau=.02 # photoresistor: ohms at 1 mA and time constant in s
    def __init__(s,fn):
        t=parse(open(fn).read()); s.nets={}; s.pin={}; s.val={}; s.lib={}
        for c in g(g(t,'components')[0],'comp'):
            r=st(g(c,'ref')[0][1]); s.val[r]=st(g(c,'value')[0][1]); s.lib[r]=st(g(g(c,'libsource')[0],'part')[0][1])
        for n in g(g(t,'nets')[0],'net'):
            nm=st(g(n,'name')[0][1]); s.nets[nm]=[(st(g(a,'ref')[0][1]),st(g(a,'pin')[0][1])) for a in g(n,'node')]
        for i,(nm,ps) in enumerate(s.nets.items()):
            for p in ps: s.pin[p]={'GND':'0','GNDPWR':'0','SUPPLY GND':'0','SUPPLY GNDPWR':'0'}.get(nm,'n%d'%i)
        s.rail={nm:s.pin[ps[0]] if ps else 'n%d'%i for i,(nm,ps) in enumerate(s.nets.items())}
    probe=set(); ttl=False # True: gates, flip-flops, counters, registers and decoders as digital models with TTL/DTL inputs and outputs
    def digital(s,r,o,adc):
        """digital model of chip r; each input net gets one A/D bridge (1.45 V) and the input current of the package"""
        l,v=s.lib[r],s.val[r]; vc=s.pin.get((r,'14')) if (r,'7') in s.pin and (r,'14') in s.pin and l not in('MC7493P','MC8328P','MC4007P','MC8301P') else s.pin.get((r,'5' if l=='MC7493P' else '16')); n_=[0]
        vc=s.pin.get((r,{'MC7492P':'5','MC7490P':'5','AM93L01':'16','AM9312':'16','AM93L18':'16','MK1007P':'16','MC4035P':'4','SP384A':'1'}.get(l)),vc)
        LIB=('74LS02','MC1810P','74LS00','74LS08','74LS32','74LS04','MC7474P','MC7493P','MC8328P','MC8301P','MC4007P','MC7492P','MC7490P','MC838P','AM93L01','AM9312','AM93L18','MK1007P','MC1800P','MC4035P','MC4012P','MC852PS','SP384A'); OUTS={'MC7492P':'12 11 9 8','MC7490P':'12 9 8 11','MC838P':'4 11 9 6','AM93L01':'13 12 11 10 9 3 4 5 6 7','AM9312':'15 14','AM93L18':'9 7 6','MK1007P':'13 7 4 1','MC1800P':'8 6','MC4035P':'14 12 11 9','MC4012P':'9 6 4 2','MC852PS':'6 5 8 9','SP384A':'3 8 14 13','74LS02':'1 4 10 13','MC1810P':'3 6 8 11','74LS00':'3 6 8 11','74LS08':'3 6 8 11','74LS32':'3 6 8 11','74LS04':'2 4 6 8 10 12','MC7474P':'5 6 8 9','MC7493P':'12 9 8 11','MC8328P':'14 15 2 3','MC8301P':'13 12 11 10 9 3 4 5 6 7','MC4007P':'4 3 2 1 12 13 14 15'}
        if not hasattr(s,'_pure'): # nets with one output and logic inputs only stay digital; an analog copy is made for the nets in s.probe
            s._pure={s.pin[ps[0]] for ps in s.nets.values() if len(ps)>1 and all(s.lib[a] in LIB for a,b in ps) and sum(b in OUTS[s.lib[a]].split() for a,b in ps)==1}
        pure=s._pure
        def I(p):
            n=s.pin[r,str(p)]
            if n=='0': return 'dlow'
            if n==s.rail.get('+5V') or [1 for k,ps in s.nets.items() if (r,str(p)) in ps and len(ps)==1]: return 'dhigh' # tied to +5 V, or open
            if n in pure: return f'd_{n}'
            if n not in adc: adc.add(n); o.append(f'AIN{n} [{n}] [d_{n}] ADT')
            n_[0]+=1
            if l=='SP384A': o.extend([f'RIN{r}_{n_[0]} {n} 0 18k',f'DKN{r}_{n_[0]} 0 {n} DTT']); return f'd_{n}' # Utilogic input: takes up to 0.18 mA when high (assumed), clamped at 0 V
            o.extend([f'RIN{r}_{n_[0]} {vc} fi{r}_{n_[0]} 6k',f'DIN{r}_{n_[0]} fi{r}_{n_[0]} {n} DTT',f'DKN{r}_{n_[0]} 0 {n} DTT']); return f'd_{n}'
        def Q(d,p,oc=False):
            y=s.pin.get((r,str(p)))
            if not y or not [1 for nm,ps in s.nets.items() if (r,str(p)) in ps and len(ps)>1]: return
            if y in pure:
                o.append(f'AB{r}_{p} {d} d_{y} DBUF')
                if y not in s.probe: return
            x=f'{r}_{p}'; ttl=v[:4] in('MC74','MC83','MC40','SP38'); o.extend([f'AQ{x} [{d}] [q{x}] DACB',f'BQ{x} {y} 0 I=(1-V(q{x}))*50m*tanh(V({y})/.4)',f'CQ{x} {y} 0 10p']+([] if oc else [f'RQ{x} {vc} e{x} 130',f'DR{x} e{x} g{x} DTT',f'DQ{x} g{x} {y} DTT'] if ttl else [f'RQ{x} {vc} {y} 2k']))
        N=lambda x:f'dn{r}_{x}'
        def G(kind,ins,x): o.append(f'AG{r}_{x} [{" ".join(ins)}] {N(x)} D{kind}'); return N(x)
        def INV(d,x): o.append(f'AG{r}_{x} {d} {N(x)} DINV'); return N(x)
        G2={'74LS02':('NOR',((2,3,1),(5,6,4),(8,9,10),(11,12,13))),'MC1810P':('NOR',((1,2,3),(4,5,6),(9,10,8),(12,13,11))),'74LS00':('NAND',((1,2,3),(4,5,6),(9,10,8),(12,13,11))),'74LS08':('AND',((1,2,3),(4,5,6),(9,10,8),(12,13,11))),'74LS32':('OR',((1,2,3),(4,5,6),(9,10,8),(12,13,11)))}
        if l in G2:
            for a,b,y in G2[l][1]:
                if (r,str(y)) in s.pin: Q(G(G2[l][0],[I(a),I(b)],y),y)
        elif l=='74LS04':
            for a,y in((1,2),(3,4),(5,6),(9,8),(11,10),(13,12)):
                if (r,str(y)) in s.pin: Q(INV(I(a),y),y,v=='MC1820P')
        elif l=='MC7474P':
            for d,c,st_,rs,q_,qn in((2,3,4,1,5,6),(12,11,10,13,9,8)): o.append(f'AF{r}_{q_} {I(d)} {I(c)} {INV(I(st_),st_)} {INV(I(rs),rs)} {N(q_)} {N(qn)} DFF0'); Q(N(q_),q_); Q(N(qn),qn)
        elif l=='MC7493P':
            rs=G('AND',[I(2),I(3)],'r'); ck=None
            for i,(c,y) in enumerate(((14,12),(1,9),(None,8),(None,11))):
                if c:
                    if 'unconnected' in [k for k,ps in s.nets.items() if (r,str(c)) in ps][0]: continue
                    ck=INV(I(c),f'c{c}')
                o.append(f'AF{r}_{y} {N(f"b{y}")} {ck} dlow {rs} {N(y)} {N(f"b{y}")} DFF0'); ck=N(f'b{y}'); Q(N(y),y)
        elif l=='MC8328P':
            ck=I(9); rs=INV(I(1),'r')
            for d,q_,qn in((11,14,15),(6,3,2)):
                p=I(d)
                for i in range(1,9): o.append(f'AF{r}_{q_}_{i} {p} {ck} dlow {rs} {N(f"{q_}s{i}")} {N(f"{q_}t{i}")} DFF0'); p=N(f'{q_}s{i}')
                Q(p,q_); Q(N(f'{q_}t8'),qn)
        elif l in('MC8301P','AM93L01'):
            x=[I(p) for p in(15,14,1,2)]; b=[INV(d,f'i{i}') for i,d in enumerate(x)]
            for i,y in enumerate((13,12,11,10,9,3,4,5,6,7)): Q(G('NAND',[x[j] if i>>j&1 else b[j] for j in range(4)],y),y)
        elif l=='MC4007P':
            for a,b_,e,ys in((6,7,5,(4,3,2,1)),(10,9,11,(12,13,14,15))):
                x=[I(a),I(b_)]; b=[INV(d,f'i{e}{i}') for i,d in enumerate(x)]; en=INV(I(e),f'e{e}')
                for i,y in enumerate(ys): Q(G('NAND',[x[j] if i>>j&1 else b[j] for j in(0,1)]+[en],y),y)
        elif l in('MC7492P','MC7490P','MC838P'): # ripple counters, falling edge
            def T(y,ck,rs): o.append(f'AF{r}_{y} dhigh dhigh {ck} dlow {rs} {N(y)} {N(f"b{y}")} JK0')
            def J(y,j,ck,rs): o.append(f'AF{r}_{y} {j} dhigh {ck} dlow {rs} {N(y)} {N(f"b{y}")} JK0')
            if l=='MC7492P': rs=G('AND',[I(6),I(7)],'r'); c=INV(I(1),'c1'); T(12,INV(I(14),'c14'),rs); J(11,N('b9'),c,rs); J(9,N('11'),c,rs); T(8,N('b9'),rs)
            elif l=='MC7490P': rs=G('AND',[I(2),I(3)],'r'); c=INV(I(1),'c1'); T(12,INV(I(14),'c14'),rs); J(9,N('b11'),c,rs); T(8,N('b9'),rs); J(11,G('AND',[N('9'),N('8')],'j'),c,rs)
            else: T(4,INV(I(1),'c1'),'dlow'); J(11,N('b6'),N('b4'),'dlow'); T(9,N('b11'),'dlow'); J(6,G('AND',[N('11'),N('9')],'j'),N('b4'),'dlow')
            for y in OUTS[l].split(): Q(N(y),y)
        elif l=='AM9312':
            x=[I(p) for p in(11,12,13)]; b=[INV(d,f'i{i}') for i,d in enumerate(x)]; en=INV(I(10),'e')
            a=[G('AND',[I(p),en]+[x[j] if i>>j&1 else b[j] for j in range(3)],f'a{p}') for i,p in enumerate((1,2,3,4,5,6,7,9)) if [1 for k,ps in s.nets.items() if (r,str(p)) in ps and len(ps)>1]]
            Q(G('OR',a,'z'),15); Q(G('NOR',a,'zn'),14)
        elif l=='AM93L18': # priority encoder, everything active low
            i={n:INV(I(p),f'i{n}') for n,p in((7,4),(6,3),(5,2),(4,1),(3,13),(2,12),(1,11))}; b={n:INV(i[n],f'b{n}') for n in i}; en=INV(I(5),'e')
            A=lambda *x:G('AND',list(x)+[en],'t%d'%len(o))
            Q(G('NOR',[A(i[k]) for k in(7,6,5,4)],'y2'),6); Q(G('NOR',[A(i[7]),A(i[6]),A(i[3],b[5],b[4]),A(i[2],b[5],b[4])],'y1'),7); Q(G('NOR',[A(i[7]),A(i[5],b[6]),A(i[3],b[4],b[6]),A(i[1],b[2],b[4],b[6])],'y0'),9)
        elif l=='MK1007P': # four shift registers of 80 bits, falling edge
            ck=INV(I(11),'c')
            for d,q_ in((15,13),(10,7),(6,4),(3,1)):
                p=I(d)
                for i in range(1,81): o.append(f'AF{r}_{q_}_{i} {p} {ck} dlow dlow {N(f"{q_}s{i}")} {N(f"{q_}t{i}")} DFF0'); p=N(f'{q_}s{i}')
                Q(p,q_)
        elif l=='MC1800P':
            for a,y in(((9,10,11,12,13),8),((5,4,3,2,1),6)):
                if (r,str(y)) in s.pin: Q(G('NAND',[I(p) for p in a],y),y)
        elif l=='MC4035P': # latch, follows while pin 2 is high, open collector (assumed)
            for d,y in((1,14),(3,12),(5,11)): o.append(f'AF{r}_{y} {I(d)} {I(2)} dlow dlow {N(y)} {N(f"b{y}")} DLAT'); Q(N(y),y,True)
        elif l=='MC4012P': # shift register, falling edge
            ck=INV(I(12),'c'); p=I(10)
            for y in(9,6,4,2): o.append(f'AF{r}_{y} {p} {ck} dlow dlow {N(y)} {N(f"b{y}")} DFF0'); p=N(y); Q(p,y)
        elif l=='MC852PS':
            ck=INV(I(1),'c')
            for j_,k_,st_,q_,qn in((3,2,4,6,5),(11,12,10,8,9)): o.append(f'AF{r}_{q_} {I(j_)} {I(k_)} {ck} {INV(I(st_),st_)} dlow {N(q_)} {N(qn)} JK0'); Q(N(q_),q_); Q(N(qn),qn)
        elif l=='SP384A':
            for a,b,y in((4,5,3),(6,7,8),(9,10,14),(11,12,13)):
                if (r,str(y)) in s.pin: Q(G('OR',[I(a),I(b)],y),y)
        else: return False
        return True
    def check(s,expected):
        """expected: one net per line, e.g. 'R1 C2 IC1.3'. Pins are only needed where they matter."""
        pinned=lambda r:not re.match(r'(R|C|J|S)\d',r)
        exp=[set(l.split()) for l in expected.strip().splitlines() if l.strip()]
        keep={re.sub(r'\..*','',p) for e in exp for p in e if '.' in p}
        got={frozenset(f'{r}.{p}' if (pinned(r) or r in keep) else r for r,p in v) for k,v in s.nets.items() if not k.startswith('unconnected') and len(v)>1}
        exp={frozenset(e) for e in exp}
        print(f'{len(got)} nets in KiCad, {len(exp)} expected, {len(s.val)} parts, {sum(k.startswith("unconnected") for k in s.nets)} unused pins')
        for e in got-exp: print('  only KiCad:  ',*sorted(e))
        for e in exp-got: print('  only by hand:',*sorted(e))
        return got==exp
    def spice(s,pots={},switch={},skip=(),taper=None):
        """pots: ref -> 0..1 (1 = wiper at pin 1); switch: ref -> closed contact pin ('1'/'3') or True/False"""
        num=lambda v:float(re.match(r'[\d.]*\d|\.\d+',v)[0])*{'k':1e3,'M':1e6,'p':1e-12,'u':1e-6,'n':1e-9}.get((re.match(r'[\d.]+\s*([kMpun]?)',v)[1]),1)
        P=lambda r,p:s.pin[r,str(p)]; o=[]; k=0; adc=set()
        for r,l in s.lib.items():
            if r in skip: continue
            if s.ttl and s.digital(r,o,adc): continue
            v=s.val[r]
            if l=='L': o.append(f'{r} {P(r,1)} {P(r,2)} {num(v)}')
            elif l=='R_US' or l in('C','C_Polarized'): o.append(f'{"R" if l=="R_US" and r[0]!="R" else ""}{r} {P(r,1)} {P(r,2)} {num(v)}')
            elif l=='R_Potentiometer_US':
                f=pots.get(r,.5); R=num(re.search(r'[\d.]+[kM]?',v)[0]); o+=[f'{r}a {P(r,1)} {P(r,2)} {R*(1-f)+1}',f'{r}b {P(r,2)} {P(r,3)} {R*f+1}']
            elif l in('D','LED'): o.append(f'{"" if r[0]=="D" else "D"}{r} {P(r,2)} {P(r,1)} {"DL" if l=="LED" else "DK" if v.startswith("MBR") else "DP" if v.startswith("1N4") and len(v)==6 and v[3] in "07" else "DS"}')
            elif l=='Q_PNP_EBC': o.append(f'{r} {P(r,3)} {P(r,2)} {P(r,1)} QP')
            elif l=='Q_NPN_EBC': o.append(f'{r} {P(r,3)} {P(r,2)} {P(r,1)} QN')
            elif l=='SW_SPST': o.append(f'R{r} {P(r,1)} {P(r,2)} {.1 if switch.get(r) else 1e12}')
            elif l=='SW_SPDT':
                for c in '13': o.append(f'RW{r}{c} {P(r,2)} {P(r,c)} {.1 if switch.get(r,"3")==c else 1e12}')
            elif l=='Lamp': o.append(f'R{r} {P(r,1)} {P(r,2)} 500')
            elif l=='D_Zener': # soft-knee zener: I = 20 mA * (V/Vz)^n
                bv,n_=s.zener.get(v,(5.1,20)); a,c=P(r,2),P(r,1); o+=[f'D{r}z {a} {c} DS',f'B{r} {c} {a} I=20m*pow(min(1.3,max(0,V({c},{a}))/{bv}),{n_})']
            elif l in('uA741','uA741N','LF356','RC4136','TL072'):
              for p,m,q in(((3,2,6),) if l[0] in 'uL' else ((3,2,1),(5,6,7)) if l[0]=='T' else ((2,1,3),(5,6,4),(9,8,10),(13,14,12))):
                if (r,str(q)) not in s.pin: continue
                k+=1; p,m,q=P(r,p),P(r,m),P(r,q); vp,vn={'RC4136':('11','7'),'TL072':('8','4')}.get(l,('7','4'))
                hi,lo=(f"V({P(r,vp)})-1.5",f'V({P(r,vn)})+1.5') if (r,vp) in s.pin else ('13.5','-13.5'); gm,im=(126,50) if v=='LM341' else (63,35) if v[:5]=='TL062' else (314,120) if l=='LF356' else (62.8,25) if v[:6]=='MC1456' else (62.8,5) if l[0]=='u' else (188,130) if l[0]=='T' else (188,17)
                o+=[f'BO{k} 0 x{k} I={im}u*tanh({gm}u*(V({p})-V({m}))/{im}u)-1m*max(0,V(x{k})-({hi}))-1m*min(0,V(x{k})-({lo}))',f'CO{k} x{k} 0 10p',f'RY{k} x{k} 0 3.2g',f'EO{k} y{k} 0 x{k} 0 1',f'RZ{k} y{k} {q} 75']
            elif l=='LM301A': # two stages, so that the network between pins 1 and 8 and the clamp at pin 8 act as they do in the IC
                p,m,q,c1,c8=(P(r,x) for x in(3,2,6,1,8)); o+=[f'BO{r} {c1} 0 I=15u*tanh(190u*(V({p})-V({m}))/15u)',f'RY{r} {c1} 0 2meg',f'CY{r} {c1} 0 1p',f'B2{r} {c8} 0 I=300u*tanh(2m*V({c1})/300u)+1m*max(0,V({c8})-13)+1m*min(0,V({c8})+13)',f'R8{r} {c8} 0 1meg',f'C8{r} {c8} 0 2p',f'EO{r} y{r} 0 {c8} 0 1',f'RZ{r} y{r} {q} 75']
            elif 'NJFET_SDG' in l: o.append(f'J{r} {P(r,2)} {P(r,3)} {P(r,1)} J{v.split()[0]}')
            elif 'PJFET_SDG' in l: o.append(f'J{r} {P(r,2)} {P(r,3)} {P(r,1)} JP{v.split()[0]}')
            elif l=='MC1494L': # multiplier: output current = 2 Ix Iy / I1; Ix, Iy = half the difference of the currents out of the pins for RX and RY, limited to I1
                y,x,ox,oy=P(r,9),P(r,10),P(r,13),P(r,6); o+=[f'B{n}{r} {n}{r}a 0 V=V({s_})-0.7\nV{n}{r} {n}{r}a {n}{r}b 0\nRE{n}{r} {n}{r}b {P(r,pin)} 1' for n,s_,pin in(('A',ox,12),('B',x,11),('C',oy,7),('D',y,8))]
                o+=[f'VP{r} p{r} 0 4.3',f'RP{r} p{r} {P(r,2)} 20',f'VM{r} m{r} 0 -4.3',f'RM{r} m{r} {P(r,4)} 20',f'RI{r} {P(r,1)} q{r} 1',f'VI{r} q{r} 0 -8',f'BX{r} x{r} 0 V=tanh((i(VB{r})-i(VA{r}))/2/533u)',f'BY{r} yy{r} 0 V=tanh((i(VD{r})-i(VC{r}))/2/533u)',f'BO{r} 0 {P(r,14)} I=1.066m*V(x{r})*V(yy{r})',f'RO{r} {P(r,14)} 0 800k']+[f'RB{r}{k_} {k_} 0 1meg' for k_ in(x,y)]
            elif l=='74LS00': # DTL gate: 6k pull-up, saturating output
                for a,b,y in((1,2,3),(4,5,6),(10,9,8),(13,12,11)):
                    if (r,str(y)) not in s.pin: continue
                    k+=1; a,b,y=P(r,a),P(r,b),P(r,y); o+=[f'RG{k} {P(r,14)} {y} 6k',f'CG{k} {y} 0 20p',f'BA{k} g{k} 0 V=0.25*(1+tanh(8*(V({a})-1.4)))*(1+tanh(8*(V({b})-1.4)))',f'RA{k} g{k} h{k} 1k',f'CA{k} h{k} 0 20p',f'BG{k} {y} 0 I=V(h{k})*V({y})/40',f'DA{k} f{k} {a} DS',f'DB{k} f{k} {b} DS',f'RF{k} {P(r,14)} f{k} 3.75k']
            elif l in('74LS03','MC1810P'): # open-collector DTL NAND, or DTL NOR with a 6k pull-up
                for a,b,y in((1,2,3),(4,5,6),(10,9,8),(13,12,11)):
                    if (r,str(y)) not in s.pin: continue
                    k+=1; a,b,y=P(r,a),P(r,b),P(r,y); hi=lambda n:f'0.5*(1+tanh(8*(V({n})-1.4)))'; nor=l=='MC1810P'
                    o+=[f'BA{k} g{k} 0 V='+(f'1-(1-{hi(a)})*(1-{hi(b)})' if nor else f'{hi(a)}*{hi(b)}'),f'RA{k} g{k} h{k} 1k',f'CA{k} h{k} 0 50p',f'CG{k} {y} 0 50p',f'BG{k} {y} 0 I=V(h{k})*V({y})/100',f'DA{k} f{k} {a} DS',f'DB{k} {"e" if nor else "f"}{k} {b} DS',f'RF{k} {P(r,14)} f{k} 3.75k']+([f'RH{k} {P(r,14)} e{k} 3.75k',f'RG{k} {P(r,14)} {y} 6k'] if nor else [])
            elif l in('L','L_Iron'): o.append(f'L{r} {P(r,1)} {P(r,2)} {num(v) if v[0].isdigit() else 10e-6}')
            elif l in('4049','4009'): # CMOS inverters, supply from pin 1
                for a,y in((3,2),(5,4),(7,6),(9,10),(11,12),(14,15)):
                    if (r,str(y)) not in s.pin: continue
                    k+=1; vd=P(r,1); a,y=P(r,a),P(r,y); o+=[f'BI{k} i{k} 0 V=V({vd})*0.5*(1-tanh(4*(V({a})-V({vd})/2)))',f'RI{k} i{k} o{k} 1k',f'CI{k} o{k} 0 50p',f'EI{k} e{k} 0 o{k} 0 1',f'RQ{k} e{k} {y} 300',*([f'DP{k} {a} {vd} DS'] if l=='4049' else []),f'DN{k} 0 {a} DS']
            elif l=='Fuse': o.append(f'R{r} {P(r,1)} {P(r,2)} .02')
            elif l=='D_Bridge_+-AA': p,m,x,y=(P(r,i) for i in(1,2,3,4)); o+=[f'DA{r} {x} {p} DP',f'DB{r} {y} {p} DP',f'DC{r} {m} {x} DP',f'DD{r} {m} {y} DP']
            elif l=='OPTO_LAMP': # small lamp and photoresistor: lamp_r ohms; lamp_ldr ohms at 5 V, falling with the 4th power of the voltage (assumed)
                a,kk,x,y=(P(r,i) for i in(1,2,3,5)); o+=[f'RL{r} {a} {kk} {s.lamp_r}',f'BI{r} 0 g{r} I=pwr(abs(V({a},{kk}))/5,4)',f'RG{r} g{r} 0 1',f'CG{r} g{r} 0 {s.opto_tau}',f'BA{r} {x} {y} I=V({x},{y})/(200+1/(max(0,V(g{r}))/{s.lamp_ldr}+1e-8))']
            elif l=='OPTO':
                a,kk,x,y=(P(r,i) for i in(1,2,3,5)); o+=[f'D{r} {a} l{r} DL',f'VL{r} l{r} {kk} 0',f'BI{r} 0 g{r} I=max(0,i(VL{r})*1000)',f'RG{r} g{r} 0 1',f'CG{r} g{r} 0 {s.opto_tau}',f'BA{r} {x} {y} I=V({x},{y})/(50+{s.opto_k}/(max(0,V(g{r}))+.001))']
            elif l=='LF13331': # normally open analog switches, 150 ohms when the control pin is above 1.4 V
                for c,a,b in((1,2,3),(8,6,7),(9,10,11),(16,15,14)):
                    if (r,str(a)) not in s.pin: continue
                    k+=1; a,b,c=P(r,a),P(r,b),P(r,c); o+=[f'BSWX{k} {a} {b} I=V({a},{b})*(1e-11+3.33m*(1+tanh(20*(V({c})-1.4))))',f'RCTL{k} {c} 0 1g']
            elif l=='74LS05': # open-collector inverters with an ideal (CMOS-like) input
                for a,y in((3,4),(5,6),(9,8),(11,10)):
                    if (r,str(y)) not in s.pin: continue
                    k+=1; o.append(f'BINV{k} {P(r,y)} 0 I=V({P(r,y)})*(1e-9+20m*(1+tanh(20*(V({P(r,a)})-1.4))))')
            elif l=='TL064':
                for p,m,q in((3,2,1),(5,6,7),(10,9,8),(12,13,14)):
                    if (r,str(q)) not in s.pin: continue
                    k+=1; p,m,q=P(r,p),P(r,m),P(r,q); o+=[f'BO{k} 0 x{k} I=35u*tanh(63u*(V({p})-V({m}))/35u)-1m*max(0,V(x{k})-(V({P(r,4)})-1.5))-1m*min(0,V(x{k})-(V({P(r,11)})+1.5))',f'CO{k} x{k} 0 10p',f'RY{k} x{k} 0 100meg',f'EO{k} y{k} 0 x{k} 0 1',f'RZ{k} y{k} {q} 200']
            elif l=='Q_NUJT_BEB': # unijunction transistor: 7k between the bases, trigger at 73 %; the emitter current opens the lower part
                b2,e,b1=(P(r,i) for i in(1,2,3)); o+=[f'R2{r} {b2} m{r} 1.9k',f'RE{r} {e} e{r} 5',f'D{r} e{r} d{r} DS',f'V{r} d{r} m{r} 0',f'CM{r} m{r} {b1} 100p',f'BI{r} 0 c{r} I=tanh(i(V{r})*100)',f'RC{r} c{r} 0 1',f'CC{r} c{r} 0 {s.ujt_c}',f'BB{r} m{r} {b1} I=V(m{r},{b1})*(196u+50m*V(c{r})*V(c{r})/({s.ujt_k}+abs(V(c{r}))))']
            elif l=='uA749': # taken as an ordinary op amp of about 1.5 MHz with a 200 ohm output
                for p,m,q,x1,x2 in((5,6,1,3,4),(9,8,13,10,11)):
                    k+=1; p,m,q=P(r,p),P(r,m),P(r,q); o+=[f'BO{k} 0 x{k} I=30u*tanh(94u*(V({p})-V({m}))/30u)-1m*max(0,V(x{k})-13.5)-1m*min(0,V(x{k})+13.5)',f'CO{k} x{k} 0 10p',f'RY{k} x{k} 0 200meg',f'EO{k} y{k} 0 x{k} 0 1',f'RZ{k} y{k} {q} 200',f'RX{k} {P(r,x1)} 0 1meg',f'RW{k} {P(r,x2)} 0 1meg']
            elif l=='CA3080': # output current = bias current * tanh(Vin / 52 mV)
                p,m,q,b,vn=(P(r,x) for x in(3,2,6,5,4)); o+=[f'D{r} {b} b{r} DS',f'VB{r} b{r} {vn} 0',f'BO{r} 0 {q} I=max(0,i(VB{r}))*tanh((V({p})-V({m}))/52m)-1m*max(0,V({q})-V({P(r,7)})+1)-1m*min(0,V({q})-V({vn})-1)']
            elif l=='4016':
                for a,b,c in((1,2,13),(4,3,5),(8,9,6),(11,10,12)):
                    a,b,c=(s.pin.get((r,str(x))) for x in(a,b,c))
                    if not(a and b and c) or 'unconnected' in c: continue
                    k+=1; o+=[f'BSWX{k} {a} {b} I=V({a},{b})*(1e-12+1.25m*(1+tanh(4*(V({c})-(V({P(r,14)})+V({P(r,7)}))/2))))',f'RCTL{k} {c} 0 1g']
            elif l=='4001': # CMOS NOR gates with the protection network at the inputs (about 1.5k and two diodes)
                vd=P(r,14)
                for a,b,y in((1,2,3),(5,6,4),(8,9,10),(12,13,11)):
                    k+=1; a,b,y=P(r,a),P(r,b),P(r,y); o+=[f'BI{k} i{k} 0 V=V({vd})*0.25*(1-tanh(4*(V({a})-V({vd})/2)))*(1-tanh(4*(V({b})-V({vd})/2)))',f'RI{k} i{k} o{k} 1k',f'CI{k} o{k} 0 50p',f'EI{k} e{k} 0 o{k} 0 1',f'RQ{k} e{k} {y} 400']+[f'RC{w}{k} {x} c{w}{k} 1.5k\nD{w}{k} c{w}{k} {vd} DS\nD{w}N{k} 0 c{w}{k} DS' for w,x in(('PA',a),('PB',b))]
            elif l=='CD4030B': # CMOS exclusive-OR gates with protection diodes at the inputs
                vd=P(r,14)
                for a,b,y in((1,2,3),(5,6,4),(8,9,10),(12,13,11)):
                    if (r,str(y)) not in s.pin: continue
                    k+=1; a,b,y=P(r,a),P(r,b),P(r,y); o+=[f'BI{k} i{k} 0 V=V({vd})*0.5*(1-tanh(4*(V({a})-V({vd})/2))*tanh(4*(V({b})-V({vd})/2)))',f'RI{k} i{k} o{k} 1k',f'CI{k} o{k} 0 50p',f'EI{k} e{k} 0 o{k} 0 1',f'RQ{k} e{k} {y} 400']+[f'D{w}{k} {x} {vd} DS\nD{w}N{k} 0 {x} DS' for w,x in(('PA',a),('PB',b)) if x!='0']
            elif l in('CD4006B','CD4015B','4013'):
                vd=P(r,16 if l=='CD4015B' else 14); q=lambda x:'d'+r+'_'+str(x)
                def din(x,inv=False): o.extend([f'BN{r}_{x} {q(x)}a 0 V={"1-" if inv else ""}V({P(r,x)})/V({vd})',f'AN{r}_{x} [{q(x)}a] [{q(x)}] ADCB']); return q(x)
                def dout(d,x):
                    if (r,str(x)) in s.pin and 'unconnected' not in P(r,x): o.extend([f'AO{r}_{x} [{d}] [{q(x)}b] DACB',f'BO{r}_{x} {q(x)}c 0 V=V({q(x)}b)*V({vd})',f'RO{r}_{x} {q(x)}c {P(r,x)} 400'])
                o.append(f'APD{r} {q("z")} PDN')
                if l=='4013':
                    for d,c,s_,r_,y,yb in((5,3,6,4,1,2),(9,11,8,10,13,12)):
                        o.append(f'AF{r}_{y} {din(d)} {din(c)} {din(s_)} {din(r_)} {q(y)}q {q(yb)}q DFF0'); dout(f'{q(y)}q',y); dout(f'{q(yb)}q',yb)
                else: # 4006 shifts on the falling edge, 4015 on the rising edge; outputs given as (stage, pin)
                    for c,d,n,out in ([(3,6,5,((4,8),(5,9))),(3,5,4,((4,10),)),(3,4,5,((4,11),(5,12))),(3,1,4,((4,13),))] if l=='CD4006B' else [(9,7,4,((1,5),(2,4),(3,3),(4,10))),(1,15,4,((1,13),(2,12),(3,11),(4,2)))]):
                        ck=q(c) if l=='CD4006B' and d!=6 else din(c,l=='CD4006B'); prev=din(d)
                        for i in range(1,n+1): o.append(f'AF{r}_{d}_{i} {prev} {ck} {q("z")} {q("z")} {q(d)}s{i} {q(d)}t{i} DFF0'); prev=f'{q(d)}s{i}'
                        for i,x in out: dout(f'{q(d)}s{i}',x)
            elif l=='74LS04': # DTL inverters: 6k pull-up, saturating output
                for a,y in((1,2),(3,4),(5,6),(9,8),(11,10),(13,12)):
                    if (r,str(y)) not in s.pin: continue
                    k+=1; vc=P(r,14); a,y=P(r,a),P(r,y); o+=[f'RG{k} {vc} {y} 6k',f'CG{k} {y} 0 20p',f'BA{k} g{k} 0 V=0.5*(1+tanh(8*(V({a})-1.4)))',f'RA{k} g{k} h{k} 1k',f'CA{k} h{k} 0 20p',f'BG{k} {y} 0 I=V(h{k})*V({y})/40',f'DA{k} f{k} {a} DS',f'RF{k} {vc} f{k} 3.75k']
            elif l=='MC852P_DIP': # the same flip-flops with a common clock at pin 1 and the pin numbers of the package
                vc=P(r,14); o+=[f'APD{r} d{r}z PDN',f'RT{r} {vc} {P(r,1)} 4k',f'BT{r} d{r}ta 0 V=1-0.5*(1+tanh(8*(V({P(r,1)})-1.4)))',f'AT{r} [d{r}ta] [d{r}t] ADCB']
                for h,(j_,k_,q_,n_) in enumerate(((3,2,6,5),(11,12,8,9))):
                    d=f'd{r}{h}'
                    for x,pn in(('j',j_),('k',k_)): n=P(r,pn); o+=[f'RI{d}{x} {vc} {n} 8k',f'BI{d}{x} {d}{x}a 0 V=0.5*(1+tanh(8*(V({n})-1.4)))',f'AI{d}{x} [{d}{x}a] [{d}{x}] ADCB']
                    o.append(f'AF{d} {d}j {d}k d{r}t d{r}z d{r}z {d}q {d}n JK0')
                    for x,pn in(('q',q_),('n',n_)): n=P(r,pn); o+=[f'AO{d}{x} [{d}{x}] [{d}{x}b] DACB',f'RO{d}{x} {vc} {n} 6k',f'CO{d}{x} {n} 0 20p',f'BO{d}{x} {n} 0 I=V({n})/15*(1-V({d}{x}b))']
            elif l=='MC852P': # JK flip-flops that change on the falling edge; S low sets Q high; open inputs count as high
                vc=P(r,14)
                for h in '12':
                    if (r,h+'T') not in s.pin: continue
                    q=lambda x:f'd{r}{h}{x}'; o.append(f'APD{r}{h} {q("z")} PDN')
                    for x,inv in(('J',0),('T',1),('K',0),('S',1)): n=P(r,h+x); o+=[f'RI{r}{h}{x} {vc} {n} 8k',f'BI{r}{h}{x} {q(x)}a 0 V={"1-" if inv else ""}0.5*(1+tanh(8*(V({n})-1.4)))',f'AI{r}{h}{x} [{q(x)}a] [{q(x)}] ADCB']
                    o.append(f'AF{r}{h} {q("J")} {q("K")} {q("T")} {q("S")} {q("z")} {q("Q")} {q("QN")} JK0')
                    for x in('Q','QN'): n=P(r,h+x); o+=[f'AO{r}{h}{x} [{q(x)}] [{q(x)}b] DACB',f'RO{r}{h}{x} {vc} {n} 6k',f'CO{r}{h}{x} {n} 0 20p',f'BO{r}{h}{x} {n} 0 I=V({n})/15*(1-V({q(x)}b))']
            elif l=='NE556':
                vd=P(r,14)
                for ds,th,cv,rs,y,tr in((1,2,3,4,5,6),(13,12,11,10,9,8)):
                    if (r,str(y)) not in s.pin: continue
                    k+=1; ds,th,cv,y,tr=(P(r,x) for x in(ds,th,cv,y,tr)); o+=[f'RA{k} {vd} {cv} 5k',f'RB{k} {cv} 0 10k',f'BT{k} th{k} 0 V=0.5+20*(V({th})-V({cv}))',f'BG{k} tg{k} 0 V=0.5+20*(V({cv})/2-V({tr}))',f'AT{k} [th{k} tg{k}] [dt{k} dg{k}] ADCB',f'AP{k} dz{k} PDN',f'AL{k} dz{k} dz{k} dg{k} dt{k} dq{k} dn{k} DFF0',f'AO{k} [dq{k}] [aq{k}] DACB',f'BO{k} oq{k} 0 V=V(aq{k})*(V({vd})-1.5)',f'RO{k} oq{k} {y} 30',f'BD{k} {ds} 0 I=V({ds})*(1e-10+.05*(1-V(aq{k})))']
            elif l=='MM5837': o+=[f'VN{r} {r}n 0 {s.noise}',f'RN{r} {r}n {P(r,3)} 1k']
            elif l=='LF398H': # sample and hold: follows while pin 8 is 1.4 V above pin 7
                i,a,b,h,q=(P(r,x) for x in(3,8,7,6,5)); o+=[f'BH{r} 0 {h} I=5m*tanh(2*(V({i})-V({h})))*0.5*(1+tanh(20*(V({a})-V({b})-1.4)))-30p',f'EO{r} {r}o 0 {h} 0 1',f'RO{r} {r}o {q} 1',f'RC{r} {a} 0 1g',f'RD{r} {b} 0 1g']
            elif l=='LM3900': # current-differencing amplifiers: both inputs are diodes to 0 V, the output follows the difference of the two input currents
                for p,m,q in((1,6,5),(2,3,4),(13,8,9),(12,11,10)):
                    if (r,str(q)) not in s.pin or (r,str(m)) not in s.pin: continue
                    k+=1; p,m,q=P(r,p),P(r,m),P(r,q); o+=[f'DP{k} {p} dp{k} DNO',f'VP{k} dp{k} 0 0',f'DM{k} {m} dm{k} DNO',f'VM{k} dm{k} 0 0',f'BO{k} 0 x{k} I=30u*tanh((i(VP{k})-i(VM{k})+20n)*20/30u)-1m*max(0,V(x{k})-(V({P(r,14)})-1))-1m*min(0,V(x{k})-.1)',f'CO{k} x{k} 0 50p',f'RY{k} x{k} 0 100meg',f'EO{k} y{k} 0 x{k} 0 1',f'RZ{k} y{k} {q} 100']
            elif l=='LM311': p,m,q=P(r,2),P(r,3),P(r,7); o+=[f'BC{r} c{r} 0 V=0.5*(1-tanh(1000*(V({p})-V({m}))))',f'RC{r} c{r} e{r} 1k',f'CC{r} e{r} 0 100p',f'BQ{r} {q} {P(r,1)} I=50m*V(e{r})*tanh(V({q},{P(r,1)})/.2)',f'CQ{r} {q} 0 10p']
            elif l=='LM380': p,m,q,v=P(r,2),P(r,6),P(r,8),P(r,14); o+=[f'RP{r} {p} 0 150k',f'RM{r} {m} 0 150k',f'BO{r} o{r} 0 V=max(.5,min(V({v})-1,V({v})/2+50*(V({p})-V({m}))))',f'RO{r} o{r} {q} 1',f'RB{r} {P(r,1)} 0 25k']
            elif l in('4011','4012','4025'): # CMOS gates: two 4-input NANDs, four 2-input NANDs, three 3-input NORs
                vd=P(r,14)
                for *a,y in {'4011':((1,2,3),(5,6,4),(8,9,10),(12,13,11)),'4012':((2,3,4,5,1),(9,10,11,12,13)),'4025':((1,2,8,9),(3,4,5,6),(11,12,13,10))}[l]:
                    if (r,str(y)) not in s.pin: continue
                    k+=1; y=P(r,y); pr='*'.join((f"0.5*(1-tanh(4*(V({P(r,x)})-V({vd})/2)))" if l=='4025' else f"0.5*(1+tanh(4*(V({P(r,x)})-V({vd})/2)))") for x in a)
                    o+=[f'BI{k} i{k} 0 V=V({vd})*({pr if l=="4025" else "1-"+pr})',f'RI{k} i{k} o{k} 1k',f'CI{k} o{k} 0 50p',f'EI{k} e{k} 0 o{k} 0 1',f'RQ{k} e{k} {y} 400']
            elif l in('HEATER','NetTie_2'): pass
            elif l=='LM302': p,q=P(r,3),P(r,6); o+=[f'RI{r} {p} {r}a 10k',f'CI{r} {r}a 0 1p',f'EO{r} {r}b 0 {r}a 0 1',f'RO{r} {r}b {q} 2']
            elif l=='OPTO_TAP': # photoresistor: 80k at 1 mA in total, falling in proportion to the LED current, half on each side of the tap (assumed, see the document)
                a,kk,x,t,y=(P(r,i) for i in(1,2,3,4,5)); R=f'(50+{s.tap_k}/(max(1u,i(VL{r})*1000)+.002))'; o+=[f'D{r} {a} l{r} DL',f'VL{r} l{r} {kk} 0',f'BA{r} {x} {t} I=V({x},{t})/{R}',f'BB{r} {t} {y} I=V({t},{y})/{R}']
            elif l=='Transformer_1P_1S': o+=[f'LP{r} {P(r,1)} {P(r,2)} 2',f'LS{r} {P(r,4)} {P(r,3)} 400',f'K{r} LP{r} LS{r} 0.9995',f'RT{r} {P(r,2)} 0 10meg']
            elif l=='Transformer_1P_SS': o+=[f'LP{r} {P(r,1)} {P(r,2)} 10',f'LA{r} {P(r,5)} a{r} 27.6m',f'RA{r} a{r} {P(r,4)} .3',f'LB{r} {P(r,4)} b{r} 27.6m',f'RB{r} b{r} {P(r,3)} .3',f'K1{r} LP{r} LA{r} .999',f'K2{r} LP{r} LB{r} .999',f'K3{r} LA{r} LB{r} .999',f'RT{r} {P(r,2)} 0 10meg'] # 120 V to 12.6 V with centre tap
            elif l=='SW_DPDT_x2': # switch: the pair of closed contacts, for example '16'
                for c,m in(('1','2'),('3','2'),('4','5'),('6','5')): o.append(f'RW{r}{c} {P(r,m)} {P(r,c)} {.1 if c in switch.get(r,"16") else 1e12}')
            elif l=='SW_SP3T':
                for c in '124': o.append(f'RW{r}{c} {P(r,3)} {P(r,c)} {.1 if switch.get(r,"2")==c else 1e12}')
            elif l.startswith('Conn_'): pass
            else: raise SystemExit(f'no model for {r} {l}')
        if s.ttl: o+=['APDL dlow PDN','APUL dhigh PUP','.model PUP d_pullup','.model DLAT d_dlatch(ic=0 data_delay=15n enable_delay=15n)','.model DTT D(IS=2.6e-16 RS=5)','.model ADT adc_bridge(in_low=1.44 in_high=1.46 rise_delay=5n fall_delay=5n)','.model DBUF d_buffer(rise_delay=2n fall_delay=2n)','.model DINV d_inverter(rise_delay=15n fall_delay=15n)']+[f'.model D{x} d_{x.lower()}(rise_delay=15n fall_delay=15n)' for x in('AND','NAND','OR','NOR')]
        return o+['.option rshunt=1e12','.model ADCB adc_bridge(in_low=.45 in_high=.55)','.model DACB dac_bridge(out_low=0 out_high=1 t_rise=100n t_fall=100n)','.model PDN d_pulldown','.model JK0 d_jkff(ic=0 clk_delay=50n set_delay=50n reset_delay=50n)','.model DFF0 d_dff(ic=0 clk_delay=50n set_delay=50n reset_delay=50n)','.model JITS3285 NJF(VTO=-2.5 BETA=2m LAMBDA=.01 CGS=5p CGD=4p)','.model JITE4341 NJF(VTO=-3 BETA=.6m LAMBDA=.01 CGS=4p CGD=2p)','.model J2N4341 NJF(VTO=-4 BETA=.6m LAMBDA=.01 CGS=4p CGD=2p)','.model JFE5246 NJF(VTO=-2 BETA=1m LAMBDA=.01 CGS=4p CGD=2p)','.model J2N4340 NJF(VTO=-2 BETA=.6m LAMBDA=.01 CGS=4p CGD=2p)','.model J2N4392 NJF(VTO=-3 BETA=6m LAMBDA=.01 CGS=5p CGD=4p)','.model J2N4339 NJF(VTO=-1.2 BETA=.8m LAMBDA=.01 CGS=4p CGD=2p)','.model J2N3958 NJF(VTO=-2 BETA=.75m LAMBDA=.01 CGS=4p CGD=1p)','.model JP2N4342 PJF(VTO=-2.5 BETA=1.2m LAMBDA=.01 CGS=6p CGD=4p)','.model JITE4339 NJF(VTO=-1.2 BETA=.8m LAMBDA=.01 CGS=4p CGD=2p)','.model DS D(IS=1e-9 N=1.8 CJO=4p)','.model DNO D(IS=1e-15 N=1)','.model DL D(IS=1e-18 N=2)','.model DK D(IS=1e-6 N=1.05 RS=.05 CJO=300p)','.model DP D(IS=1e-9 N=1.8 RS=.05 CJO=30p)','.model QN NPN(BF=100 CJC=4p CJE=8p TF=1n)','.model QP PNP(BF=100 CJC=4p CJE=8p TF=1n)']
def ngspice(lines,fn,ctl,timeout=100):
    open(fn,'w').write('\n'.join(['* '+os.path.basename(fn)]+lines+['.control',*ctl,'.endc','.end'])+'\n')
    r=subprocess.run(['ngspice','-b',fn],capture_output=True,text=True,timeout=timeout); return r.stdout+r.stderr
