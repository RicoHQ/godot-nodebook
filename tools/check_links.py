"""Check every internal link, anchor and asset in the built site."""
import sys,os,re,collections
from urllib.parse import unquote,urljoin
import lxml.html
R=sys.argv[1];BASE='/godot-nodebook/';ids={};links=[];moved=set()
for d,_,fs in os.walk(R):
    for f in fs:
        if not f.endswith('.html'): continue
        p=os.path.join(d,f);u=BASE+os.path.relpath(p,R).replace('index.html','');t=lxml.html.parse(p).getroot()
        if t.findtext('.//title')=='Moved': moved.add(u)
        ids[u]={e.get('id') for e in t.iter() if e.get('id')}
        for e in t.iter('a','img','source','video','link','script'):
            for k in('href','src'):
                v=e.get(k)
                if v and not re.match(r'(https?:|mailto:|data:|javascript:)',v): links.append((u,v))
bad=collections.Counter();ba=collections.Counter()
for u,v in links:
    h,_,a=urljoin('http://x'+u,v)[8:].partition('#');h=unquote(h.split('?')[0])
    fp=os.path.join(R,h[len(BASE):]) if h.startswith(BASE) else None
    if fp is None or not (os.path.isfile(fp) or os.path.isfile(os.path.join(fp,'index.html'))): bad[(v if fp is None else h,u)]+=1
    elif a and h in ids and h not in moved and unquote(a) not in ids[h]: ba[(h+'#'+a,u)]+=1
print('pages',len(ids),'links',len(links),'broken',len(bad),'missing anchors',len(ba))
for x,_ in list(bad.items())[:25]: print('BROKEN',x)
for x,_ in list(ba.items())[:15]: print('ANCHOR',x)
