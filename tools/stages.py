#!/usr/bin/env python3
# stages.py DISC LBA: the stages in STAGE.DIR and which overlay each one's code is
import sys,struct,os,glob,hashlib
f=open(sys.argv[1],'rb');B=int(sys.argv[2])
def sec(l,n=1):
    r=b''
    for i in range(n):f.seek((l+i)*2352+24);r+=f.read(2048)
    return r
t=sec(B);n=struct.unpack('<I',t[:4])[0]//12;ref={}
for p in glob.glob(os.path.dirname(os.path.realpath(__file__))+'/../../ref/obj/*.bin'):ref.setdefault(hashlib.md5(open(p,'rb').read()).hexdigest(),[]).append(os.path.basename(p)[:-4])
R=[(k,v) for k,v in ref.items()]
for i in range(n):
    nm=t[4+i*12:12+i*12].rstrip(b'\0').decode();o=struct.unpack('<I',t[12+i*12:16+i*12])[0];h=sec(B+o)
    ver,cs,sz=struct.unpack('<BBH',h[:4])if 0 else (h[0],h[1],struct.unpack('<H',h[2:4])[0]);h=sec(B+o,max(1,ver));q=4;at=ver;tags=[]
    while h[q+2]:
        i_,m,e,s=struct.unpack('<HBBI',h[q:q+8]);tags.append((i_,chr(m),chr(e) if e!=255 else '#',s));q+=8
    out=[]
    for i_,m,e,s in tags:
        if m=='s' and e=='b':
            d=sec(B+o+at,(s+2047)//2048)[:s];out.append((s,[v for k,v in R if k==hashlib.md5(d).hexdigest()] or '??'))
        if m in 'srn':at+=(s+2047)//2048
        elif m=='c' and e=='#':at+=(s+2047)//2048
    print(nm,ver,''.join(m for _,m,_,_ in tags)[:20],out)
