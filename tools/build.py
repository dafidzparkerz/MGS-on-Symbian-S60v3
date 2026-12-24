#!/usr/bin/env python3
# build.py pc|arm: the game's 621 source files, one object each in build/<target>/game/. Changes to the source: patches.py; inline MIPS assembly: asmc.py
import sys,os,re,subprocess,hashlib
from concurrent.futures import ThreadPoolExecutor
os.chdir(os.path.dirname(os.path.realpath(__file__))+'/..');sys.path.insert(0,'tools')
import asmc,patches,objs
NDK=os.path.expanduser('~/Android/Sdk/ndk/28.2.13676358/toolchains/llvm/prebuilt/linux-x86_64/bin/')
S='../decomp/';G='build/gsrc/';PSX='../psyq_sdk/psyq_4.4/include'
def wr(p,t):
    if os.path.exists(p) and open(p,encoding='utf-8').read()==t:return
    os.makedirs(os.path.dirname(p),exist_ok=True);open(p,'w',encoding='utf-8').write(t)
def sources():
    used=set()
    for r in('source','module'):
        for d,_,fs in os.walk(S+r):
            if 'stagevr' in d or 'snake_vr' in d:continue
            for f in fs:
                if not f.endswith(('.c','.h','.cnf','.inc')) and r!='module':continue
                p=d+'/'+f;q=p[len(S):]
                try:t=open(p,encoding='utf-8').read()
                except UnicodeDecodeError:continue
                wr(G+q,patches.apply(q,t,used))
    miss=set(patches.P)-used
    if miss:raise SystemExit('patches for nothing: %s'%miss)
def find(u):
    for p in('source/','module/'):
        if os.path.exists(S+p+u+'.c'):return p+u
def units():                                        # (name, is it part of an overlay)
    r=[(find(u),0) for u in objs.main()];o=objs.overlays();seen=set()
    for v in o.values():
        for k,u in v:
            if k=='OBJ_DIR' and u not in seen:seen.add(u);r.append((find(u),1))
    return [x for x in r if x[0] and x[0] not in patches.SKIP]
def flags(tgt):
    c='-std=gnu99 -fgnu89-inline -fno-zero-initialized-in-bss -fno-builtin -fms-extensions -funsigned-char -fno-strict-aliasing -fwrapv -fno-delete-null-pointer-checks -fno-common -ffreestanding -w -Wno-int-conversion -Wno-incompatible-pointer-types -Wno-incompatible-function-pointer-types -Wno-implicit-function-declaration -Wno-implicit-int -Wno-return-type -Wno-return-mismatch -Wno-error -ferror-limit=8 '
    if tgt=='pc':return [NDK+'i686-linux-android21-clang']+(c+'-O1 -g -fno-pic -fstack-protector-all -fno-omit-frame-pointer -mno-sse').split()+os.environ.get('XF','').split()
    return [NDK+'clang']+(c+'--target=armv6-none-eabi -mcpu=arm1136jf-s -marm -mfloat-abi=soft -mno-unaligned-access -fomit-frame-pointer -fno-vectorize -fno-slp-vectorize -fno-unwind-tables -fno-asynchronous-unwind-tables -fno-addrsig -fno-ident -DPHONE -mno-global-merge -O2').split()
def euc(t):                                         # the game's text is EUC-JP: such characters become escapes
    def q(m):
        s=m.group(0)
        if s.isascii():return s
        return re.sub(r'[^\x00-\x7f]+',lambda k:''.join('\\%03o'%b for b in k.group(0).encode('euc_jp')),s)
    return re.sub(r'"(?:\\.|[^"\\\n])*"',q,t)
COMMON=['src/gte.h','src/gteops.h','src/spad.h','tools/asmc.py','tools/build.py']
COM=''.join(open(x).read() for x in COMMON)
INC=['-nostdinc','-undef']+['-D'+x for x in 'PSX NTSC INTEGRAL __GNUC__=2 __OPTIMIZE__ mips __mips__ __mips psx __psx__ __psx _PSYQ __EXTENSIONS__ _MIPSEL __CHAR_UNSIGNED__ _LANGUAGE_C LANGUAGE_C'.split()]+['-I'+x for x in [PSX]+[G+'source'+y for y in('','/include','/libgv','/libdg','/libfs','/libhzd','/libgcl','/game')]+[G+'module/include']]
def flagsfile(tgt):return 'build/%s/flags'%tgt
def sameflags(tgt):
    try:return open(flagsfile(tgt)).read()==' '.join(flags(tgt))
    except OSError:return False
def oname(tgt,u):return 'build/%s/game/%s.o'%(tgt,u.split('/',1)[1].replace('/','__'))
def one(a):
    tgt,u=a;o=oname(tgt,u);os.makedirs(os.path.dirname(o),exist_ok=True);src=G+u+'.c';F=flags(tgt)
    try:                                            # nothing it was made from is newer: done
        m=os.stat(o+'.h').st_mtime
        if sameflags(tgt) and os.path.exists(o) and all(os.stat(x).st_mtime<=m for x in open(o+'.d').read().replace('\\\n',' ').split(':',1)[1].split()+COMMON+['tools/patches.py']):return None
    except(OSError,IndexError):pass
    inc=INC+(['-D_StageCharacterEntries=stage_'+os.path.basename(u)] if u.startswith('source/stage/') else [])
    e=subprocess.run(F+inc+['-MD','-MF',o+'.d','-MT','x','-E',src],capture_output=True,text=True,encoding='utf-8')
    if e.returncode:return (u,e.stderr)
    try:t=asmc.run(euc(patches.post(u,e.stdout)),u)
    except SystemExit as x:return (u,'asmc: %s'%x)
    t='#include "gte.h"\n#line 1 "%s"\n'%src+t;h=hashlib.md5((t+' '.join(F)+COM).encode('utf-8')).hexdigest()
    if os.path.exists(o) and os.path.exists(o+'.h') and open(o+'.h').read()==h:os.utime(o+'.h');return None
    i=o[:-2]+'.i.c';open(i,'w',encoding='utf-8').write(t)
    e=subprocess.run(F+['-Isrc','-c',i,'-o',o],capture_output=True,text=True,encoding='utf-8')
    if e.returncode:
        if os.path.exists(o+'.h'):os.remove(o+'.h')
        return (u,e.stderr)
    if tgt=='arm':
        subprocess.run([NDK+'llvm-objcopy','-R','.ARM.exidx','-R','.rel.ARM.exidx','-R','.ARM.attributes',o],check=True);subprocess.run([sys.executable,'-I','tools/armfix.py',o],check=True)
    open(o+'.h','w').write(h);return None
if __name__=='__main__':
    tgt=sys.argv[1];sources();U=units();only=sys.argv[2:];js=[(tgt,u) for u,_ in U if not only or any(x in u for x in only)];bad=0
    with ThreadPoolExecutor(os.cpu_count()) as ex:
        for r in ex.map(one,js):
            if r:
                bad+=1
                if bad<=int(os.environ.get('MAXE','25')):print('==',r[0]);print('\n'.join(l for l in r[1].split('\n') if 'error' in l or 'asmc' in l)[:int(os.environ.get('EL','500'))])
    if asmc.UN:print('unknown asm:\n '+'\n '.join(sorted(asmc.UN)))
    print(len(js)-bad,'ok,',bad,'failed')
    if bad:sys.exit(1)
    if not only:open(flagsfile(tgt),'w').write(' '.join(flags(tgt)))
