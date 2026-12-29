#!/usr/bin/env python3
"""Nodebook site builder.

Input : Sphinx JSON build of godot-docs, optimised images, content/ (stages + common issues)
Output: a static site in dist/
Usage : python3 build.py --json <sphinx json dir> --docs <godot-docs checkout> --img <optimised images> --manifest <img.json> --out dist
"""
import argparse,glob,html,json,os,re,shutil,sys,collections,math
from concurrent.futures import ProcessPoolExecutor
from urllib.parse import urljoin
import lxml.html
from lxml import etree
HERE=os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0,os.path.join(HERE,'content'))
from stages import PHASES
VERSION='4.8'
SITE='Nodebook'
DOCS_URL='https://docs.godotengine.org/en/4.8/'
AUTHORS='Juan Linietsky, Ariel Manzur and the Godot community'
esc=html.escape

# ---------- content ----------
def md(t):
    out=[]
    for i,p in enumerate(re.split(r'`([^`]+)`',t)):
        out.append(f'<code>{esc(p)}</code>' if i%2 else esc(p,quote=False))
    return ''.join(out)
def load_issues():
    L=collections.OrderedDict();cur=q=None
    for f in sorted(glob.glob(HERE+'/content/issues/*.txt')):
        for l in open(f,encoding='utf-8'):
            l=l.rstrip('\n')
            if not l.strip(): continue
            k,t=l[0],l[1:].strip()
            if k=='@': cur=L.setdefault(t,dict(goal='',checks=[],issues=[]))
            elif k=='!': cur['goal']=t
            elif k=='+': cur['checks'].append(t)
            elif k=='?': q=dict(q=t,why='',fix='',at=None);cur['issues'].append(q)
            elif k=='=': q['why']=t
            elif k=='>': q['fix']=t
            elif k=='~': q['at']=t
            else: raise SystemExit(f'{f}: {l}')
    return L
def strip_rst(s):
    s=re.sub(r':[a-z_]+:`([^`<]+?)\s*<[^`>]+>`',r'\1',s); s=re.sub(r':[a-z_]+:`([^`]+)`',r'`\1`',s)
    s=re.sub(r'`([^`<]+?)\s*<[^`>]+>`_+',r'\1',s)
    return re.sub(r'\s+',' ',s.replace('``','`')).strip()
def diagnostics(docs,L):
    """The C# diagnostic pages already have cause / fix sections: turn them into issue entries."""
    for p in sorted(glob.glob(docs+'/tutorials/scripting/c_sharp/diagnostics/GD*.rst')):
        s=open(p,encoding='utf-8-sig').read();key='tutorials/scripting/c_sharp/diagnostics/'+os.path.basename(p)[:-4]
        title=s.strip().split('\n')[0]
        def sec(n):
            m=re.search(rf'^{n}\n-+\n(.*?)(?=^\S[^\n]*\n-{{3,}}\n|\Z)',s,re.S|re.M)
            t=re.split(r'\n\s*\n',m.group(1).strip())[0] if m else ''
            return strip_rst(t)
        code,_,rest=title.partition(':')
        L[key]=dict(goal=f'Understand and fix compiler message {code}.',checks=[],issues=[dict(q=strip_rst(title),why=sec('Cause'),fix=sec('How to fix violations'),at=None)])
def toc_order(docs):
    order={}
    def walk(p):
        if p in order or not os.path.exists(f'{docs}/{p}.rst'): return
        order[p]=len(order)
        s=open(f'{docs}/{p}.rst',encoding='utf-8-sig').read()
        for m in re.finditer(r'\.\. toctree::\n((?:[ \t]+.*\n|[ \t]*\n)+)',s+'\n'):
            for l in m.group(1).splitlines():
                l=l.strip()
                if not l or l[0]==':': continue
                mm=re.search(r'<(.+)>',l);t=mm.group(1) if mm else l
                if t.startswith('http') or 'classes/' in t: continue
                walk(t.lstrip('/') if t[0]=='/' else os.path.normpath(os.path.join(os.path.dirname(p),t)))
    walk('index');return order

# ---------- html pieces ----------
ICONS={
'ring':'<circle cx="8" cy="8" r="5" fill="none" stroke="currentColor" stroke-width="2"/>',
'done':'<circle cx="8" cy="8" r="6" fill="currentColor"/><path d="M5 8.2l2.1 2.1L11 6.3" fill="none" stroke="var(--tick,#fff)" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>',
'warn':'<path d="M8 1.8 15 14H1z" fill="currentColor"/><path d="M8 6v3.6M8 11.4v.8" stroke="var(--tick,#fff)" stroke-width="1.7" stroke-linecap="round"/>',
'search':'<circle cx="7" cy="7" r="4.5" fill="none" stroke="currentColor" stroke-width="1.8"/><path d="m10.5 10.5 3.7 3.7" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/>',
'menu':'<path d="M2 4h12M2 8h12M2 12h12" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/>',
'close':'<path d="m3.5 3.5 9 9m0-9-9 9" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/>',
'moon':'<path d="M13.5 10A6 6 0 0 1 6 2.5 6 6 0 1 0 13.5 10z" fill="currentColor"/>',
'chev':'<path d="m6 3.5 4.5 4.5L6 12.5" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>',
'info':'<circle cx="8" cy="8" r="6.3" fill="none" stroke="currentColor" stroke-width="1.6"/><path d="M8 7.3v3.6M8 4.8v.5" stroke="currentColor" stroke-width="1.7" stroke-linecap="round"/>',
}
SPRITE='<svg width="0" height="0" style="position:absolute" aria-hidden="true">'+''.join(f'<symbol id="i-{k}" viewBox="0 0 16 16">{v}</symbol>' for k,v in ICONS.items())+'</svg>'
def ico(n,cls=''): return f'<svg class="i {cls}" aria-hidden="true"><use href="#i-{n}"/></svg>'
LOGO='<svg class="logo" viewBox="0 0 28 28" aria-hidden="true"><path d="M7 9.5v11h9M7 14h9" fill="none" stroke="var(--logo-line)" stroke-width="2"/><circle cx="7" cy="6" r="3.6" fill="none" stroke="#e8edff" stroke-width="2.4"/><circle cx="20" cy="13.6" r="3.2" fill="none" stroke="#8da5f3" stroke-width="2.4"/><circle cx="20" cy="22" r="3.2" fill="none" stroke="#fc7f7f" stroke-width="2.4"/></svg>'
def shell(root,title,desc,main,cls='',nav='',canonical='',rail=False,base='',extra=''):
    on=lambda k:' aria-current="page"' if nav==k else ''
    menu=f'<button class="icon-btn menu-btn" type="button" data-menu aria-label="Open lesson list" aria-expanded="false">{ico("menu")}</button>' if rail else ''
    can=f'<link rel="canonical" href="{esc(canonical)}">' if canonical else ''
    b=f'<base href="{base}">' if base else ''
    return f'''<!DOCTYPE html>
<html lang="en" data-root="{root}">
<head>
<meta charset="utf-8">{b}
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<meta property="og:title" content="{esc(title)}"><meta property="og:description" content="{esc(desc)}"><meta property="og:type" content="website"><meta property="og:image" content="{PUB}assets/og.png"><meta name="twitter:card" content="summary_large_image">
{can}<link rel="icon" href="{root}assets/icon.svg" type="image/svg+xml">
<link rel="preload" href="{root}assets/fonts/atkinson-hyperlegible-next-latin-wght-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{root}assets/site.css?v={STAMP}">
<script>(function(d){{try{{var t=localStorage.getItem('nb-theme');if(t)d.dataset.theme=t}}catch(e){{}}}})(document.documentElement)</script>
<script defer src="{root}assets/site.js?v={STAMP}"></script>{extra}
</head>
<body class="{cls}">
{SPRITE}
<a class="skip" href="#main">Skip to content</a>
<header class="bar">{menu}<a class="brand" href="{root or './'}">{LOGO}<span>{SITE}</span></a>
<button class="find" type="button" data-search>{ico('search')}<span>Search lessons, fixes and API</span><kbd>Ctrl K</kbd></button>
<nav class="top" aria-label="Main"><a href="{root}#course"{on('course')}>Course</a><a href="{root}fix/"{on('fix')}>Fix a problem</a><a href="{root}classes/"{on('api')}>API</a></nav>
<button class="icon-btn" type="button" data-theme-toggle aria-label="Switch between light and dark">{ico('moon')}</button></header>
{main}
</body></html>'''
def footer(root): return f'''<footer class="foot"><div><p><strong>{SITE}</strong> is an unofficial course built from the <a href="https://docs.godotengine.org/en/4.8/">Godot {VERSION} documentation</a> by {AUTHORS}, used under <a href="https://creativecommons.org/licenses/by/3.0/">CC BY 3.0</a>. The class reference is under the MIT licence. Not affiliated with the Godot Foundation.</p><p><a href="{root}credits/">Credits and changes</a> <a href="https://github.com/{REPO}">Source on GitHub</a></p></div></footer>'''
def issue_html(i,n,openable,pre):
    body=f'<dl><dt>Why</dt><dd>{md(i["why"])}</dd><dt>Fix</dt><dd>{md(i["fix"])}</dd></dl>'
    if openable: return f'<details class="issue"><summary>{ico("warn")}<span>{md(i["q"])}</span>{ico("chev","turn")}</summary>{body}</details>'
    return f'<article class="issue" id="{pre}{n}"><h3>{ico("warn")}<span>{md(i["q"])}</span></h3>{body}</article>'

# ---------- body processing ----------
def txt(e): return re.sub(r'\s+',' ',''.join(e.itertext())).replace('¶','').replace('\uf0c1','').strip()
def replace(el,new):
    new.tail=el.tail;el.tail=None;el.getparent().replace(el,new)
def clean_body(body,path,root,manifest,meta,is_class):
    doc=lxml.html.fragment_fromstring(body,create_parent='div')
    for e in doc.xpath('.//script|.//style|.//*[contains(@class,"grid-container")]'): e.drop_tree()
    for h in doc.xpath('.//h1'): h.drop_tree(); break
    for a in doc.xpath('.//a[contains(@class,"headerlink")]'):
        a.text='#';a.set('aria-label','Link to this section');a.attrib.pop('title',None)
    first=[True]
    for im in doc.xpath('.//img'):
        n=os.path.basename(im.get('src','')).split('?')[0]
        if '_images/' not in im.get('src',''):
            im.set('loading','lazy');continue
        from urllib.parse import unquote
        n=unquote(n);m=manifest.get(n)
        if not m: print('no image',path,n);continue
        src=root+'assets/img/'+m['f'];alt=im.get('alt','')
        if alt.startswith('../') or '_images/' in alt or alt.endswith(('.png','.webp','.gif')): alt=''
        if m['k']=='anim':
            v=etree.Element('video');[v.set(k,'') for k in('loop','muted','playsinline','controls','data-anim')];v.set('preload','none');v.set('src',src)
            v.set('width',str(m['w']));v.set('height',str(m['h']));
            if alt: v.set('aria-label',alt)
            replace(im,v)
            p=v.getparent()
            if p.tag=='a' and 'image-reference' in p.get('class',''): p.tag='span';p.attrib.clear()
            continue
        im.set('src',src);im.set('alt',alt)
        if m.get('w'):
            if not im.get('style') : im.attrib.pop('width',None);im.attrib.pop('height',None);im.set('width',str(m['w']));im.set('height',str(m['h']))
            if m['w']<40 and m['h']<40: im.set('class',(im.get('class','')+' glyph').strip())
        im.set('loading','lazy');im.set('decoding','async')
    for s in doc.xpath('.//video/source'):
        s.set('src',root+'assets/img/'+os.path.basename(s.get('src')))
        v=s.getparent()
        for k in list(v.attrib): del v.attrib[k]
        for k in('controls','loop','muted','playsinline','data-anim'): v.set(k,'')
        v.set('preload','none')
    for a in doc.xpath('.//a[@href]'):
        h=a.get('href')
        if h.startswith('res://') or h.startswith('user://'): a.drop_tag();continue
        if not re.match(r'(https?:|#|mailto:)',h) and re.search(r'\.html(#|$)',h):
            q,_,fr=h.partition('#');q=os.path.normpath(os.path.join(os.path.dirname(path),q))[:-5]
            if os.path.exists(f'{JSON}/{q}.fjson'): h=root+urlof(q)+('#'+fr if fr else '');a.set('href',h)
            else: h=DOCS_URL+q+'.html'+('#'+fr if fr else '');a.set('href',h)
        if '_downloads/' in h: a.set('href',root+'assets/downloads/'+h.split('_downloads/')[1])
        elif re.search(r'(^|/)_images/',h):
            m=manifest.get(os.path.basename(h));a.set('href',root+'assets/img/'+(m['f'] if m else os.path.basename(h)))
        elif h.startswith('http'): a.set('rel','noopener')
    for t in doc.xpath('.//table'):
        w=etree.Element('div');w.set('class','scroll');w.set('tabindex','0');replace(t,w);w.append(t)
        for k in('border',): t.attrib.pop(k,None)
    for t in doc.xpath('.//*[contains(@class,"sphinx-tabs-tab")]'):
        t.attrib.pop('name',None);t.set('type','button')
    for c in doc.xpath('.//code[contains(@class,"docutils literal")]'):
        if 'highlight' in c.get('class',''): c.set('class','hl')
        else: c.attrib.pop('class')
        for s in c.xpath('./span[@class="pre"]'): s.drop_tag()
    for p in doc.xpath('.//div[contains(@class,"admonition")]'):
        k=[x for x in p.get('class').split() if x not in('admonition','classref-admonition')]
        k=(k or ['note'])[0]
        p.set('class','note '+{'warning':'n-warn','danger':'n-warn','attention':'n-warn','caution':'n-warn','important':'n-warn','tip':'n-tip','seealso':'n-see'}.get(k,'n-note'))
    for w in doc.xpath('.//div[starts-with(@class,"highlight-")]|.//div[contains(@class," highlight-")]'):
        cl=w.get('class');lang=re.search(r'highlight-(\w+)',cl).group(1)
        w.set('class','code'+(' good' if 'example-good' in cl else ' bad' if 'example-bad' in cl else ''))
        w.set('data-lang',{'gdscript':'GDScript','csharp':'C#','shell':'Shell','sh':'Shell','console':'Shell','bash':'Shell','glsl':'Shader','gdshader':'Shader','cpp':'C++','c':'C','none':'','text':'','json':'JSON','xml':'XML','python':'Python','py':'Python','ini':'INI'}.get(lang,lang))
        for s in w.xpath('.//pre/span[not(node())]'): s.drop_tree()
        for s in w.xpath('.//pre//span[@class="w"]'): s.drop_tag()
    return doc
def slug_heads(doc):
    out=[]
    for s in doc.xpath('.//section'):
        hs=s.xpath('./h2|./h3|./h4')
        if hs: out.append((int(hs[0].tag[1]),s.get('id'),txt(hs[0]).rstrip('#').strip(),s))
    return out
def ser(doc):
    s=lxml.html.tostring(doc,encoding='unicode');s=s[s.index('>')+1:s.rindex('</div>')]
    return re.sub(r'\n{3,}','\n\n',s)
norm=lambda s:re.sub(r'[`*#]|:[a-z_]+:','',s).lower().strip()

def write(p,s):
    f=os.path.join(OUT,p);os.makedirs(os.path.dirname(f),exist_ok=True);open(f,'w',encoding='utf-8').write(s)
def up(p): return '../'*(p.count('/')+1)
def urlof(path): return (path[:-5] if path.endswith('index') else path+'/')

# ---------- page builders ----------
G={}
def init(g): globals().update(g);G.update(g)
def tree_html(st,cur,root):
    o=[]
    for gname,les in st['groups']:
        if gname: o.append(f'<li class="tree-group">{esc(gname)}</li>')
        for p in les:
            c=' aria-current="page"' if p==cur else ''
            o.append(f'<li><a href="{root}{urlof(p)}" data-lesson="{p}"{c}>{ico("ring")}<span>{esc(TITLES[p])}</span></a></li>')
    return '<ul class="tree">'+''.join(o)+'</ul>'
def rail_html(st,cur,root):
    si=STAGES.index(st);opts=''.join(f'<option value="{root}stage/{s["slug"]}/"{" selected" if s is st else ""}>{i+1}. {esc(s["title"])}</option>' for i,s in enumerate(STAGES))
    return f'''<aside class="dock" id="dock" data-fam="{st['fam']}"><div class="dock-head"><label for="stage-pick">Stage</label><select id="stage-pick" data-jump>{opts}</select><div class="prog" data-stage="{st['slug']}"><i></i></div><p class="prog-text" data-stage-text="{st['slug']}">{len(st['lessons'])} lessons</p></div><nav aria-label="Lessons in this stage">{tree_html(st,cur,root)}</nav></aside>'''
def lesson(path):
    d=json.load(open(f'{JSON}/{path}.fjson'));root=up(urlof(path).rstrip('/'));st=STAGE_OF[path];i=ORDER.index(path);info=ISSUES.get(path,dict(goal='',checks=[],issues=[]))
    doc=clean_body(d['body'],path,root,MAN,d.get('meta'),False);heads=slug_heads(doc)
    words=len(txt(doc).split());mins=max(1,round(words/200))
    for n,q in enumerate(info['issues'],1):
        q['aid']=None
        if q['at']:
            for lv,hid,t,sec in heads:
                if norm(q['at']) in norm(t) and lv>1:
                    q['aid']=hid;frag=lxml.html.fragment_fromstring(issue_html(q,n,True,''))
                    kids=[k for k in sec if k.tag=='section'];
                    if kids: kids[0].addprevious(frag)
                    else: sec.append(frag)
                    break
    toc=''.join(f'<li class="l{lv}"><a href="#{hid}">{esc(t)}</a></li>' for lv,hid,t,_ in heads if lv in(2,3) and hid)
    n_i=len(info['issues'])
    if n_i: toc+=f'<li class="l2 toc-issues"><a href="#common-issues">{ico("warn")}Common issues ({n_i})</a></li>'
    pos=st['lessons'].index(path)+1
    outdated='<p class="note n-warn"><strong>Heads up:</strong> the Godot docs mark this page as not fully updated for the current version. Menus may look different.</p>' if 'article_outdated' in (d.get('meta') or {}) else ''
    checks=''
    if info['checks']: checks='<section class="checks"><h2 id="check-your-work">Check your work</h2><ul>'+''.join(f'<li><label><input type="checkbox" data-check="{path}#{k}"><span>{md(c)}</span></label></li>' for k,c in enumerate(info['checks']))+'</ul></section>'
    iss=''
    if n_i: iss='<section class="issues"><h2 id="common-issues">Common issues</h2>'+''.join(issue_html(q,n,False,'issue-') for n,q in enumerate(info['issues'],1))+f'<p class="more-fix">Something else? <a href="{root}fix/">Search every known issue</a>.</p></section>'
    prev=ORDER[i-1] if i else None;nxt=ORDER[i+1] if i+1<len(ORDER) else None
    pv=f'<a class="prev" href="{root}{urlof(prev)}"><small>Previous</small>{esc(TITLES[prev])}</a>' if prev else '<span></span>'
    nx=''
    if nxt:
        ns=STAGE_OF[nxt];lab='Next' if ns is st else f'Next stage: {esc(ns["title"])}'
        nx=f'<a class="next" href="{root}{urlof(nxt)}"><small>{lab}</small>{esc(TITLES[nxt])}</a>'
    src=DOCS_URL+(path+'.html');t=TITLES[path]
    main=f'''<div class="work">{rail_html(st,path,root)}<main id="main" class="lesson" data-path="{path}" data-title="{esc(t)}">
<p class="crumb"><a href="{root}stage/{st['slug']}/" data-fam="{st['fam']}">{esc(st['title'])}</a> <span>Step {pos} of {len(st['lessons'])}</span> <span>{mins} min read</span></p>
<h1>{esc(t)}</h1>{f'<p class="goal">{md(info["goal"])}</p>' if info['goal'] else ''}
{f'<details class="toc-m"><summary>On this page{ico("chev","turn")}</summary><ul>{toc}</ul></details>' if toc else ''}{outdated}
<div class="prose">{ser(doc)}</div>{checks}{iss}
<div class="finish"><button type="button" class="btn" data-done="{path}">Mark as done</button><nav class="pager" aria-label="Lesson order">{pv}{nx}</nav></div>
<p class="source">Adapted from <a href="{src}" rel="noopener">{esc(t)}</a> in the Godot documentation by {AUTHORS}, <a href="https://creativecommons.org/licenses/by/3.0/">CC BY 3.0</a>. The goal, checks and common issues were added by {SITE}.</p>
</main><aside class="toc" aria-label="On this page">{f'<p>On this page</p><ul>{toc}</ul>' if toc else ''}</aside></div>'''
    write(urlof(path)+'index.html',shell(root,f'{t} | {SITE}',info['goal'] or f'{t} in Godot {VERSION}',main,'has-rail','course',rail=True))
    terms=collections.Counter(w for w in re.findall(r'[a-z][a-z0-9_]{3,}',txt(doc).lower()))
    return path,dict(h=[x[2] for x in heads if x[0] in(2,3)][:30],mins=mins,terms=terms,aids=[q['aid'] for q in info['issues']])
def cls(path):
    d=json.load(open(f'{JSON}/{path}.fjson'));root='../../';doc=clean_body(d['body'],path,root,MAN,None,True);heads=slug_heads(doc)
    t=lxml.html.fromstring('<p>'+d['title']+'</p>').text_content()
    brief=''
    top=doc.xpath('./section') or [doc]
    for p in top[0].xpath('./p'):
        s=txt(p)
        if s and not s.startswith(('Inherits:','Inherited By:')): brief=s;break
    toc=''.join(f'<li class="l2"><a href="#{hid}">{esc(x)}</a></li>' for lv,hid,x,_ in heads if lv==2)
    name=path.split('/')[-1]
    main=f'''<div class="work api">
<aside class="dock" id="dock"><div class="dock-head"><label for="api-filter">Find a class</label><input id="api-filter" type="search" placeholder="Sprite2D" autocomplete="off" data-api-filter></div><nav aria-label="Classes"><ul class="tree flat" data-api-list data-current="{name}"></ul></nav></aside>
<main id="main" class="lesson ref"><p class="crumb"><a href="{root}classes/">API reference</a></p><h1>{esc(t)}</h1>
{f'<details class="toc-m"><summary>On this page{ico("chev","turn")}</summary><ul>{toc}</ul></details>' if toc else ''}
<div class="prose">{ser(doc)}</div><p class="source">From the <a href="{DOCS_URL}{path}.html" rel="noopener">Godot class reference</a> by {AUTHORS}, MIT licence.</p></main>
<aside class="toc" aria-label="On this page">{f'<p>On this page</p><ul>{toc}</ul>' if toc else ''}</aside></div>'''
    write(path+'/index.html',shell(root,f'{t} | Godot {VERSION} API | {SITE}',brief or f'{t} class reference',main,'has-rail','api',canonical=f'{DOCS_URL}{path}.html',rail=True))
    return name,t,brief
def run(job): return globals()[job[0]](job[1])

def main():
    ap=argparse.ArgumentParser()
    for a in('json','docs','img','manifest','out'): ap.add_argument('--'+a,required=True)
    ap.add_argument('--repo',default='RicoHQ/godot-nodebook');ap.add_argument('--public',default='https://ricohq.github.io/godot-nodebook/');ap.add_argument('--no-classes',action='store_true')
    a=ap.parse_args();import time
    issues=load_issues();diagnostics(a.docs,issues);order=toc_order(a.docs);titles={}
    stages=[];stage_of={}
    seen=set()
    for ph,pd,ss in PHASES:
        for slug,title,out,fam,groups in ss:
            gs=[]
            for gn,items in groups:
                les=[]
                for it in items:
                    if it.endswith('/'):
                        c=[os.path.relpath(p,a.docs)[:-4] for p in glob.glob(f'{a.docs}/{it}*.rst') if not p.endswith('/index.rst')]
                        c.sort(key=lambda p:(order.get(p,9e9),p))
                    else: c=[it]
                    for p in c:
                        if p not in seen: seen.add(p);les.append(p)
                gs.append((gn,les))
            st=dict(slug=slug,title=title,out=out,fam=fam,phase=ph,groups=gs,lessons=[p for _,l in gs for p in l]);stages.append(st)
    for s in stages:
        for p in s['lessons']: stage_of[p]=s
    ORD=[p for s in stages for p in s['lessons']]
    allp={os.path.relpath(p,a.docs)[:-4] for d in('about','getting_started','tutorials','community','engine_details') for p in glob.glob(f'{a.docs}/{d}/**/*.rst',recursive=True)}
    left=sorted(allp-set(ORD));bad=[p for p in left if not p.endswith('index')]
    if bad: raise SystemExit(f'not placed: {bad}')
    nog=[p for p in ORD if not issues.get(p,{}).get('issues')]
    if nog: raise SystemExit(f'no issues: {nog}')
    for p in ORD:
        t=json.load(open(f'{a.json}/{p}.fjson'))['title'];titles[p]=html.unescape(re.sub('<[^>]+>','',t))
    titles['about/introduction']='About Godot and its docs'
    for k,v in {'tutorials/3d/global_illumination/introduction_to_global_illumination':None}.items(): pass
    shutil.rmtree(a.out,ignore_errors=True);os.makedirs(a.out)
    g=dict(OUT=a.out,JSON=a.json,MAN=json.load(open(a.manifest)),STAGES=stages,STAGE_OF=stage_of,ORDER=ORD,TITLES=titles,ISSUES=issues,REPO=a.repo,PUB=a.public,STAMP=str(int(time.time())))
    # identity of stage dicts must survive pickling: workers get everything through init
    init(g)
    jobs=[('lesson',p) for p in ORD]
    cj=[] if a.no_classes else [('cls','classes/'+os.path.basename(p)[:-6]) for p in sorted(glob.glob(a.json+'/classes/class_*.fjson'))]
    with ProcessPoolExecutor(os.cpu_count(),initializer=init,initargs=(g,)) as ex:
        L=dict(ex.map(run,jobs,chunksize=8));C=list(ex.map(run,cj,chunksize=16))
    import pages;pages.build(g|dict(L=L,C=C,docs=a.docs,left=left,base=re.sub(r'^https?://[^/]+','',a.public),mod=globals()))
    A=a.out+'/assets';shutil.copytree(HERE+'/static',A,dirs_exist_ok=True);shutil.copytree(a.img,A+'/img')
    if os.path.isdir(a.json+'/_downloads'): shutil.copytree(a.json+'/_downloads',A+'/downloads')
    open(a.out+'/.nojekyll','w').close()
    print(len(ORD),'lessons',len(stages),'stages',sum(len(issues[p]['issues']) for p in ORD),'issues',len(C),'classes')
if __name__=='__main__': main()
