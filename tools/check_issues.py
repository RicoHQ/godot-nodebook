"""Check issue files: headings resolve, code identifiers and UI names exist somewhere in the docs."""
import re,glob,sys,os,json
ROOT=sys.argv[1]
corpus='\n'.join(open(p,encoding='utf-8-sig').read() for p in glob.glob(ROOT+'/**/*.rst',recursive=True))
low=corpus.lower()
def heads(p):
    L=open(f'{ROOT}/{p}.rst',encoding='utf-8-sig').read().split('\n'); r=[]
    for i,l in enumerate(L[:-1]):
        if l.strip() and re.match(r'^([=\-~^\'"*])\1{2,}\s*$',L[i+1]): r.append(l.strip())
    return r
norm=lambda s:re.sub(r'[`*]|:[a-z_]+:','',s).lower()
for f in sorted(glob.glob('content/issues/*.txt')):
    page=None;q=None
    for n,l in enumerate(open(f),1):
        l=l.rstrip('\n')
        if not l.strip(): continue
        k,t=l[0],l[1:].strip()
        if k=='@': page=t; H=[norm(h) for h in heads(page)]
        elif k=='~':
            if not any(norm(t) in h for h in H): print(f'{os.path.basename(f)}:{n} HEAD {page} :: {t}')
        elif k in '?=>!+':
            for c in re.findall(r'`([^`]+)`',t):
                for w in re.findall(r'[A-Za-z_@$%][A-Za-z0-9_]{4,}',c):
                    if w.lower().strip('$%@') not in low: print(f'{os.path.basename(f)}:{n} CODE {w} :: {t[:90]}')
            if k in '=>?':
                for c in re.findall(r'(?:[A-Z][\w/-]+(?: (?:[A-Z][\w/-]*|on|in|to|of|for|per|as))*(?: > [A-Z][\w/-]+(?: (?:[A-Z][\w/-]*|on|in|to|of|for|per|as))*)+)',t):
                    last=c.split(' > ')[-1]
                    for part in c.split(' > '):
                        words=part.split()
                        ok=any(' '.join(words[:i]).lower() in low for i in range(len(words),max(0,len(words)-2),-1)) 
                        if not ok: print(f'{os.path.basename(f)}:{n} MENU {part} :: {t[:100]}')
        else: print('BAD',f,n,l)
