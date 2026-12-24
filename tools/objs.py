#!/usr/bin/env python3
# objs.py: which source files make the game, read from the decompilation's linker script. main() = the main program in link order, overlays() = stage name -> its files
import re,os,sys
D=os.path.dirname(os.path.realpath(__file__))+'/../../decomp/'
def cond(e,v):                                      # a jinja condition with our settings
    e=re.sub(r'\bVR_EXE\b|\bDEV_EXE\b','False',e);return bool(eval(e,{},{'OVERLAY':v,'OVERLAY_SUFFIX':'lhs'}))
def parse(ov):
    st=[];r=[]
    for l in open(D+'build/linker_command_file.txt').read().replace('or\n','or ').split('\n'):
        m=re.match(r'\s*\{%\s*(if|elif|else|endif)\s*(.*?)\s*%\}',l)
        if m:
            k,e=m.groups();up=all(x[0] for x in st[:-1]) if k!='if' else all(x[0] for x in st)
            if k=='if':v=up and cond(e,ov);st.append([v,v])
            elif k=='elif':v=up and not st[-1][1] and cond(e,ov);st[-1]=[v,v or st[-1][1]]
            elif k=='else':v=up and not st[-1][1];st[-1]=[v,True]
            else:st.pop()
            continue
        if not all(x[0] for x in st):continue
        l=l.split(';')[0]
        m=re.match(r'\s*include\s+"\{\{(\w+)\}\}\\(.*?)\.obj"?\s*(?:,\s*(\w+))?',l,re.I)
        if m:r.append((m.group(1),m.group(2).replace('\\','/'),m.group(3) or ''))
    return r
def ovnames():
    t=open(D+'build/build.py').read();t=re.search(r'(?s)OVERLAYS = \[(.*?)\]',t).group(1);return re.findall(r'(?m)"(\w+)"',re.sub(r'#"\w+",?','',t))
def main():return [o for k,o,g in parse('') if k=='OBJ_DIR']
def mainlibs():return [o for k,o,g in parse('') if k!='OBJ_DIR']
def overlays():
    m={(k,o) for k,o,g in parse('')};return {v:[(k,o) for k,o,g in parse(v) if (k,o) not in m] for v in ovnames()}
if __name__=='__main__':
    m=main();o=overlays();u=sorted({x for v in o.values() for k,x in v if k=='OBJ_DIR'});print(len(m),'main,',len(o),'overlays,',len(u),'files in them');print('libs',sorted({x for v in o.values() for k,x in v if k!='OBJ_DIR'}))
    for x in m+u:
        if not any(os.path.exists(D+p+x+'.c') for p in('source/','module/')):print('no source:',x)
    print({k:len(v) for k,v in o.items()})
