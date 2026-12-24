# lnk.py: Sony's object format (LNK), seen as objc.py wants it: .sec (10 numbers + name), .syms (name, value, size, info, section), .d, .rel(section)
import struct
class Obj:
    def __init__(s,f):
        d=open(f,'rb').read()
        if d[:4]!=b'LNK\x02':raise SystemExit('%s: not an object'%f)
        p=[4]
        def g(k):
            z={'B':1,'H':2,'I':4}[k];v,=struct.unpack_from('<'+k,d,p[0]);p[0]+=z;return v
        def name():
            n=g('B');v=d[p[0]:p[0]+n].decode('latin1');p[0]+=n;return v
        S={};order=[];cur=None;at=0;pt=[];ext={};defs=[]
        def ex():
            o=g('B')
            if o==0:return ('c',g('I'))
            if o<=24:return (o,g('H'))
            return (o,ex(),ex())
        while p[0]<len(d):
            c=g('B')
            if c==0:break
            elif c==2:
                n=g('H');at=len(S[cur][1]);S[cur][1]+=d[p[0]:p[0]+n];p[0]+=n
            elif c==6:cur=g('H')
            elif c==8:n=g('I');at=len(S[cur][1]);S[cur][1]+=bytes(n);S[cur][2]+=n
            elif c==10:t=g('B');o=g('H');pt.append((cur,at+o,t,ex()))
            elif c==12:n=g('H');se=g('H');o=g('I');nm=name();ext[n]=nm;defs.append((nm,o,se,1))
            elif c==14:n=g('H');ext[n]=name()
            elif c==16:n=g('H');g('H');g('B');S[n]=[name(),bytearray(),0]
            elif c==18:se=g('H');o=g('I');defs.append((name(),o,se,0))
            elif c==20:p[0]+=3;name()
            elif c==28:g('H');name()
            elif c==46:g('B')
            elif c==48:n=g('H');se=g('H');z=g('I');nm=name();ext[n]=nm;defs.append((nm,z,-1,1))
            elif c in(50,60):g('H')
            elif c==52:g('H');g('B')
            elif c==54:g('H');g('H')
            elif c==56:p[0]+=6
            elif c==58:p[0]+=8
            elif c==74:p[0]+=26;name()
            elif c in(76,78,80):p[0]+=10
            elif c==82:p[0]+=14;name()
            elif c==84:
                p[0]+=14;p[0]+=4*g('H');name();name()
            else:raise SystemExit('%s: chunk %d'%(f,c))
        s.sec=[[0]*10+['']];ix={};buf=bytearray()
        for k,(n,b,u) in S.items():
            while len(b)%4:b.append(0)
            ix[k]=len(s.sec);nob=1 if u and u>=len(b)-3 else 0;s.sec.append([0,8 if nob else 1,3,0,len(buf),len(b),0,0,4,0,n]);buf+=b
        s.syms=[];secsym={}
        for k,i in ix.items():secsym[k]=(s.sec[i][10],0,0,3,i)
        es={}
        for nm,o,se,gl in defs:
            q=(nm,0 if se<0 else o,o if se<0 else 0,(gl<<4),0xff00 if se<0 else ix.get(se,0));s.syms.append(q);es[nm]=q
        s.r={}
        def lin(e):                                 # (symbol or None, number)
            if e[0]=='c':return None,e[1]
            if e[0]==2:n=ext[e[1]];return es.get(n,(n,0,0,16,0)),0
            if e[0]==4:return secsym[e[1]],0
            if e[0]==12:return secsym[e[1]],0
            if e[0]==44:a,b=lin(e[1]),lin(e[2]);return a[0] or b[0],a[1]+b[1]
            if e[0]==46:
                a,b=lin(e[1]),lin(e[2])
                if b[0]:raise SystemExit('%s: difference of two names'%f)
                return a[0],a[1]-b[1]
            raise SystemExit('%s: expression %s'%(f,e))
        for se,o,t,e in pt:
            i=ix[se];a=s.sec[i][4]+o;y,k=lin(e);w,=struct.unpack_from('<I',buf,a)
            if t==16:w=k&0xffffffff;ty=2
            elif t==74:w=w&0xfc000000|(k>>2)&0x3ffffff;ty=4
            elif t==82:w=w&0xffff0000|((k+0x8000)>>16)&0xffff;ty=5
            elif t==84:w=w&0xffff0000|k&0xffff;ty=6
            else:raise SystemExit('%s: patch %d'%(f,t))
            struct.pack_into('<I',buf,a,w)
            if y:s.r.setdefault(i,{})[o]=(ty,y)
        s.d=bytes(buf)
    def rel(s,i):return s.r.get(i,{})
