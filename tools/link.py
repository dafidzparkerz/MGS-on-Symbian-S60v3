#!/usr/bin/env python3
# link.py pc|arm: build/<tgt>/game/*.o in the order of the original -> build/<tgt>/game.o, and src/ovl.h
# The files of all stages are in it once. Names that two of them have: files of one folder keep theirs together (folder name in front), otherwise it is one variable
import sys,os,re,subprocess
from concurrent.futures import ThreadPoolExecutor
os.chdir(os.path.dirname(os.path.realpath(__file__))+'/..');sys.path.insert(0,'tools')
import objs,build
T=sys.argv[1];OC=build.NDK+'llvm-objcopy';NM=build.NDK+'llvm-nm'
def put(f,t):
    if not os.path.exists(f) or open(f).read()!=t:open(f,'w').write(t)
U=[(build.oname(T,u),u,o) for u,o in build.units()];D={};N={}
for l in subprocess.run([NM,'-A']+[x[0] for x in U],capture_output=True,text=True).stdout.split('\n'):
    m=re.match(r'^(.*?\.o):\s*(?:([0-9a-f]+) )?\s*([A-Za-z]) (\S+)$',l)
    if m:N.setdefault(m[1],[]).append((m[4],m[3]));
    if m and m[3] in 'TDBRCV':D.setdefault(m[4],[]).append(m[1])
dirof={o:os.path.dirname(u) for o,u,_ in U};R={};own={}
for n,fs in D.items():
    if len(fs)<2:continue
    ds=[dirof[f] for f in fs]
    if len(set(ds))==len(ds) and len(ds)>1 and all('overlay' in d or '/animal/' in d or '/enemy' in d for d in ds):
        for f in fs:own[(dirof[f],n)]=os.path.basename(dirof[f])+'__'+n
    else:
        for f in fs:
            if (n,'D') not in N[f]:R.setdefault(f,[]).append('--weaken-symbol='+n)
        print('one for all:',n,[os.path.basename(f) for f in fs])
for o,u,_ in U:
    for n,k in N.get(o,[]):
        if (dirof[o],n) in own and k in 'TDBRCVU':R.setdefault(o,[]).append('--redefine-sym=%s=%s'%(n,own[(dirof[o],n)]))
for k,v in sorted(own.items()):print('own:',k[0],k[1])
have=set(D)|set(own.values());lost={}
for o,u,_ in U:
    for n,k in N.get(o,[]):
        if k=='U' and n not in have and (dirof[o],n) not in own:lost.setdefault(n,[]).append(os.path.basename(o))
os.makedirs('build/%s/ren'%T,exist_ok=True);L=[]
def ren(a):
    o,r=a;n='build/%s/ren/%s'%(T,os.path.basename(o));c=n+'.cmd'
    if not(os.path.exists(n) and os.path.getmtime(n)>os.path.getmtime(o) and os.path.exists(c) and open(c).read()==' '.join(r)):
        subprocess.run([OC]+r+[o,n],check=True);open(c,'w').write(' '.join(r))
with ThreadPoolExecutor(8) as ex:list(ex.map(ren,R.items()))
def fin(o):return 'build/%s/ren/%s'%(T,os.path.basename(o)) if o in R else o
M=[fin(o) for o,u,v in U if not v];V=[fin(o) for o,u,v in U if v]
# functions that nobody has decompiled yet
asm={os.path.basename(f)[:-2] for d,_,fs in os.walk('../decomp/asm') for f in fs if f.endswith('.s')};LIB='build/%s/core.und'%T
done=set(re.findall(r'(?m)^(?:int|u32|void)\s+(\w+)\(',open('build/recomp.c').read())) if os.path.exists('build/recomp.c') else set()
st=sorted(n for n in lost if (n in asm or re.search(r'_800[0-9A-F]{5}$',n) or n.startswith('New')) and n not in done)
put('build/stubs.c','void hle_log(const char *f, ...);\n'+''.join('int %s(void) { hle_log("not there yet: %s\\n"); return 0; }\n'%(n,n) for n in st));print(len(st),'functions missing')
# overlay names and character tables
ov=sorted(os.path.basename(u) for o,u,v in U if u.startswith('source/stage/') and not os.path.basename(u).startswith('_'))
def sec(l,s):return '\n'.join('    "%s"(%s)'%(o,s) if T=='arm' else '    *%s(%s)'%(os.path.basename(os.path.dirname(o))+'/'+os.path.basename(o),s) for o in l)
put('build/%s/game.ld'%T,'''SECTIONS {
  .text : { *(.text) *(.text.*) }
  .data : { . = ALIGN(32); game_d0 = .;
%s
    . = ALIGN(32); ovl_d0 = .;
%s
    . = ALIGN(32); ovl_d1 = .; game_d1 = .; }
  .bss : { . = ALIGN(32); game_b0 = .;
%s
    . = ALIGN(32); ovl_b0 = .;
%s
    . = ALIGN(32); ovl_b1 = .; game_b1 = .; }
}
'''%(sec(M,'.rodata .rodata.* .data .data.* .sdata'),sec(V,'.rodata .rodata.* .data .data.* .sdata'),sec(M,'.sbss .bss .bss.* COMMON'),sec(V,'.sbss .bss .bss.* COMMON')))
if T=='arm':ld=['bash','-c','. ~/symbian/env.sh; arm-none-symbianelf-ld "$@"','x']
else:ld=['ld','-m','elf_i386']
open('build/%s/game.rsp'%T,'w').write('\n'.join(M+V));e=subprocess.run(ld+['-r','-T','build/%s/game.ld'%T,'-o','build/%s/game.t'%T,]+M+V,capture_output=True,text=True)
if e.returncode or e.stderr:print(e.stderr[:3000])
if e.returncode:sys.exit(1)
H='abs close open read write lseek erase format firstfile rename strcat strcmp strcpy strlen strncmp strncpy toupper printf sprintf fprintf cprintf rand srand'.split()
subprocess.run([OC,'--redefine-sym=main=game_main']+['--redefine-sym=%s=hle_%s'%(x,x) for x in H]+(['--remove-section=.ARM.exidx*','--remove-section=.rel.ARM.exidx*','--remove-section=.ARM.attributes'] if T=='arm' else [])+['build/%s/game.t'%T,'build/%s/game.u'%T],check=True);subprocess.run([OC]+['--weaken-symbol=hle_'+x for x in('printf','fprintf','cprintf')]+['build/%s/game.u'%T,'build/%s/game.o'%T],check=True);os.remove('build/%s/game.t'%T);os.remove('build/%s/game.u'%T)
S=dict((l.split()[2],int(l.split()[0],16)) for l in subprocess.run([NM,'build/%s/game.o'%T],capture_output=True,text=True).stdout.split('\n') if len(l.split())==3)
if min(S['ovl_d1']-S['ovl_d0'],S['ovl_b1']-S['ovl_b0'],S['ovl_d0']-S['game_d0'],S['ovl_b0']-S['game_b0'])<1000:sys.exit('link.py: the marks around the variables are empty')
print('stage variables: %d with values, %d zero; all: %d, %d'%(S['ovl_d1']-S['ovl_d0'],S['ovl_b1']-S['ovl_b0'],S['ovl_d1']-S['game_d0'],S['ovl_b1']-S['game_b0']))
put('build/%s/ovl.h'%T,'/* made by tools/link.py */\n#define OVL_N %d\n#define OVL_DATA %d\n%s\nstatic const struct { const char *name; const void *chara; } s_ovl[] = {\n%s\n};\n'%(len(ov),S['ovl_d1']-S['ovl_d0']+64,'\n'.join('extern const char stage_%s[];'%x for x in ov),'\n'.join('  { "%s", stage_%s },'%(x,x) for x in ov)))
ops={int(n[4:],16) for l in N.values() for n,k in l if re.fullmatch(r'gte_0x[0-9a-f]{7}',n)}
import glob
for f in glob.glob('build/lib/*.c'):ops|={int(x,16) for x in re.findall(r'GTE_CMD\(0x([0-9a-f]+)\)',open(f).read())}
put('src/gteops.h',' '.join('GF(0x%07x)'%o for o in sorted(ops|{0x0a00428,0x190003d}))+'\n')
