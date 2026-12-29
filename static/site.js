(()=>{'use strict';
const D=document,R=D.documentElement,ROOT=R.dataset.root||'',$=(s,e=D)=>e.querySelector(s),$$=(s,e=D)=>[...e.querySelectorAll(s)];
const store={get(k,d){try{const v=localStorage.getItem(k);return v?JSON.parse(v):d}catch{return d}},set(k,v){try{localStorage.setItem(k,JSON.stringify(v))}catch{}}};
const esc=s=>s.replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const md=s=>esc(s).replace(/`([^`]+)`/g,'<code>$1</code>');
const ico=(n,c='')=>`<svg class="i ${c}" aria-hidden="true"><use href="#i-${n}"/></svg>`;
const url=p=>ROOT+(p.endsWith('index')?p.slice(0,-5):p+'/');
let cache={};const load=n=>cache[n]||=fetch(ROOT+'assets/data/'+n+'.json').then(r=>{if(!r.ok)throw Error(r.status);return r.json()}).catch(e=>{delete cache[n];throw e});

/* theme */
$('[data-theme-toggle]')?.addEventListener('click',()=>{const dark=R.dataset.theme?R.dataset.theme==='dark':matchMedia('(prefers-color-scheme:dark)').matches;R.dataset.theme=dark?'light':'dark';try{localStorage.setItem('nb-theme',R.dataset.theme)}catch{}});

/* lesson drawer on small screens */
const mb=$('[data-menu]');
if(mb){const set=o=>{D.body.classList.toggle('nav-open',o);mb.setAttribute('aria-expanded',o)};
 mb.addEventListener('click',e=>{e.stopPropagation();set(!D.body.classList.contains('nav-open'))});
 D.addEventListener('click',e=>{if(D.body.classList.contains('nav-open')&&!e.target.closest('.dock'))set(false)});
 D.addEventListener('keydown',e=>{if(e.key==='Escape')set(false)})}
$('[data-jump]')?.addEventListener('change',e=>location.href=e.target.value);
const cur=$('.dock [aria-current]');if(cur){const d=$('.dock');d.scrollTop=Math.max(0,cur.offsetTop-d.clientHeight/2.6)}

/* progress */
let done=store.get('nb-done',{});
const lesson=$('main[data-path]');
if(lesson)store.set('nb-last',{p:lesson.dataset.path,t:lesson.dataset.title});
function paint(){
 $$('[data-lesson]').forEach(a=>{const y=!!done[a.dataset.lesson];$('use',a).setAttribute('href',y?'#i-done':'#i-ring');a.classList.toggle('is-done',y)});
 $$('[data-done]').forEach(b=>{const y=!!done[b.dataset.done];b.classList.toggle('is-done',y);b.textContent=y?'Done. Undo?':'Mark as done';b.setAttribute('aria-pressed',y)})}
async function stages(){
 if(!$('[data-stage]')||!Object.keys(done).length){$$('[data-stage] i').forEach(i=>i.style.width='0');return}
 const d=await load('search'),n={},c={};
 for(const l of d.lessons){const s=d.stages[l[2]].s;n[s]=(n[s]||0)+1;if(done[l[1]])c[s]=(c[s]||0)+1}
 $$('[data-stage]').forEach(e=>{const s=e.dataset.stage;$('i',e).style.width=100*(c[s]||0)/n[s]+'%';e.closest('.stage-row')?.classList.toggle('started',!!c[s])});
 $$('[data-stage-text]').forEach(e=>{const s=e.dataset.stageText;e.textContent=c[s]?`${c[s]} of ${n[s]} done`:`${n[s]} lessons`});
 const st=$('[data-stage-start]');if(st&&c[st.dataset.stageStart]){const nx=d.lessons.find(l=>d.stages[l[2]].s===st.dataset.stageStart&&!done[l[1]]);if(nx){st.href=url(nx[1]);st.textContent='Continue: '+nx[0]}}}
paint();stages().catch(()=>{});
$$('[data-done]').forEach(b=>b.addEventListener('click',()=>{const p=b.dataset.done;done[p]?delete done[p]:done[p]=1;store.set('nb-done',done);paint();stages().catch(()=>{})}));
const last=store.get('nb-last'),ct=$('[data-continue]');if(ct&&last?.p){ct.href=url(last.p);ct.textContent='Continue: '+last.t}
const checks=store.get('nb-checks',{});$$('[data-check]').forEach(c=>{c.checked=!!checks[c.dataset.check];c.addEventListener('change',()=>{checks[c.dataset.check]=c.checked;store.set('nb-checks',checks)})});
$('[data-reset]')?.addEventListener('click',e=>{done={};['nb-done','nb-last','nb-checks'].forEach(k=>{try{localStorage.removeItem(k)}catch{}});e.target.textContent='Progress cleared'});

/* code tabs: one choice for the whole site */
const name=b=>b.textContent.trim();
function pick(set,btn){$$('[role=tab]',set).forEach(t=>{const on=t===btn;t.setAttribute('aria-selected',on);t.tabIndex=on?0:-1;const p=D.getElementById(t.getAttribute('aria-controls'));if(p)p.hidden=!on})}
const sets=$$('.sphinx-tabs');
const all=n=>sets.forEach(s=>{const b=$$('.group-tab[role=tab]',s).find(t=>name(t)===n);if(b)pick(s,b)});
const lang=store.get('nb-lang');if(lang)all(lang);
sets.forEach(s=>s.addEventListener('click',e=>{const b=e.target.closest('[role=tab]');if(!b)return;const y=b.getBoundingClientRect().top;
 if(b.classList.contains('group-tab')){all(name(b));store.set('nb-lang',name(b))}else pick(s,b);scrollBy({top:b.getBoundingClientRect().top-y,behavior:'instant'})}));
$$('[role=tablist]').forEach(l=>l.addEventListener('keydown',e=>{const t=$$('[role=tab]',l),i=t.indexOf(D.activeElement);const k={ArrowRight:1,ArrowLeft:-1}[e.key];if(!k||i<0)return;e.preventDefault();const n=t[(i+k+t.length)%t.length];n.click();n.focus()}));

/* copy buttons */
$$('.code pre').forEach(p=>{const b=D.createElement('button');b.className='copy';b.type='button';b.textContent='Copy';b.addEventListener('click',async()=>{const t=p.innerText.replace(/\n$/,'');try{await navigator.clipboard.writeText(t)}catch{const r=D.createRange();r.selectNodeContents(p);const s=getSelection();s.removeAllRanges();s.addRange(r);D.execCommand('copy')}b.textContent='Copied';setTimeout(()=>b.textContent='Copy',1500)});p.parentElement.append(b)});

/* outline highlight */
const links=$$('.toc a');if(links.length){const map=new Map(links.map(a=>[D.getElementById(decodeURIComponent(a.hash.slice(1))),a]).filter(x=>x[0]));const els=[...map.keys()];
 const f=()=>{let on=null;for(const e of els)if(e.getBoundingClientRect().top<innerHeight*.28)on=e;links.forEach(a=>a.classList.toggle('on',a===map.get(on)))};let q;addEventListener('scroll',()=>{if(!q)q=requestAnimationFrame(()=>{q=0;f()})},{passive:true});f()}

/* images and looping clips */
D.addEventListener('click',e=>{const i=e.target;if(i.matches?.('.prose img:not(.glyph)')&&!i.closest('a:not(.image-reference)')&&i.naturalWidth>200){e.preventDefault();const d=D.createElement('dialog');d.className='zoom';const c=i.cloneNode();c.removeAttribute('width');c.removeAttribute('height');c.loading='eager';d.append(c);D.body.append(d);d.addEventListener('click',()=>d.close());d.addEventListener('close',()=>d.remove());d.showModal()}});
const clips=$$('video[data-anim]');if(clips.length&&!matchMedia('(prefers-reduced-motion:reduce)').matches){const io=new IntersectionObserver(es=>es.forEach(x=>{if(x.isIntersecting)x.target.play().catch(()=>{});else x.target.pause()}),{threshold:.35});clips.forEach(v=>{v.muted=true;io.observe(v)})}

/* ---- search ---- */
const STOP=new Set('the a an is are of to in on my it i and or for with when does do not what how why at be this that have has can from work works working doesn doesnt don cant isn no get nothing something'.split(' '));
const SAME=[[/null instance/g,'null value'],[/\bnil\b/g,'null'],[/tile map/g,'tilemap'],[/game ?pad|joystick/g,'controller'],[/crashes|crashing/g,'crash'],[/colour/g,'color']];
const toks=q=>{q=q.toLowerCase();for(const[a,b]of SAME)q=q.replace(a,b);const t=(q.match(/[a-z0-9_#+@]+(?:\.[0-9]+)?/g)||[]);const k=t.filter(w=>!STOP.has(w));return k.length?k:t};
const stem=w=>w.length>4?w.replace(/(ing|ed|es|s)$/,''):w;
function hit(text,w){const i=text.indexOf(w);if(i<0)return 0;return(i===0||/[^a-z0-9]/.test(text[i-1]))?(text.length===i+w.length||/[^a-z0-9]/.test(text[i+w.length]||' ')?1:.8):.35}
const score=(ws,fields,wt)=>{let s=0,n=0,m=0;ws.forEach((w,i)=>{const r=wt?wt[i]:1;m+=r;let b=0;for(const[t,k]of fields)b=Math.max(b,k*hit(t,w),k*.85*hit(t,stem(w)));if(b){n+=r;s+=b*r}});return n?s*(n/m)**1.6:0};
const mark=(h,ws)=>{if(!ws.length)return h;const re=new RegExp('('+ws.map(w=>stem(w).replace(/[.*+?^${}()|[\]\\]/g,'\\$&')).filter(w=>w.length>1).join('|')+')','gi');return re.source==='()'?h:h.split(/(<[^>]+>|&\w+;)/).map((p,i)=>i%2?p:p.replace(re,'<mark>$1</mark>')).join('')};
function findIssues(d,q,stage){const ws=toks(q),low=q.toLowerCase().trim();const out=[];
 d.issues.forEach(x=>{x.q||=x[0].toLowerCase();x.w||=x[1].toLowerCase();x.f||=x[2].toLowerCase()});
 const wt=ws.map(w=>{let n=0;for(const x of d.issues)if(x.q.includes(w)||x.w.includes(w))n++;return .35+Math.log((d.issues.length+1)/(n+1))/6});
 d.issues.forEach((x,i)=>{const l=d.lessons[x[3]];if(stage&&d.stages[l[2]].s!==stage)return;if(!ws.length){out.push([1,x,l]);return}
  let s=score(ws,[[x.q,5],[x.w,2],[x.f,1.8],[l[0].toLowerCase(),1.6]],wt);if(low.length>6&&x.q.replace(/[`"…]/g,'').includes(low.replace(/[`"]/g,'')))s+=12;if(s>.8)out.push([s,x,l])});
 return ws.length?out.sort((a,b)=>b[0]-a[0]):out}

/* fix finder page */
const fq=$('[data-fix-q]');
if(fq){const sel=$('[data-fix-stage]'),list=$('[data-fix-list]'),cnt=$('[data-fix-count]'),more=$('[data-fix-more]');const P=new URLSearchParams(location.search);fq.value=P.get('q')||'';sel.value=P.get('stage')||'';let n=25,res=[];
 const draw=()=>{const ws=toks(fq.value);list.innerHTML=res.slice(0,n).map(([,x,l])=>`<article class="issue"><h3>${ico('warn')}<span>${mark(md(x[0]),ws)}</span></h3><dl><dt>Why</dt><dd>${md(x[1])}</dd><dt>Fix</dt><dd>${md(x[2])}</dd></dl><p class="from">In <a href="${url(l[1])}#issue-${x[4]}">${esc(l[0])}</a></p></article>`).join('');more.hidden=res.length<=n};
 const run=async()=>{cnt.textContent='Loading issues';let d;try{d=await load('search')}catch{cnt.textContent="The issue list didn't load. Check your connection and reload the page.";return}
  res=findIssues(d,fq.value,sel.value);if(fq.value.trim()&&res.length)res=res.filter(r=>r[0]>res[0][0]*.32);n=25;const q=fq.value.trim();
  cnt.innerHTML=res.length?(q?`${res.length} matching ${res.length===1?'issue':'issues'}, best match first`:`${res.length} issues`):'Nothing matches. Try fewer words, or only the part of the error after the colon.';draw();
  const u=new URLSearchParams();if(q)u.set('q',q);if(sel.value)u.set('stage',sel.value);history.replaceState(null,'',location.pathname+(u.size?'?'+u:''))};
 let t;fq.addEventListener('input',()=>{clearTimeout(t);t=setTimeout(run,110)});sel.addEventListener('change',run);more.addEventListener('click',()=>{n+=25;draw()});run()}

/* search palette */
let pal;
function open(){if(!pal){pal=D.createElement('dialog');pal.className='pal';pal.setAttribute('aria-label','Search');pal.innerHTML=`<div class="pal-in">${ico('search')}<input type="search" placeholder="Search lessons, fixes and API" aria-label="Search" autocomplete="off" spellcheck="false"><button type="button" aria-label="Close search">${ico('close')}</button></div><div class="pal-out"><p class="pal-none">Type a topic, an error message, a class or a method.</p></div>`;D.body.append(pal);
  const inp=$('input',pal),out=$('.pal-out',pal);let sel=0,id=0;
  $('button',pal).onclick=()=>pal.close();pal.addEventListener('click',e=>{if(e.target===pal)pal.close();else if(e.target.closest('a'))pal.close()});
  const go=()=>{const a=$$('a',out);a.forEach((x,i)=>x.setAttribute('aria-selected',i===sel));a[sel]?.scrollIntoView({block:'nearest'})};
  const row=(h,ic,t,s,f='')=>`<a href="${h}"${f?` data-fam="${f}"`:''}>${ico(ic)}<span>${t}</span><small>${s}</small></a>`;
  async function run(){const q=inp.value.trim(),me=++id;if(!q){out.innerHTML='<p class="pal-none">Type a topic, an error message, a class or a method.</p>';return}
   let d;try{d=await load('search')}catch{out.innerHTML='<p class="pal-none">Search didn\'t load. Check your connection and try again.</p>';return}if(me!==id)return;
   const ws=toks(q),lq=q.toLowerCase().replace(/[\s()]/g,'');
   d.lessons.forEach(l=>l.x||=[l[0].toLowerCase(),l[3].toLowerCase(),l[4].join(' | ').toLowerCase(),l[5],l[1]]);const wt=ws.map(w=>{let n=0;for(const l of d.lessons)if(l.x[0].includes(w)||l.x[1].includes(w)||l.x[2].includes(w))n++;return .3+Math.log((d.lessons.length+1)/(n+1))/6});
   const L=d.lessons.map(l=>[score(ws,[[l.x[0],6],[l.x[1],2.6],[l.x[2],2.8],[l.x[3],1.6],[l.x[4],1.4]],wt),l]).filter(x=>x[0]>.7).sort((a,b)=>b[0]-a[0]).slice(0,7);
   const I=findIssues(d,q).slice(0,5).filter(x=>x[0]>2);
   const C=d.classes.map(c=>{const n=c[0].toLowerCase();return[n===lq?10:n.startsWith(lq)?6-n.length/40:n.includes(lq)?3-n.length/40:0,c]}).filter(x=>x[0]>0).sort((a,b)=>b[0]-a[0]).slice(0,5);
   const parts=[];
   if(C.length&&C[0][0]===10)parts.push(['API',C.map(([,c])=>row(ROOT+'classes/'+c[1]+'/','ring',mark(esc(c[0]),[lq]),esc(c[2])))]);
   if(L.length)parts.push(['Lessons',L.map(([,l])=>row(url(l[1]),'ring',mark(esc(l[0]),ws),esc(d.stages[l[2]].t)+': '+esc(l[3].replace(/`/g,'')),d.stages[l[2]].f))]);
   if(I.length)parts.push(['Common issues',I.map(([,x,l])=>row(url(l[1])+'#issue-'+x[4],'warn',mark(md(x[0]),ws),esc(x[2].replace(/`/g,''))))]);
   if(C.length&&C[0][0]!==10)parts.push(['API',C.map(([,c])=>row(ROOT+'classes/'+c[1]+'/','ring',mark(esc(c[0]),[lq]),esc(c[2])))]);
   const show=()=>{sel=0;out.innerHTML=parts.map(([h,r])=>`<h2>${h}</h2>${r.join('')}`).join('')||'<p class="pal-none">Nothing matches. Try one word, or a class name such as Timer.</p>';go()};show();
   if(lq.length>2){let m;try{m=await load('members')}catch{return}if(me!==id)return;const [cn,mn]=lq.includes('.')?lq.split('.'):['',lq];const r=[];
    if(mn)for(const[c,n,k]of m){if(cn&&!n.toLowerCase().startsWith(cn))continue;for(const kind in k)for(const x of k[kind]){const t=x.toLowerCase();if(t.includes(mn))r.push([(t===mn?10:t.startsWith(mn)?6:2)-t.length/50-n.length/200,c,n,kind,x])}}
    r.sort((a,b)=>b[0]-a[0]);if(r.length){parts.push(['Methods, properties and signals',r.slice(0,8).map(([,c,n,kind,x])=>row(ROOT+'classes/'+c+'/#'+`class-${n}-${kind}-${x}`.toLowerCase().replace(/[^a-z0-9]+/g,'-').replace(/^-|-$/g,''),'ring',mark(esc(n+'.'+x),[mn]),kind.replace('private_','virtual ')))]);const s=sel;show();sel=s;go()}}}
  let t;inp.addEventListener('input',()=>{clearTimeout(t);t=setTimeout(run,90)});
  pal.addEventListener('keydown',e=>{const a=$$('a',out);if(e.key==='ArrowDown'||e.key==='ArrowUp'){e.preventDefault();if(a.length){sel=(sel+(e.key==='ArrowDown'?1:-1)+a.length)%a.length;go()}}else if(e.key==='Enter'&&D.activeElement===inp&&a[sel]){e.preventDefault();a[sel].click()}})}
 pal.showModal();const i=$('input',pal);i.focus();i.select();load('search').catch(()=>{})}
$$('[data-search]').forEach(b=>b.addEventListener('click',open));
D.addEventListener('keydown',e=>{if((e.key==='k'&&(e.ctrlKey||e.metaKey))||(e.key==='/'&&!/^(INPUT|TEXTAREA|SELECT)$/.test(D.activeElement.tagName))){e.preventDefault();if(!pal?.open)open()}});
if(/Mac|iP/.test(navigator.platform))$$('.find kbd').forEach(k=>k.textContent='⌘ K');

/* API lists */
const al=$('[data-api-list]');
if(al)load('search').then(d=>{const c=[...d.classes].sort((a,b)=>a[0].localeCompare(b[0])),f=$('[data-api-filter]');const draw=()=>{const q=f.value.toLowerCase().trim();const r=q?c.filter(x=>x[0].toLowerCase().includes(q)):c;al.innerHTML=r.map(x=>`<li><a href="../${x[1]}/"${x[1]===al.dataset.current?' aria-current="page"':''}><span>${esc(x[0])}</span></a></li>`).join('')||'<li class="tree-group">No class with that name</li>'};draw();f.addEventListener('input',draw);const k=$('[aria-current]',al);if(k){const o=$('.dock');o.scrollTop=k.offsetTop-o.clientHeight/2.6}}).catch(()=>{});
$('[data-api-index-filter]')?.addEventListener('input',e=>{const q=e.target.value.toLowerCase().trim();let any=0;$$('.api-g').forEach(g=>{let n=0;$$('li',g).forEach(l=>{const y=l.textContent.toLowerCase().includes(q);l.hidden=!y;n+=y});g.hidden=!n;any+=n});$('.api-none').hidden=!!any});

/* hero demo: diagonal speed with and without normalized() */
const demo=$('[data-demo]');
if(demo){const cv=$('canvas',demo),g=cv.getContext('2d'),fix=$('[data-demo-fix]'),out=$('[data-demo-speed]'),still=matchMedia('(prefers-reduced-motion:reduce)').matches;
 const W=640,H=380,U=22,dpr=Math.min(2,devicePixelRatio||1);cv.width=W*dpr;cv.height=H*dpr;
 const css=n=>getComputedStyle(demo).getPropertyValue(n).trim();
 let x=130,y=290,trail=[],keys={},drag=null,user=false,leg=0,lt=0,td=0,face=0,shown=-1;const S=400*.42;
 const legs=[[1,0,1.55],[-1,-1,1.05],[1,0,1.55],[-1,1,1.05]];
 const K={ArrowRight:[1,0],ArrowLeft:[-1,0],ArrowUp:[0,-1],ArrowDown:[0,1],d:[1,0],a:[-1,0],w:[0,-1],s:[0,1]};
 cv.addEventListener('keydown',e=>{const k=K[e.key]?e.key:e.key.toLowerCase();if(K[k]&&!e.ctrlKey&&!e.metaKey){e.preventDefault();keys[k]=1;take()}});
 addEventListener('keyup',e=>{delete keys[e.key];delete keys[e.key.toLowerCase()]});cv.addEventListener('blur',()=>keys={});
 const pt=e=>{const r=cv.getBoundingClientRect();return[(e.clientX-r.left)*W/r.width,(e.clientY-r.top)*H/r.height]};
 cv.addEventListener('pointerdown',e=>{cv.setPointerCapture(e.pointerId);drag=pt(e);take()});cv.addEventListener('pointermove',e=>{if(drag)drag=pt(e)});['pointerup','pointercancel'].forEach(n=>cv.addEventListener(n,()=>drag=null));
 fix.addEventListener('change',()=>{trail=[];if(still&&!user)pose();draw(0)});
 function take(){if(!user){user=true;trail=[]}if(!run){run=true;p=performance.now();requestAnimationFrame(tick)}}
 function dir(dt){if(drag){let a=drag[0]-x,b=drag[1]-y;return Math.hypot(a,b)<12?[0,0]:[Math.abs(a)>10?Math.sign(a)*(Math.abs(a)>Math.abs(b)*.41?1:0):0,Math.abs(b)>10?Math.sign(b)*(Math.abs(b)>Math.abs(a)*.41?1:0):0]}
  if(user){let a=0,b=0;for(const k in keys){a+=K[k][0];b+=K[k][1]}return[Math.sign(a),Math.sign(b)]}
  lt+=dt;const l=legs[leg];if(lt>l[2]/(l[0]&&l[1]&&!fix.checked?1:l[0]&&l[1]?1/1.414:1)){lt=0;leg=(leg+1)%4;if(leg===0){trail=[];x=130;y=290}if(leg===2){}}return legs[leg]}
 function step(dt){let[a,b]=dir(dt);let v=Math.hypot(a,b);const m=v?(fix.checked?1/v:1):0;const sp=Math.round(v*m*400);
  x=Math.max(U+24,Math.min(W-24,x+a*m*S*dt));y=Math.max(U+30,Math.min(H-30,y+b*m*S*dt));if(v)face=Math.atan2(b,a);
  td+=dt;if(v&&td>.1){td=0;trail.push([x,y,sp>401]);if(trail.length>64)trail.shift()}if(sp!==shown){shown=sp;out.textContent=sp;out.classList.toggle('hot',sp>401)}}
 function pose(){trail=[];let a=130,b=290;for(let i=0;i<16;i++){trail.push([a,b,false]);a+=S*.1}const m=fix.checked?.7071:1;for(let i=0;i<10;i++){a-=S*.1*m;b-=S*.1*m;trail.push([a,b,!fix.checked])}x=a;y=b;face=-2.36;const s=fix.checked?400:566;out.textContent=s;out.classList.toggle('hot',s>401)}
 function draw(){g.setTransform(dpr,0,0,dpr,0,0);g.fillStyle='#262c47';g.fillRect(0,0,W,H);g.lineWidth=1;g.strokeStyle='#323a5c';g.beginPath();for(let i=U;i<W;i+=40){g.moveTo(i+.5,U);g.lineTo(i+.5,H)}for(let j=U;j<H;j+=40){g.moveTo(U,j+.5);g.lineTo(W,j+.5)}g.stroke();
  g.fillStyle='#1b2036';g.fillRect(0,0,W,U);g.fillRect(0,0,U,H);g.strokeStyle='#5a6490';g.fillStyle='#98a2c6';g.font='500 11px RecMono,monospace';g.beginPath();
  for(let i=0;i<W-U;i+=8){const m=i%80===0;g.moveTo(U+i+.5,U);g.lineTo(U+i+.5,U-(m?14:4));if(m)g.fillText(i,U+i+4,11)}for(let j=0;j<H-U;j+=8){const m=j%80===0;g.moveTo(U,U+j+.5);g.lineTo(U-(m?14:4),U+j+.5)}g.stroke();
  for(const[a,b,h]of trail){g.fillStyle=h?'#ffb37f':'#8da5f3';g.beginPath();g.arc(a,b,3.2,0,7);g.fill()}
  g.save();g.translate(x,y);g.fillStyle='#00a5b84d';g.strokeStyle='#4fd8e6';g.lineWidth=1.5;g.beginPath();g.roundRect(-19,-27,38,54,19);g.fill();g.stroke();
  g.fillStyle='#e8edff';g.beginPath();g.roundRect(-12,-19,24,38,12);g.fill();const ex=Math.cos(face)*4,ey=Math.sin(face)*4;g.fillStyle='#232840';g.beginPath();g.arc(-4.5+ex,-6+ey,2.6,0,7);g.arc(4.5+ex,-6+ey,2.6,0,7);g.fill();g.restore()}
 let run=false,p=0,vis=true;function tick(t){if(!vis||D.hidden){run=false;return}const dt=Math.min(.05,(t-p)/1000);p=t;step(dt);draw();requestAnimationFrame(tick)}
 if(still){pose();draw()}else{const io=new IntersectionObserver(e=>{vis=e[0].isIntersecting;if(vis&&!run){run=true;p=performance.now();requestAnimationFrame(tick)}});io.observe(cv);D.addEventListener('visibilitychange',()=>{if(!D.hidden&&vis&&!run){run=true;p=performance.now();requestAnimationFrame(tick)}})}
 D.fonts?.ready.then(draw)}
})();
