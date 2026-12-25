"""kisch: small KiCad 7 schematic writer. Coordinates are in units of 1.27 mm (50 mil), y down.
Symbols are copied from the KiCad libraries and embedded, so the files open anywhere."""
import re, os, uuid, math, json
U=1.27; LIB='/usr/share/kicad/symbols/'
NS=uuid.UUID('6ba7b810-9dad-11d1-80b4-00c04fd430c8')
def parse(s):
    st=[[]]
    for m in re.finditer(r'"((?:[^"\\]|\\.)*)"|([()])|([^\s()"]+)',s):
        q,p,a=m.groups()
        if p=='(': st.append([])
        elif p==')': x=st.pop(); st[-1].append(x)
        elif a is not None: st[-1].append(a)
        else: st[-1].append('"'+q+'"')
    return st[0][0]
def dump(x,ind=0):
    if not isinstance(x,list): return x
    if all(not isinstance(i,list) for i in x): return '('+' '.join(x)+')'
    return '('+''.join((('\n'+'  '*(ind+1)+dump(i,ind+1)) if isinstance(i,list) else (' ' if k else '')+i) for k,i in enumerate(x))+')'
_c={}
def q(s): return '"'+str(s).replace('\\','\\\\').replace('"','\\"').replace('\n','\\n')+'"'
def libsym(lib,name):
    if lib not in _c:
        _c[lib]={s[1].strip('"'):s for s in parse(open(LIB+lib+'.kicad_sym').read()) if isinstance(s,list) and s[0]=='symbol'}
    return json.loads(json.dumps(_c[lib][name]))
CUSTOM={}
def rename(s,old,new,pinmap):
    def f(x):
        if isinstance(x,list):
            if x and x[0]=='number' and pinmap: x[1]=q(pinmap[x[1].strip('"')])
            for i,v in enumerate(x):
                if isinstance(v,list): f(v)
                elif isinstance(v,str) and v.startswith('"'+old): x[i]=v.replace(old,new)
    f(s); return s
CUSTOM['Buchla200:RC4136']=rename(libsym('Amplifier_Operational','LM2902'),'LM2902','RC4136',
  {'1':'3','2':'1','3':'2','5':'5','6':'6','7':'4','8':'10','9':'8','10':'9','12':'13','13':'14','14':'12','4':'11','11':'7'})
def getsym(lid):
    l,n=lid.split(':')
    s=CUSTOM[lid] if lid in CUSTOM else libsym(l,n)
    s=json.loads(json.dumps(s)); s[1]=q(lid); return s
def pins(lid,unit):
    s=getsym(lid); out={}
    for x in s:
        if isinstance(x,list) and x[0]=='symbol':
            u=int(x[1].strip('"').split('_')[-2])
            if u in(0,unit):
                for p in x:
                    if isinstance(p,list) and p[0]=='pin':
                        at=[a for a in p if isinstance(a,list) and a[0]=='at'][0]; n=[a for a in p if isinstance(a,list) and a[0]=='number'][0]
                        out[n[1].strip('"')]=(float(at[1])/U,float(at[2])/U)
    return out
UNSURE={}
def span(k): # 'R1 R2 R3 R4' -> 'R1 to R4'
    o=[]
    for r in k.split():
        a,n=re.match(r'(\D*)(\d+)$',r).groups() if re.match(r'\D*\d+$',r) else (r,None)
        if n and o and o[-1][0]==a and o[-1][2]==int(n)-1: o[-1][2]=int(n)
        else: o.append([a,int(n) if n else None,int(n) if n else -9])
    return ', '.join(a if x is None else f'{a}{x}' if x==y else f'{a}{x}, {a}{y}' if y==x+1 else f'{a}{x} to {a}{y}' for a,x,y in o)
def unsure(d):
    """'not sure' notes: {'R5': 'text', 'R1 R2': 'text for both'}. Each part gets a red ?1 beside its number, and the sheet a list of the texts."""
    UNSURE.clear()
    for k,v in d.items():
        for ref in k.split(): UNSURE[ref]=(v,k)
class Sheet:
    def __init__(s,proj,path,paper,title,comments,date,rev='1'):
        s.proj,s.path,s.paper=proj,path,paper; s.marks=[];s.boxes=[];s.syms=[];s.wires=[];s.other=[];s.lib={};s.pinpts=[];s.n=0
        s.title,s.comments,s.date,s.rev=title,comments,date,rev; s.uuid=s.uid('sheet')
    def uid(s,t=''): s.n+=1; return str(uuid.uuid5(NS,f'{s.proj}{s.path}{t}{s.n}'))
    def place(s,lid,ref,val,x,y,rot=0,mirror='',unit=1,rp=None,vp=None,hide=False,note=''):
        s.lib.setdefault(lid,getsym(lid)); P={}
        for n,(px,py) in pins(lid,unit).items():
            a=math.radians(rot); rx=px*math.cos(a)-py*math.sin(a); ry=px*math.sin(a)+py*math.cos(a)
            if mirror=='y': rx=-rx  # KiCad turns the part first, then mirrors it
            if mirror=='x': ry=-ry
            P[n]=(round(x+rx),round(y-ry)); s.pinpts.append(P[n])
        ang=90 if rot in(90,270) else 0
        def prop(k,v,pos,h=False,j='left'):
            jj={'left':'left','right':'right','c':''}[j]
            if jj and (rot==180) != (mirror=='y'): jj={'left':'right','right':'left'}[jj]
            if jj and rot==90: jj={'left':'right','right':'left'}[jj]
            return f'(property "{k}" {q(v)} (at {pos[0]*U:.3f} {pos[1]*U:.3f} {ang}) (effects (font (size 1.27 1.27)){" (justify "+jj+")" if jj else ""}{" hide" if h else ""}))'
        rp=rp or (x+2,y-1,'left'); vp=vp or (x+2,y+1,'left')
        if not ref.startswith('#') and ref in UNSURE and ref not in [m[0] for m in s.marks]: s.marks.append((ref,rp))
        if P: X,Y=[q_[0] for q_ in P.values()],[q_[1] for q_ in P.values()]; m=6 if ref.startswith('#') else 2; s.boxes.append((min(X)-min(m,3),min(Y)-m,max(X)+min(m,3),max(Y)+m))
        for (tx,ty,j),n in((rp,len(ref)+1),(vp,len(str(val)))):
            if not hide: s.boxes.append((tx-(n if j=='right' else n/2 if j=='c' else 0),ty-1.5,tx+(0 if j=='right' else n/2 if j=='c' else n),ty+1.5))
        inst=f'(instances (project {q(s.proj)} (path {q(s.path)} (reference {q(ref)}) (unit {unit}))))'
        pw=ref.startswith('#')
        s.syms.append(f'(symbol (lib_id {q(lid)}) (at {x*U:.3f} {y*U:.3f} {rot}){" (mirror "+mirror+")" if mirror else ""} (unit {unit}) (in_bom {"no" if pw else "yes"}) (on_board yes) (dnp no) (uuid {s.uid()}) '
          +prop('Reference',ref,rp[:2],pw or hide,rp[2])+prop('Value',val,vp[:2],hide and not pw,vp[2])+prop('Footprint','',(x,y),True)+prop('Datasheet','',(x,y),True)
          +(prop('Note',note,(x,y),True) if note else '')+''.join(f'(pin "{n}" (uuid {s.uid()}))' for n in P)+inst+')')
        return P
    def two(s,kind,ref,val,a,b,note='',off=0,left=False,below=False):
        """two-terminal part between grid points a and b; for D/LED a is the anode."""
        lid={'R':'Device:R_US','L':'Device:L','C':'Device:C','D':'Device:D','LED':'Device:LED','CP':'Device:C_Polarized','Z':'Device:D_Zener','LAMP':'Device:Lamp','F':'Device:Fuse'}[kind]
        (x1,y1),(x2,y2)=a,b; h=y1==y2; assert h or x1==x2
        L=abs(x2-x1)+abs(y2-y1); assert L>=6,(ref,a,b)
        mx,my=(x1+x2)//2+(off if h else 0),(y1+y2)//2+(0 if h else off)
        want=(('1',a),('2',b)) if kind in('R','L','C','CP','LAMP','F') else (('2',a),('1',b))
        for rot in(0,90,180,270):
            P={}
            for n,(px,py) in pins(lid,1).items():
                t=math.radians(rot); P[n]=(round(mx+px*math.cos(t)-py*math.sin(t)),round(my-(px*math.sin(t)+py*math.cos(t))))
            d=lambda p,r:abs(p[0]-r[0])+abs(p[1]-r[1])
            if all((p[0]==r[0] or p[1]==r[1]) for p,r in((P[n],r) for n,r in want)) and d(P[want[0][0]],a)<d(P[want[1][0]],a): break
        rp,vp=((mx,my-3,'c'),(mx,my+3,'c')) if h else (((mx-2,my-1,'right'),(mx-2,my+1,'right')) if left else ((mx+{'LED':5,'D':4,'Z':4,'LAMP':5}.get(kind,2),my-1,'left'),(mx+{'LED':5,'D':4,'Z':4,'LAMP':5}.get(kind,2),my+1,'left')))
        if h and below: rp,vp=(mx,my+3,'c'),(mx,my+5,'c')
        P=s.place(lid,ref,val,mx,my,rot,rp=rp,vp=vp,note=note)
        for n,r in want:
            if P[n]!=r: s.w(P[n],r)
        return P
    def w(s,*pts):
        for a,b in zip(pts,pts[1:]):
            assert a[0]==b[0] or a[1]==b[1],(a,b)
            if a!=b: s.wires.append((tuple(a),tuple(b)))
    def pwr(s,name,x,y,rot=0):
        s.n+=1; up=(name[0]=='+')!=(rot==180)
        if name[0]=='-': up=rot==0
        ref=f'#PWR{abs(hash_(s.path))%90+10}{len(s.syms):03d}'
        s.place('power:'+name,ref,{'GND':'0','GNDPWR':'0 (circled)'}.get(name,name) if 0 else name,x,y,rot,vp=(x,y-4 if up else y+5,'c'),hide=True)
    def text(s,t,x,y,size=1.5,bold=False,j='left'):
        L=t.split('\n'); n=max(map(len,L))*size*.8; s.boxes.append((x,y-len(L)*size*1.35,x+n,y+1) if j=='left' else (x-n,y-len(L)*size*1.35,x+n,y+1))
        s.other.append(f'(text {q(t)} (at {x*U:.3f} {y*U:.3f} 0) (effects (font (size {size} {size}){" bold" if bold else ""}) (justify {j} bottom)) (uuid {s.uid()}))')
    def glabel(s,t,x,y,ang=0,shape='bidirectional'):
        s.pinpts.append((x,y)); n=len(t)*1.05+3; s.boxes.append((x-n,y-1.5,x,y+1.5) if ang==180 else (x,y-1.5,x+n,y+1.5) if ang==0 else (x-1.5,y-n,x+1.5,y) if ang==90 else (x-1.5,y,x+1.5,y+n))
        s.other.append(f'(global_label {q(t)} (shape {shape}) (at {x*U:.3f} {y*U:.3f} {ang}) (effects (font (size 1.27 1.27)) (justify {"right" if ang in(180,270) else "left"})) (uuid {s.uid()}))')
    def label(s,t,x,y): s.other.append(f'(label {q(t)} (at {x*U:.3f} {y*U:.3f} 0) (effects (font (size 1.27 1.27)) (justify left bottom)) (uuid {s.uid()}))')
    def nc(s,p): s.other.append(f'(no_connect (at {p[0]*U:.3f} {p[1]*U:.3f}) (uuid {s.uid()}))')
    def subsheet(s,name,file,x,y,w,h,uid,page):
        s.other.append(f'(sheet (at {x*U:.3f} {y*U:.3f}) (size {w*U:.3f} {h*U:.3f}) (stroke (width 0.15) (type solid)) (fill (color 255 255 225 1)) (uuid {uid}) '
         f'(property "Sheetname" {q(name)} (at {x*U:.3f} {(y-1)*U:.3f} 0) (effects (font (size 1.8 1.8) bold) (justify left bottom))) (property "Sheetfile" {q(file)} (at {x*U:.3f} {(y+h+1)*U:.3f} 0) (effects (font (size 1.27 1.27)) (justify left top))) '
         f'(instances (project {q(s.proj)} (path {q(s.path)} (page "{page}")))))')
    def rect(s,x,y,w,h): s.other.append(f'(rectangle (start {x*U:.3f} {y*U:.3f}) (end {(x+w)*U:.3f} {(y+h)*U:.3f}) (stroke (width 0.15) (type dash)) (fill (type none)) (uuid {s.uid()}))')
    def red(s,t,x,y,size=1.27,j='left'): s.other.append(f'(text {q(t)} (at {x*U:.3f} {y*U:.3f} 0) (effects (font (size {size} {size}) bold (color 200 0 0 1)) (justify {j} bottom)) (uuid {s.uid()}))')
    def notes(s):
        import textwrap
        T=[]; 
        for ref,(x,y,j) in s.marks:
            v,k=UNSURE[ref]
            if (v,k) not in T: T.append((v,k))
            i=T.index((v,k))+1; n=len(ref)*1.05; s.red(f'?{i}',x+(n+1 if j=='left' else n/2+1 if j=='c' else -n-1),y+1,1.27,'right' if j=='right' else 'left')
        W_,H_=[int(float(v)/U) for v in s.paper.split()[1:]] if 'User' in s.paper else {'"A4"':(233,165),'"A3"':(330,233)}[s.paper]
        occ=[[0]*(W_+1) for _ in range(H_+1)]
        def mark(a,b,c,d):
            for yy in range(max(0,int(b)-1),min(H_,int(d)+2)):
                for xx in range(max(0,int(a)-1),min(W_,int(c)+2)): occ[yy][xx]=1
        for b in s.boxes: mark(*b)
        for a,b in s.wires: mark(min(a[0],b[0]),min(a[1],b[1]),max(a[0],b[0]),max(a[1],b[1]))
        mark(0,0,13,H_); mark(0,0,W_,11); mark(0,H_-11,W_,H_); mark(W_-11,0,W_,H_); mark(W_-96,H_-37,W_,H_)
        I=[[0]*(W_+2) for _ in range(H_+2)]
        for yy in range(H_+1):
            c=0
            for xx in range(W_+1): c+=occ[yy][xx]; I[yy+1][xx+1]=I[yy][xx+1]+c
        for size in(1.4,1.2,1.05):
            for wd in(110,140,80,180,60,45):
                L=['NOT SURE']+[l for i,(v,k) in enumerate(T) for l in textwrap.wrap(f'?{i+1} {span(k)}: {v}',wd,subsequent_indent='    ')]
                w,h=int(max(map(len,L))*size*.8)+2,int(len(L)*size*1.35)+3
                for yy in range(H_-h,0,-2):
                    for xx in range(13,W_-w,2):
                        if I[yy+h][xx+w]-I[yy][xx+w]-I[yy+h][xx]+I[yy][xx]==0: s.red('\n'.join(L),xx+1,yy+h-1,size); return
        raise SystemExit(f'no room for the notes on {s.title}')
    def write(s,fn):
        if s.marks: s.notes()
        on=lambda p,a,b:(a[0]==b[0]==p[0] and min(a[1],b[1])<p[1]<max(a[1],b[1])) or (a[1]==b[1]==p[1] and min(a[0],b[0])<p[0]<max(a[0],b[0]))
        ends=[p for w in s.wires for p in w]; J=set()
        for p in set(ends+s.pinpts):
            n=ends.count(p)+s.pinpts.count(p)+2*sum(on(p,*w) for w in s.wires)
            if n>=3: J.add(p)
        # KiCad only connects at wire ends, so split every wire at each point that lands on it
        W=[]
        for a,b in s.wires:
            cut=sorted({a,b}|{p for p in set(ends+s.pinpts) if on(p,a,b)}); W+=list(zip(cut,cut[1:]))
        s.wires=sorted(set(W))
        o=[f'(kicad_sch (version 20230121) (generator eeschema)\n(uuid {s.uuid})\n(paper {s.paper})',
           f'(title_block (title {q(s.title)}) (date {q(s.date)}) (rev {q(s.rev)}) (company "Redrawn from Buchla & Associates original")'+''.join(f' (comment {i+1} {q(c)})' for i,c in enumerate(s.comments))+')',
           '(lib_symbols\n'+'\n'.join(dump(v,1) for v in s.lib.values())+'\n)']
        o+=[f'(junction (at {x*U:.3f} {y*U:.3f}) (diameter 0) (color 0 0 0 0) (uuid {s.uid()}))' for x,y in sorted(J)]
        o+=[f'(wire (pts (xy {a[0]*U:.3f} {a[1]*U:.3f}) (xy {b[0]*U:.3f} {b[1]*U:.3f})) (stroke (width 0) (type default)) (uuid {s.uid()}))' for a,b in s.wires]
        o+=s.other+s.syms
        if s.path.count('/')==1: o.append('(sheet_instances (path "/" (page "1")))')
        open(fn,'w').write('\n'.join(o)+'\n)\n')
def hash_(t): return int(uuid.uuid5(NS,t).hex[:6],16)
def write_custom_lib(fn): 
    o=[]
    for k,v in CUSTOM.items():
        v=json.loads(json.dumps(v)); o.append(dump(v,1))
    open(fn,'w').write('(kicad_symbol_lib (version 20220914) (generator kicad_symbol_editor)\n'+'\n'.join(o)+'\n)\n')
# ---- shared helpers for the module builders ----
def _u741():
    s=rename(libsym('Amplifier_Operational','LM2902'),'LM2902','uA741',{'1':'6','2':'2','3':'3','5':'3','6':'2','7':'6','8':'6','9':'2','10':'3','12':'3','13':'2','14':'6','4':'7','11':'4'})
    o=[]
    for x in s:
        if isinstance(x,list) and x[0]=='symbol':
            if x[1] in('"uA741_2_1"','"uA741_3_1"','"uA741_4_1"'): continue
            if x[1].startswith('"uA741_5_'): x[1]=x[1].replace('_5_','_2_')
        o.append(x)
    return o
CUSTOM['Buchla200:uA741']=_u741()
def _u741n():
    s=json.loads(json.dumps(_u741()))
    for x in s:
        if isinstance(x,list) and x[0]=='symbol' and x[1].endswith('_1_1"'):
            for n,X,L in(('1',0,2.54),('5',2.54,3.81)): x.append(parse(f'(pin passive line (at {X} -5.08 90) (length {L}) (name "NULL" (effects (font (size 0.6 0.6)))) (number "{n}" (effects (font (size 1.27 1.27)))))'))
    return rename(s,'uA741','uA741N',None)
CUSTOM['Buchla200:uA741N']=_u741n()
def _lm301():
    s=json.loads(json.dumps(_u741n()).replace('"\\"5\\""','"\\"8\\""').replace('NULL','COMP')); return rename(s,'uA741N','LM301A',None)
CUSTOM['Buchla200:LM301A']=_lm301()
CUSTOM['Buchla200:TL072']=rename(libsym('Amplifier_Operational','LM2904'),'LM2904','TL072',None)
def _opto():
    w=lambda *p:'(polyline (pts '+' '.join(f'(xy {x} {y})' for x,y in p)+') (stroke (width 0.254) (type default)) (fill (type none)))'
    pin=lambda n,x,y,a:f'(pin passive line (at {x} {y} {a}) (length 2.54) (name "~" (effects (font (size 1.27 1.27)))) (number "{n}" (effects (font (size 1.27 1.27)))))'
    e=lambda h:f'(effects (font (size 1.27 1.27)){h})'
    return parse('(symbol "OPTO_TAP" (pin_names (offset 0) hide) (in_bom yes) (on_board yes) '+''.join(f'(property "{k}" "{v}" (at 0 0 0) {e(h)}) ' for k,v,h in(('Reference','U',''),('Value','OPTO_TAP',''),('Footprint','',' hide'),('Datasheet','',' hide'),('ki_description','LED and photoresistor with centre tap',' hide')))
      +'(symbol "OPTO_TAP_0_1" (rectangle (start -7.62 7.62) (end 7.62 -7.62) (stroke (width 0.254) (type default)) (fill (type background)))'
      +w((-7.62,5.08),(-5.08,5.08))+w((7.62,5.08),(5.08,5.08))+w(*[(-5.08+.8467*i,5.08+(0 if i in(0,12) else 1.016*(1 if i%2 else -1))) for i in range(13)])+w((0,7.62),(0,6.0))+w((-7.62,-5.08),(-1.27,-5.08))+w((7.62,-5.08),(1.27,-5.08))
      +w((-1.27,-3.81),(-1.27,-6.35),(1.27,-5.08),(-1.27,-3.81))+w((1.27,-3.81),(1.27,-6.35))+w((-.5,-2.54),(-.5,2.54),(-1.1,1.4))+w((-.5,2.54),(.1,1.4))+w((1.5,-2.54),(1.5,2.54),(.9,1.4))+w((1.5,2.54),(2.1,1.4))
      +') (symbol "OPTO_TAP_1_1" '+pin(1,-10.16,-5.08,0)+pin(2,10.16,-5.08,180)+pin(3,-10.16,5.08,0)+pin(4,0,10.16,270)+pin(5,10.16,5.08,180)+'))')
CUSTOM['Buchla200:OPTO_TAP']=_opto()
def _drop(sym,num,cut=()): # remove pins (and lines) from a copy of a symbol
    def f(x):
        x[:]=[i for i in x if not(isinstance(i,list) and i and ((i[0]=='pin' and any(isinstance(a,list) and a[0]=='number' and a[1].strip('"') in num for a in i)) or i==cut))]
        for i in x:
            if isinstance(i,list): f(i)
    f(sym); return sym
def _optolamp():
    w=lambda *p:'(polyline (pts '+' '.join(f'(xy {x} {y})' for x,y in p)+') (stroke (width 0.254) (type default)) (fill (type none)))'
    e=lambda h='':f'(effects (font (size 1.27 1.27)){h})'
    pin=lambda n,x,y,a:f'(pin passive line (at {x} {y} {a}) (length 2.54) (name "~" {e()}) (number "{n}" {e()}))'
    return parse('(symbol "OPTO_LAMP" (pin_names (offset 0) hide) (in_bom yes) (on_board yes) '+''.join(f'(property "{k}" "{v}" (at 0 0 0) {e(h)}) ' for k,v,h in(('Reference','VT',''),('Value','OPTO_LAMP',''),('Footprint','',' hide'),('Datasheet','',' hide'),('ki_description','Lamp and photoresistor',' hide')))
      +'(symbol "OPTO_LAMP_0_1" (rectangle (start -7.62 7.62) (end 7.62 -7.62) (stroke (width 0.254) (type default)) (fill (type background)))'
      +w((-7.62,5.08),(-5.08,5.08))+w((7.62,5.08),(5.08,5.08))+w(*[(-5.08+.8467*i,5.08+(0 if i in(0,12) else 1.016*(1 if i%2 else -1))) for i in range(13)])+w((-7.62,-5.08),(-1.9,-5.08))+w((7.62,-5.08),(1.9,-5.08))
      +'(circle (center 0 -5.08) (radius 1.9) (stroke (width 0.254) (type default)) (fill (type none)))'+w((-1.34,-3.74),(1.34,-6.42))+w((-1.34,-6.42),(1.34,-3.74))+w((-1,-2.2),(-1,2.5),(-1.6,1.4))+w((-1,2.5),(-.4,1.4))+w((1,-2.2),(1,2.5),(.4,1.4))+w((1,2.5),(1.6,1.4))
      +') (symbol "OPTO_LAMP_1_1" '+pin(1,-10.16,-5.08,0)+pin(2,10.16,-5.08,180)+pin(3,-10.16,5.08,0)+pin(5,10.16,5.08,180)+'))')
CUSTOM['Buchla200:OPTO_LAMP']=_optolamp()
CUSTOM['Buchla200:OPTO']=rename(_drop(_opto(),('4',),parse('(polyline (pts (xy 0 7.62) (xy 0 6.0)) (stroke (width 0.254) (type default)) (fill (type none)))')),'OPTO_TAP','OPTO',None)
CUSTOM['Buchla200:LM302']=rename(_drop(json.loads(json.dumps(CUSTOM['Buchla200:uA741'])),('2',)),'uA741','LM302',None)
CUSTOM['Buchla200:LF13331']=rename(libsym('Analog_Switch','DG412xJ'),'DG412xJ','LF13331',None)
CUSTOM['Buchla200:TL064']=rename(libsym('Amplifier_Operational','LM2902'),'LM2902','TL064',None)
CUSTOM['Buchla200:CA3080']=rename(json.loads(json.dumps(_drop(_u741n(),('1',))).replace('NULL','IABC')),'uA741N','CA3080',None)
def _u749(): # dual op amp: outputs 1 and 13 (collectors), compensation at 3/4 and 10/11
    s=json.loads(json.dumps(CUSTOM['Buchla200:TL072'])); m={'1':'1','2':'6','3':'5','5':'9','6':'8','7':'13','8':'14','4':'7'}
    for x in s:
        if isinstance(x,list) and x[0]=='symbol':
            for p in x:
                if isinstance(p,list) and p[0]=='pin':
                    for a in p:
                        if isinstance(a,list) and a[0]=='number': a[1]='"'+m[a[1].strip('"')]+'"'
            for tag,ns in(('_1_1"',('4','3')),('_2_1"',('10','11'))):
                if x[1].endswith(tag):
                    for n,X,L in zip(ns,(0,2.54),(2.54,3.81)): x.append(parse(f'(pin passive line (at {X} 5.08 270) (length {L}) (name "COMP" (effects (font (size 0.6 0.6)))) (number "{n}" (effects (font (size 1.27 1.27)))))'))
    return rename(s,'TL072','uA749',None)
CUSTOM['Buchla200:uA749']=_u749()
def _box(name,units):
    """box symbol; units: list of (half width, half height, {pin number: (name, x, y)}), x,y = pin end from the centre, y down, on one of the four sides"""
    ef='(effects (font (size 1.27 1.27)))'; o=f'(symbol "{name}" (pin_names (offset 0.762)) (in_bom yes) (on_board yes) (property "Reference" "IC" (at 0 0 0) {ef}) (property "Value" "{name}" (at 0 -2 0) {ef}) (property "Footprint" "" (at 0 0 0) (effects (font (size 1.27 1.27)) hide)) (property "Datasheet" "" (at 0 0 0) (effects (font (size 1.27 1.27)) hide))'
    for u,(w,h,P) in enumerate(units,1):
        o+=f' (symbol "{name}_{u}_1" (rectangle (start {-w*U:.3f} {h*U:.3f}) (end {w*U:.3f} {-h*U:.3f}) (stroke (width 0.254) (type default)) (fill (type background)))'
        for n,(nm,x,y) in P.items():
            a=0 if x<-w else 180 if x>w else 270 if y<-h else 90; L=max(abs(x)-w,abs(y)-h); o+=f' (pin passive line (at {x*U:.3f} {-y*U:.3f} {a}) (length {L*U:.3f}) (name "{nm}" {ef}) (number "{n}" {ef}))'
        o+=')'
    CUSTOM['Buchla200:'+name]=parse(o+')')
_box('CD4006B',[(28,6,{'3':('C',-32,0),'6':('D4',-20,-10),'5':('D3',-6,-10),'4':('D2',8,-10),'1':('D1',22,-10),'8':('4',-20,10),'9':('5',-12,10),'10':('9',-4,10),'11':('13',4,10),'12':('14',12,10),'13':('17',20,10)}),(4,4,{'14':('VDD',0,-8),'7':('VSS',0,8)})])
_box('CD4015B',[(28,6,{d:('D',-32,-2),c:('C',-32,2),r:('R',32,0),a:('Q0',-24,10),b:('Q1',-8,10),e:('Q2',8,10),f:('Q3',24,10)}) for d,c,r,a,b,e,f in(('7','9','6','5','4','3','10'),('15','1','14','13','12','11','2'))]+[(4,4,{'16':('VDD',0,-8),'8':('VSS',0,8)})])
_box('NE556',[(10,10,{t:('TRIG',-14,2),h:('THR',-14,-2),d:('DIS',-4,-14),r:('RES',4,-14),v:('CV',0,14),o:('OUT',14,0)}) for t,h,d,r,v,o in(('6','2','1','4','3','5'),('8','12','13','10','11','9'))]+[(4,4,{'14':('VCC',0,-8),'7':('GND',0,8)})])
_box('MC852P',[(8,8,{f'{h}J':('J',-12,-4),f'{h}T':('T',-12,0),f'{h}K':('K',-12,4),f'{h}Q':('Q',12,-4),f'{h}QN':('~{Q}',12,4),f'{h}S':('S',0,-12)}) for h in '12']+[(4,4,{'14':('VCC',0,-8),'7':('GND',0,8)})])
_box('MC852P_DIP',[(8,8,{a:('J',-12,-4),'1':('T',-12,0),b:('K',-12,4),c:('Q',12,-4),d:('~{Q}',12,4)}) for a,b,c,d in(('3','2','6','5'),('11','12','8','9'))]+[(4,4,{'14':('VCC',0,-8),'7':('GND',0,8)})]) # with the pin numbers of the package
CUSTOM['Buchla200:MC1810P']=rename(libsym('74xx','74LS02'),'74LS02','MC1810P',{'1':'3','2':'1','3':'2','4':'6','5':'4','6':'5','10':'8','8':'9','9':'10','13':'11','11':'12','12':'13','14':'14','7':'7'})
_box('MC1494L',[(24,8,{'9':('Y',-26,-4),'10':('X',-26,4),'12':('RX',-20,-10),'11':('RX',-6,-10),'7':('RY',6,-10),'8':('RY',20,-10),'6':('OFS Y',-20,10),'13':('OFS X',-12,10),'4':('-REG',6,10),'2':('+REG',20,10),'14':('OUT',26,-4),'3':('0',26,0),'1':('IREF',26,4)}),(4,4,{'15':('V+',0,-8),'5':('V-',0,8)})])
_box('MM5837',[(8,6,{'4':('VSS',0,-10),'1':('VDD',-4,10),'2':('VGG',4,10),'3':('OUT',12,0)})])
CUSTOM['Buchla200:CD4030B']=rename(libsym('4xxx','4070'),'4070','CD4030B',None)
CUSTOM['Buchla200:LF356']=rename(json.loads(json.dumps(CUSTOM['Buchla200:uA741'])),'uA741','LF356',None)
def _jack(s,ref,name,x,y,side='L',note=''):
    """panel terminal whose pin sits at x,y; side L/R/B/T = which way the terminal lies"""
    dx,dy,rot={'L':(-4,0,180),'R':(4,0,0),'B':(0,4,270),'T':(0,-4,90)}[side]
    if side in 'LR': rp,vp=((x-7,y-5,'left'),(x-7,y-3,'left')) if side=='L' else ((x+1,y-5,'left'),(x+1,y-3,'left'))
    else: rp,vp=((x,y+(8 if side=='B' else -10),'c'),(x,y+(10 if side=='B' else -8),'c'))
    return s.place('Connector_Generic:Conn_01x01',ref,name,x+dx,y+dy,rot=rot,rp=rp,vp=vp,note=note)
def _pot(s,ref,val,x,y,wiper='R',note=''):
    r=wiper=='R'; return s.place('Device:R_Potentiometer_US',ref,val,x,y,mirror='' if r else 'y',rp=(x-2 if r else x+2,y-1,'right' if r else 'left'),vp=(x-2 if r else x+2,y+1,'right' if r else 'left'),note=note)
def _op(s,lid,ref,val,x,y,inv=True,unit=1,**k):
    return s.place(lid,ref,val,x,y,mirror='x' if inv else '',unit=unit,rp=(x-1,y+(7 if inv else -6),'left'),vp=(x-1,y+(9 if inv else 7),'left'),**k)
Sheet.jack,Sheet.pot,Sheet.op=_jack,_pot,_op
def project(out,name,title,sheets):
    os.makedirs(out,exist_ok=True)
    open(f'{out}/Buchla200.kicad_sym','w').write(''); write_custom_lib(f'{out}/Buchla200.kicad_sym')
    open(f'{out}/sym-lib-table','w').write('(sym_lib_table\n  (lib (name "Buchla200")(type "KiCad")(uri "${KIPRJMOD}/Buchla200.kicad_sym")(options "")(descr "Symbols missing from the stock KiCad libraries"))\n)\n')
    open(f'{out}/{name}.kicad_pro','w').write(json.dumps({"meta":{"filename":name+".kicad_pro","version":1},"schematic":{"legacy_lib_dir":"","legacy_lib_list":[]},"sheets":sheets,"text_variables":{}},indent=2))
