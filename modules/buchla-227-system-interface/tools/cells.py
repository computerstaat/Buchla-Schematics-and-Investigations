"""Small drawing blocks for the 227: every block is one stage with a caption, and the blocks are stacked in three columns.
Part numbers are written as on the original drawing; the board number is put in front (R5 on board 3 = R305)."""
from kisch import *
from kisch import _box,_drop,CUSTOM,_u741n
def _m(new,m): CUSTOM['Buchla200:'+new]=rename(libsym('Amplifier_Operational','LM2902'),'LM2902',new,m)
_m('LM3900',{'1':'5','2':'6','3':'1','5':'2','6':'3','7':'4','8':'9','9':'8','10':'13','12':'12','13':'11','14':'10','4':'14','11':'7'})
CUSTOM['Buchla200:LM311']=_drop(rename(json.loads(json.dumps(_u741n()).replace('NULL','GND')),'uA741N','LM311',{'3':'2','2':'3','6':'7','7':'8','4':'4','1':'1','5':'5'}),('5',))
CUSTOM['Buchla200:LM380']=_drop(rename(json.loads(json.dumps(_u741n()).replace('NULL','BYP')),'uA741N','LM380',{'3':'2','2':'6','6':'8','7':'14','4':'3','1':'1','5':'99'}),('99',))
_box('HEATER',[(8,4,{'8':('V+',0,-8),'5':('V-',0,8),'6':('ADJ',-12,0)})])
LIB={'A':('Buchla200:RC4136','RC4136'),'N':('Buchla200:LM3900','LM3900'),'7':('Buchla200:uA741','uA741'),'3':('Buchla200:LM301A','LM301A'),'C':('Buchla200:LM311','LM311'),'P':('Buchla200:LM380','LM380')}
class Page:
    def __init__(p,s,board,cols=3,top=20,bottom=262,left=14,width=104):
        p.s,p.b,p.top,p.bottom=s,board,top,bottom; p.x=[left+width*i for i in range(cols)]; p.y=[top]*cols; p.c=0; p.left=left
    def ref(p,r):
        a,n=re.match(r'([A-Z]+)(\d+)$',r).groups(); return f'{a}{p.b}{int(n):02d}' if p.b else r
    def room(p,h,cap):
        while p.y[p.c]+h>p.bottom:
            p.c+=1
            if p.c==len(p.x): raise SystemExit(f'board {p.b}: page full at "{cap}"')
        x,y=p.x[p.c],p.y[p.c]; p.y[p.c]+=h
        if cap: p.s.text(cap,x,y+3,1.4,True)
        return x,y+(4 if cap else 0)
    def col(p,c): p.c=c
    def net(p,t,x,y,d): # d: L R U D = which way the label lies
        s=p.s
        if t in('0','N','+15','-15','+5','+12'):
            nm={'0':'GND','N':'GNDPWR'}.get(t,t+'V')
            k=9 if t[0]=='+' else 3
            if d=='L': s.w((x,y),(x-k,y)); x-=k
            if d=='R': s.w((x,y),(x+k,y)); x+=k
            up=nm[0]=='+'; s.pwr(nm,x,y,(180 if nm[0]=='G' else 0) if d=='U' else (180 if up or nm[0]=='-' else 0) if d=='D' else 180 if nm[0]=='-' else 0); return
        if t=='x': s.nc((x,y)); return
        s.glabel(f'{p.b}.{t[1:]}' if t[0]=='.' else t,x,y,{'L':180,'R':0,'U':90,'D':270}[d],'passive')
    def part(p,t,a,b,**k): # a = the end nearest the net named in the item
        r,v=t.split(' ',1); r=p.ref(r); kind=re.match('[A-Z]+',r)[0]; s=p.s
        if kind in('D','LED','VT'):
            rev=v[-1]=='<'; v=v.rstrip('<>'); s.two('Z' if v.startswith('1N52') else 'LED' if kind=='LED' else 'D',r,v,*((b,a) if rev else (a,b)),**k)
        elif kind=='C' and v[-1] in'+-': s.two('CP',r,v[:-1],*((a,b) if v[-1]=='+' else (b,a)),**k)
        elif kind=='LA': s.two('LAMP',r,v,a,b,**k)
        elif kind=='L': s.two('L',r,v,a,b,**k)
        else: s.two('C' if kind=='C' else 'R',r,v,a,b,**k)
    def item(p,t,x,y,d,**k):
        """draws 'part|part|net' starting at the node x,y and going in direction d"""
        q=t.split('|'); dx,dy={'L':(-1,0),'R':(1,0),'U':(0,-1),'D':(0,1)}[d]
        for e in q[:-1]:
            z=(x+dx*14,y+dy*14); p.part(e,z,(x,y),**k); x,y=z
        if q[-1]!='-': p.net(q[-1],x,y,d)
        return x,y
    def amp(p,cap,ty,ref,u,out,m=(),pl=(),fb=(),pfb=(),rout=None,comp=None,left=22):
        """amplifier: m = items at the minus input, pl = at the plus input, fb = minus to output, pfb = plus to output, rout = resistor in series with the output"""
        s=p.s; n=max([1]+[t.count('|') for t in list(m)+list(pl)]); up=max(len(m)-1 if m else 0,len(fb)); dn=max(len(pl),len(pfb)+(1 if pfb else 0),1)
        h=4+10*up+10+6+10*dn+4+(4 if comp else 0); X,Y=p.room(h,cap); y=Y+10*up+8+(4 if comp else 0); xb=X+left+14*n; xo=xb+12; xc=xo+(24 if rout else 12)
        L,v=LIB[ty]; P=s.op(L,p.ref(ref),v,xo,y,unit=u)
        if m or fb:
            s.w((xo-6,y-2),(xb,y-2)); top=y-2
            for i,t in enumerate(m): yy=y-2-10*i; p.item(t,xb,yy,'L'); top=min(top,yy)
            for i,t in enumerate(fb):
                yy=y-12-10*i; top=min(top,yy); q=t.split('|'); x=xb
                for e in q: p.part(e,(x,yy),(x+14,yy)); x+=14
                s.w((x,yy),(max(xc,x),yy)); xc=max(xc,x)
            for i in range((y-2-top)//10): s.w((xb,y-2-10*i),(xb,y-12-10*i))
        if pl or pfb:
            rows=[y+10+10*i for i in range(len(pl))]+[y+20+10*i for i in range(len(pfb))]; s.w((xo-6,y+2),(xb,y+2)); a=y+2
            for yy in sorted(set(rows)): s.w((xb,a),(xb,yy)); a=yy
            for i,t in enumerate(pl): p.item(t,xb,y+10+10*i,'L')
            for i,t in enumerate(pfb):
                yy=y+20+10*i; p.part(t,(xb,yy),(xb+14,yy)); s.w((xb+14,yy),(xc,yy)); s.w((xc,yy),(xc,y+10 if i==0 else yy-10))
            if pfb: s.w((xc,y+10),(xc,y))
        if rout: s.w((xo+6,y),(xo+8,y)); p.part(rout,(xo+8,y),(xo+22,y)); s.w((xo+22,y),(xc,y))
        else: s.w((xo+6,y),(xc,y))
        if fb:
            ys=[y]+[y-12-10*i for i in range(len(fb))]
            for a,b in zip(ys,ys[1:]): s.w((xc,a),(xc,b))
        x=xc
        if out:
            if '|' in out: p.item(out,x,y,'R')
            else: s.w((x,y),(x+2,y)); p.net(out,x+2,y,'R')
        if comp:
            for pin,t in comp.items(): q=P[pin]; s.w(q,(q[0],y-6)); p.net(t,q[0],y-6,'R' if fb else 'U')
        if ty=='3': s.nc(P['8'])
        return P
    def strip(p,cap,start,*seq):
        """series chain from left to right. A list = parts to ground or to a net hanging at that node, a net name alone = label at the node, the last entry = the end"""
        s=p.s; dn=max([0]+[len(e) and 1 for e in seq if isinstance(e,list)]); h=16+(24 if dn else 0); X,Y=p.room(h,cap); y=Y+6; x=X+22; p.net(start,x,y,'L')
        for i,e in enumerate(seq):
            if isinstance(e,list):
                for j,t in enumerate(e):
                    if j: s.w((x,y),(x+16,y)); x+=16
                    s.w((x,y),(x,y+2)); p.item(t,x,y+2,'D')
            elif e[0]=='@': s.w((x,y),(x+4,y)); x+=4; s.w((x,y),(x,y-2)); p.net(e[1:],x,y-2,'U'); s.w((x,y),(x+4,y)); x+=4
            elif e[0]=='=' or not re.match(r'[A-Z]+\d+ ',e): s.w((x,y),(x+3,y)); p.net(e.lstrip('='),x+3,y,'R')
            else: s.w((x,y),(x+2,y)); p.part(e,(x+2,y),(x+16,y)); s.w((x+16,y),(x+18,y)); x+=18
    def gate(p,cap,lib,ref,u,ins,out,val):
        s=p.s; X,Y=p.room(18 if len(ins)<4 else 20,cap); y=Y+7; P=s.place('4xxx:'+lib,p.ref(ref),val,X+34,y,unit=u,rp=(X+33,y-6,'c'),vp=(X+33,y+6,'c')); L=pins('4xxx:'+lib,u)
        ps=sorted([q for q in P.values() if q[0]<X+34],key=lambda q:q[1]); o=[q for q in P.values() if q[0]>X+34][0]
        if isinstance(ins,str): # all inputs together
            for q in ps: s.w(q,(X+24,q[1]))
            for a,b in zip(ps,ps[1:]): s.w((X+24,a[1]),(X+24,b[1]))
            s.w((X+24,ps[0][1]),(X+22,ps[0][1])); p.net(ins,X+22,ps[0][1],'L')
        else:
            byn={q:n for n,q in P.items()}; 
            for n,t in ins.items(): q=P[n]; s.w(q,(X+24,q[1])); p.net(t,X+24,q[1],'L')
        s.w(o,(o[0]+2,o[1])); p.outs(out,o[0]+2,o[1]); return P
    def outs(p,out,x,y):
        q=out.split(';'); s=p.s
        if len(q)==1: p.item(q[0],x,y,'R')
        else: p.net(q[0],x,y-(3 if q[0][0]!='+' else 2),'U'); s.w((x,y),(x,y-3)); p.item(q[1],x,y,'R')
    def inv(p,cap,ref,u,a,out):
        s=p.s; X,Y=p.room(17,cap); y=Y+6; P=s.place('4xxx:4009',p.ref(ref),'MC14009',X+34,y,unit=u,rp=(X+33,y-5,'c'),vp=(X+33,y+6,'c')); q=sorted(P.values()); s.w(q[0],(X+24,y)); p.net(a,X+24,y,'L'); s.w(q[1],(q[1][0]+2,y)); p.item(out,q[1][0]+2,y,'R')
    def sw(p,cap,ref,u,a,b,c):
        s=p.s; X,Y=p.room(26,cap); y=Y+14; P=s.place('4xxx:4016',p.ref(ref),'MC14016',X+34,y,unit=u,rp=(X+28,y+5,'left'),vp=(X+28,y+7,'left')); pn={1:('1','2','13'),2:('4','3','5'),3:('8','9','6'),4:('11','10','12')}[u]
        ql,qr,qc=(P[k] for k in pn); 
        if ql[0]>qr[0]: ql,qr,a,b=qr,ql,b,a
        e=p.item(a,*ql,'L') if '|' in a else (s.w(ql,(ql[0]-2,y)),p.net(a,ql[0]-2,y,'L')); s.w(qr,(qr[0]+2,y)); p.item(b,qr[0]+2,y,'R'); p.net(c,qc[0],qc[1],'U')
    def bjt(p,cap,ref,val,B,C,E,pnp=False):
        """B: items to the left, C and E: items up/down (first one straight, others beside it)"""
        s=p.s; nC=1 if any('|' in t for t in C) else 0; nE=1 if any('|' in t for t in E) else 0; h=12+14*nC+16+14*nE+12+10*(len(B)-1); X,Y=p.room(h,cap); y=Y+12+14*nC+4; n=max([1]+[t.count('|') for t in B]); x=X+24+14*n+8
        j=val.startswith(('2N43','FE5')); 
        if j: P=s.place('Device:Q_NJFET_SDG',p.ref(ref),val,x,y,rp=(x+5,y-1,'left'),vp=(x+5,y+1,'left')); b,c,e=P['3'],P['2'],P['1']
        else:
            P=s.place('Device:Q_PNP_EBC' if pnp else 'Device:Q_NPN_EBC',p.ref(ref),val,x,y,mirror='x' if pnp else '',rp=(x+5,y-1,'left'),vp=(x+5,y+1,'left')); b,c,e=P['2'],P['3'],P['1']
        bx=b[0]-4; s.w(b,(bx,b[1])); 
        for i,t in enumerate(B):
            yy=b[1]+10*i; p.item(t,bx,yy,'L')
            if i: s.w((bx,yy-10),(bx,yy))
        for q,I in((c,C),(e,E)):
            d=-1 if q[1]<y else 1; D='U' if d<0 else 'D'; xx=q[0]; yy=q[1]+d*2; s.w(q,(xx,yy))
            for i,t in enumerate(I):
                if i: s.w((xx,yy),(xx+18,yy)); xx+=18
                p.item(t,xx,yy,D)
    def pot(p,cap,ref,val,a,w,b,rh=False):
        s=p.s; X,Y=p.room(24,cap); y=Y+9; x=X+26; P=s.pot(p.ref(ref),val,x,y,'R'); t,wp,bt=P['1'],P['2'],P['3']; s.w(t,(t[0],y-5)); p.net(a,t[0],y-5,'U') if '|' not in a and a in('0','N','+15','-15') else (s.w((t[0],y-5),(t[0]-2,y-5)),p.item(a,t[0]-2,y-5,'L'))
        s.w(bt,(bt[0],y+5)); 
        if rh: s.w(wp,(wp[0]+3,y),(wp[0]+3,y+5)); s.w((wp[0]+3,y+5),(bt[0],y+5)); p.item(b,wp[0]+3,y+5,'R'); return
        if b in('0','N'): p.net(b,bt[0],y+5,'D')
        elif b=='x': s.nc((bt[0],y+5))
        else: s.w((bt[0],y+5),(bt[0]-2,y+5)); p.item(b,bt[0]-2,y+5,'L')
        w=[w] if isinstance(w,str) else w; x0=wp[0]+3; s.w(wp,(x0,y))
        for i,t in enumerate(w):
            if i: s.w((x0,y+10*(i-1)),(x0,y+10*i))
            p.item(t,x0,y+10*i,'R')
    def knob(p,cap,n,top,out,val='50k'):
        """panel knob: pot, 120k from the top to the wiper, 120k from the wiper to the output"""
        s=p.s; X,Y=p.room(30,cap); y=Y+12; x=X+26; P=s.pot(f'R{n}',val,x,y,'R'); t,w,b=P['1'],P['2'],P['3']; yt=y-7; s.w(t,(t[0],yt)); s.w((t[0],yt),(t[0]-3,yt)); p.net(top,t[0]-3,yt,'L'); s.w(b,(b[0],y+5)); p.net('0',b[0],y+5,'D')
        xw=w[0]+17; s.w((t[0],yt),(w[0]+3,yt)); s.two('R',f'R{n+100}','120k',(w[0]+3,yt),(xw,yt)); s.w((xw,yt),(xw,y)); s.w(w,(xw,y)); s.two('R',f'R{n+200}','120k',(xw,y),(xw+14,y)); p.net(out,xw+14,y,'R')
    def vt(p,cap,ref,a,k,x,y_):
        s=p.s; X,Y=p.room(28,cap); y=Y+12; c=X+46; P=s.place('Buchla200:OPTO',p.ref(ref),'Vactrol',c,y,rp=(c,y-7,'c'),vp=(c,y+8,'c'))
        for n,t in(('1',a),('2',k),('3',x),('5',y_)):
            q=P[n]
            if n=='5' and t=='-15': s.w(q,(q[0]+22,q[1])); q=(q[0]+22,q[1])
            p.item(t,q[0],q[1],'L' if q[0]<c else 'R')
    def vtt(p,cap,ref,a,k,x,tap,y_):
        s=p.s; X,Y=p.room(50,cap); y=Y+32; c=X+46; P=s.place('Buchla200:OPTO_TAP',p.ref(ref),'Vactrol, tapped',c,y,rp=(c+3,y-8,'left'),vp=(c,y+8,'c'))
        for n,t,d in(('1',a,'L'),('2',k,'R'),('3',x,'L'),('5',y_,'R'),('4',tap,'U')): p.item(t,*P[n],d)
    def edge(p,cap,ref,d,npin):
        s=p.s; X,Y=p.room(2*npin+8,cap); y=Y+npin+2; P=s.place(f'Connector_Generic:Conn_01x{npin:02d}',ref,'edge connector',X+40,y,rp=(X+36,Y,'left'),vp=(X+44,Y,'left'))
        for i in range(1,npin+1):
            q=P[str(i)]
            if i in d and d[i]!='x':
                t=d[i]
                if t in('0','N','+15','-15','+5','+12'): t={'0':'GND','N':'GNDPWR'}.get(t,t+'V'); s.w(q,(q[0]-3,q[1])); s.glabel('SUPPLY '+t,q[0]-3,q[1],180,'passive')
                else: s.w(q,(q[0]-3,q[1])); p.net(t,q[0]-3,q[1],'L')
            else: s.nc(q)
    def supply(p,cap,rows):
        """rows: (ref, lib id, value, unit, {pin: net})"""
        s=p.s; n=len(rows); per=5; H=30*((n-1)//per+1)+4; X,Y=p.room(H,cap)
        for i,(r,l,v,u,d) in enumerate(rows):
            x=X+4+17*(i%per); y=Y+15+30*(i//per); P=s.place(l,p.ref(r) if p.b else r,v,x,y,unit=u,rp=(x+(5 if l[:4]=='4xxx' or 'CD40' in l else 3),y-1,'left'),vp=(x+(5 if l[:4]=='4xxx' or 'CD40' in l else 3),y+1,'left'))
            for k,t in d.items(): q=P[k]; p.net(t,*q,'U' if q[1]<y else 'D')
