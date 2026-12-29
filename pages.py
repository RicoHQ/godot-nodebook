"""Home, stage, fix-finder, API index, credits, 404, redirects and the search data."""
import json,os,re,glob,math,collections,html
from html import escape as esc
def build(g):
    m=g['mod'];write,shell,footer,ico,md,urlof=(m[k] for k in('write','shell','footer','ico','md','urlof'))
    ST,ORD,T,IS,L,C=g['STAGES'],g['ORDER'],g['TITLES'],g['ISSUES'],g['L'],g['C'];SITE,VER,AUTH=m['SITE'],m['VERSION'],m['AUTHORS'];DOCS=m['DOCS_URL']
    n_iss=sum(len(IS[p]['issues']) for p in ORD);N=len(ORD);nst=len(ST)
    mins=lambda s:sum(L[p]['mins'] for p in s['lessons'])
    def dur(x): return f'{x} min' if x<60 else f'{round(x/60)} h' if x>=90 else '1 h'
    # ---- home ----
    phases=collections.OrderedDict()
    for s in ST: phases.setdefault(s['phase'],[]).append(s)
    pdesc={p[0]:p[1] for p in __import__('stages').PHASES}
    tree=''
    for ph,ss in phases.items():
        rows=''.join(f'''<li><a class="stage-row" href="stage/{s['slug']}/" data-fam="{s['fam']}">{ico('ring')}<span class="s-name">{esc(s['title'])}</span><span class="s-out">{esc(s['out'])}</span><span class="s-meta" data-stage-text="{s['slug']}">{len(s['lessons'])} lessons</span><span class="prog" data-stage="{s['slug']}"><i></i></span></a></li>''' for s in ss)
        tree+=f'<section class="phase"><div class="phase-h"><h3>{esc(ph)}</h3><p>{esc(pdesc[ph])}</p></div><ul class="tree big">{rows}</ul></section>'
    legend=''.join(f'<li data-fam="{f}">{ico("ring")}{t}</li>' for f,t in (('node','Core'),('n2d','2D'),('n3d','3D'),('ui','Interface'),('anim','Animation, audio and effects'),('res','Code, files and tools')))
    pop=[('getting_started/first_2d_game/03.coding_the_player',0),('tutorials/scripting/nodes_and_scene_instances',0),('tutorials/physics/physics_introduction',0),('tutorials/assets_pipeline/importing_images',0),('tutorials/export/exporting_for_web',0),('tutorials/ui/size_and_anchors',0)]
    popular=''.join(f'<li><a href="{urlof(p)}#issue-{i+1}">{ico("warn")}<span>{md(IS[p]["issues"][i]["q"])}</span></a></li>' for p,i in pop)
    first=urlof(ORD[0])
    home=f'''<main id="main" class="home">
<section class="hero"><div class="hero-in"><div class="hero-copy">
<h1>Learn Godot {VER}, and fix what breaks on the way</h1>
<p>The whole Godot manual as a course: {N} lessons in {nst} stages. Each lesson ends with its common issues, why they happen and how to fix them.</p>
<div class="acts"><a class="btn main" href="{first}" data-continue>Start the first lesson</a><a class="btn" href="fix/">Fix a problem</a></div>
</div>
<figure class="demo" data-demo><canvas width="640" height="380" tabindex="0" role="img" aria-label="A small top-down character. Without the fix it covers 566 pixels per second diagonally and 400 straight. With the fix it is always 400."></canvas>
<figcaption><p class="demo-q">{ico('warn')}The player moves faster diagonally</p>
<label class="demo-fix"><input type="checkbox" data-demo-fix><code>velocity = velocity.normalized() * speed</code></label>
<p class="demo-read"><output data-demo-speed>400</output> pixels per second. <span>Click the view and use the arrow keys, or drag.</span></p></figcaption></figure>
</div></section>
<section class="where"><h2>Where are you now?</h2><ul>
<li><a href="stage/set-up/"><strong>I've never made a game</strong><span>Install Godot, look around, then learn the core ideas.</span></a></li>
<li><a href="stage/first-2d-game/"><strong>I can code, but Godot is new</strong><span>Go straight to a finished 2D game in {len([s for s in ST if s['slug']=='first-2d-game'][0]['lessons'])} lessons.</span></a></li>
<li><a href="#course"><strong>I know Godot and need one topic</strong><span>Pick any stage below. They stand on their own.</span></a></li>
<li><a href="fix/"><strong>Something is broken</strong><span>Paste the error or describe what you see.</span></a></li></ul></section>
<section class="course" id="course"><div class="course-in"><h2>The course</h2><ul class="legend" aria-label="Ring colours">{legend}</ul>{tree}</div></section>
<section class="stuck"><h2>Stuck right now?</h2><form action="fix/" class="fix-form"><label for="hq">Paste an error or describe the problem</label><div><input id="hq" name="q" type="search" placeholder="Cannot call method 'play' on a null value" autocomplete="off"><button class="btn main">Find the fix</button></div></form><ul class="pop">{popular}</ul></section>
</main>{footer('')}'''
    write('index.html',shell('',f'{SITE}: learn Godot {VER} step by step',f'A complete, free Godot {VER} course: {N} lessons in {nst} stages, with the common issues and fixes for every step.',home,'home-page','',canonical=g['PUB']))
    # ---- stages ----
    for i,s in enumerate(ST):
        R='../../';secs=''
        for gn,les in s['groups']:
            if not les: continue
            rows=''.join(f'''<li><a href="{R}{urlof(p)}" data-lesson="{p}">{ico('ring')}<span class="l-name">{esc(T[p])}</span><span class="l-goal">{md(IS[p]['goal'])}</span><span class="l-meta">{L[p]['mins']} min</span></a></li>''' for p in les)
            secs+=(f'<h2>{esc(gn)}</h2>' if gn else '')+f'<ol class="lessons">{rows}</ol>'
        iss=[(p,k,q) for p in s['lessons'] for k,q in enumerate(IS[p]['issues'],1)]
        step=max(1,len(iss)//8);pick=iss[::step][:8]
        il=''.join(f'<li><a href="{R}{urlof(p)}#issue-{k}">{ico("warn")}<span>{md(q["q"])}</span></a></li>' for p,k,q in pick)
        pv=ST[i-1] if i else None;nx=ST[i+1] if i+1<nst else None
        nav=(f'<a class="prev" href="../{pv["slug"]}/"><small>Previous stage</small>{esc(pv["title"])}</a>' if pv else '<span></span>')+(f'<a class="next" href="../{nx["slug"]}/"><small>Next stage</small>{esc(nx["title"])}</a>' if nx else '')
        body=f'''<main id="main" class="stage" data-fam="{s['fam']}"><header class="stage-h"><div><p class="crumb"><a href="{R}#course">{esc(s['phase'])}</a> <span>Stage {i+1} of {nst}</span></p><h1>{esc(s['title'])}</h1><p class="goal">{esc(s['out'])}</p>
<p class="stage-m"><span data-stage-text="{s['slug']}">{len(s['lessons'])} lessons</span> <span>about {dur(mins(s))} of reading</span> <span>{len(iss)} common issues</span></p><div class="prog" data-stage="{s['slug']}"><i></i></div><a class="btn main" href="{R}{urlof(s['lessons'][0])}" data-stage-start="{s['slug']}">Start this stage</a></div></header>
<div class="stage-b"><div class="stage-l">{secs}</div><aside class="stage-i"><h2>What goes wrong here</h2><ul class="pop">{il}</ul><a href="{R}fix/?stage={s['slug']}">See all {len(iss)} issues in this stage</a></aside></div><nav class="pager" aria-label="Stage order">{nav}</nav></main>{footer(R)}'''
        write(f'stage/{s["slug"]}/index.html',shell(R,f'{s["title"]} | {SITE}',s['out'],body,'','course'))
    # ---- fix finder ----
    opts='<option value="">All stages</option>'+''.join(f'<option value="{s["slug"]}">{esc(s["title"])}</option>' for s in ST)
    body=f'''<main id="main" class="fixer"><h1>Fix a problem</h1><p class="goal">Paste an error message or describe what you see. {n_iss} known issues, each with its cause and fix.</p>
<form class="fix-form" role="search" onsubmit="return false"><label for="fq">Error or symptom</label><div><input id="fq" type="search" autocomplete="off" placeholder="body_entered never fires" data-fix-q><select aria-label="Stage" data-fix-stage>{opts}</select></div></form>
<p class="fix-count" role="status" data-fix-count></p><div class="fix-list" data-fix-list></div><button type="button" class="btn" data-fix-more hidden>Show more</button>
<noscript><p>The search needs JavaScript. Every lesson also lists its own issues at the end.</p></noscript></main>{footer('../')}'''
    write('fix/index.html',shell('../',f'Fix a Godot problem | {SITE}',f'Search {n_iss} common Godot {VER} issues by error message or symptom.',body,'','fix'))
    # ---- api index ----
    s=open(g['docs']+'/classes/index.rst',encoding='utf-8-sig').read();groups=[]
    for mm in re.finditer(r'^([^\n]+)\n=+\n+\.\. toctree::\n(.*?)(?=^\S[^\n]*\n=+\n|\Z)',s,re.S|re.M):
        groups.append((mm.group(1).strip(),re.findall(r'^\s+(class_\S+)',mm.group(2),re.M)))
    info={n:(t,b) for n,t,b in C};gi={}
    out=''
    for k,(gn,cs) in enumerate(groups):
        cs=[c for c in cs if c in info]
        for c in cs: gi[c]=k
        out+=f'<section class="api-g"><h2>{esc(gn)} <small>{len(cs)}</small></h2><ul>'+''.join(f'<li><a href="{c}/">{esc(info[c][0])}</a></li>' for c in cs)+'</ul></section>'
    body=f'''<main id="main" class="api-index"><h1>API reference</h1><p class="goal">Every class in Godot {VER}: {len(C)} pages of properties, methods, signals and constants.</p>
<label class="api-f">Filter by name <input type="search" data-api-index-filter autocomplete="off" placeholder="Timer"></label>{out}<p class="api-none" hidden>No class with that name. <a href="{DOCS}classes/">Check the official reference</a>.</p></main>{footer('../')}'''
    write('classes/index.html',shell('../',f'Godot {VER} API reference | {SITE}',f'All {len(C)} classes of Godot {VER}.',body,'','api',canonical=DOCS+'classes/index.html'))
    # ---- credits ----
    body=f'''<main id="main" class="plain prose"><h1>Credits and changes</h1>
<p>{SITE} is an unofficial, free course. It isn't made or endorsed by the Godot Foundation.</p>
<h2>Where the lessons come from</h2><p>The lessons are adapted from the <a href="https://docs.godotengine.org/en/{VER}/">Godot Engine {VER} documentation</a> by {AUTH}, licensed under <a href="https://creativecommons.org/licenses/by/3.0/">Creative Commons Attribution 3.0</a>. The class reference comes from the same authors under the <a href="https://github.com/godotengine/godot/blob/master/LICENSE.txt">MIT licence</a>.</p>
<h2>What was changed</h2><ul><li>Pages were put in a new order, as {nst} stages of a course.</li><li>Each lesson got a goal. The first two games got checklists.</li><li>{n_iss} common issues with causes and fixes were added. {n_iss-22} are new text. The other 22 are taken from the C# error code pages.</li><li>The design, search and navigation are new. Images were compressed, and large animations became videos.</li></ul>
<h2>Found a mistake?</h2><p>Check the original page, linked at the end of each lesson, first. For errors in the common issues or the site itself, <a href="https://github.com/{g['REPO']}/issues">open an issue on GitHub</a>.</p>
<h2>Fonts</h2><p>Recursive by Arrow Type and Atkinson Hyperlegible Next by the Braille Institute, both under the SIL Open Font License.</p>
<h2>Privacy</h2><p>No accounts, cookies or tracking. Your progress is stored only in this browser. <button type="button" class="btn" data-reset>Clear my progress</button></p></main>{footer('../')}'''
    write('credits/index.html',shell('../',f'Credits | {SITE}',f'Sources, licences and changes.',body))
    # ---- 404 ----
    b=g['base'];body=f'''<main id="main" class="plain"><h1>This page doesn't exist</h1><p class="goal">The link may be old, or the page was moved into a course stage.</p><p><button type="button" class="btn main" data-search>Search the site</button> <a class="btn" href="{b}">Go to the course</a></p></main>{footer(b)}'''
    write('404.html',shell(b,f'Page not found | {SITE}','Page not found',body))
    # ---- redirects for section index pages that became stages ----
    red=0
    for p in g['left']+['classes/index_','tutorials/index']:
        if p.endswith('_') : continue
        d=os.path.dirname(p);hit=next((s for s in ST for q in s['lessons'] if q.startswith(d+'/')),None);u=urlof(p);r='../'*u.count('/')
        to=r+(f'stage/{hit["slug"]}/' if hit and p!='tutorials/index' else '#course')
        write(u+'index.html',f'<!DOCTYPE html><meta charset="utf-8"><title>Moved</title><meta http-equiv="refresh" content="0;url={to}"><link rel="canonical" href="{to}"><a href="{to}">Continue to the course</a>');red+=1
    # ---- data ----
    si={s['slug']:i for i,s in enumerate(ST)}
    df=collections.Counter(w for p in ORD for w in L[p]['terms'])
    def top(p): return ' '.join(w for w,_ in sorted(((w,c*math.log(N/df[w])) for w,c in L[p]['terms'].items() if df[w]<N*.3),key=lambda x:-x[1])[:28])
    data=dict(stages=[dict(s=s['slug'],t=s['title'],f=s['fam']) for s in ST],
      lessons=[[T[p],p,si[g['STAGE_OF'][p]['slug']],IS[p]['goal'],L[p]['h'],top(p)] for p in ORD],
      issues=[[q['q'],q['why'],q['fix'],i,k] for i,p in enumerate(ORD) for k,q in enumerate(IS[p]['issues'],1)],
      classes=[[t,n,b,gi.get(n,9)] for n,t,b in C])
    os.makedirs(g['OUT']+'/assets/data',exist_ok=True)
    J=lambda n,o:open(f'{g["OUT"]}/assets/data/{n}.json','w',encoding='utf-8').write(json.dumps(o,ensure_ascii=False,separators=(',',':')))
    J('search',data)
    names={n:t for n,t,_ in C};mm=[];cnt=0
    for f in sorted(glob.glob(g['docs']+'/classes/class_*.rst')):
        c=os.path.basename(f)[:-4]
        if c not in names: continue
        k=collections.OrderedDict();cn=''
        for cn_,kind,nm in re.findall(r'^\.\. _class_([^:\n]+?)_(method|property|signal|constant|annotation|private_method)_([^:\n]+):$',open(f,encoding='utf-8-sig').read(),re.M):
            l=k.setdefault(kind,[])
            if nm not in l: l.append(nm);cnt+=1
            cn=cn_
        if k: mm.append([c,cn,k])
    J('members',mm)
    urls=['']+[f'stage/{s["slug"]}/' for s in ST]+['fix/','credits/']+[urlof(p) for p in ORD]
    write('sitemap.xml','<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+''.join(f'<url><loc>{g["PUB"]}{u}</loc></url>' for u in urls)+'</urlset>')
    write('robots.txt',f'User-agent: *\nAllow: /\nSitemap: {g["PUB"]}sitemap.xml\n')
    print('redirects',red,'members',cnt,'groups',[(a,len(b)) for a,b in groups])
