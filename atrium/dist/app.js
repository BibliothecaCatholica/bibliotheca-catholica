
const $=s=>document.querySelector(s),main=$('#main'),search=$('#search')
const esc=v=>String(v??'').replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;')
const icon=d=>`<svg viewBox="0 0 24 24" aria-hidden="true"><path stroke-linejoin="round" stroke-linecap="round" d="${d}"/></svg>`
const book=icon('M12 6Q7 3 2 5V19Q7 17 12 20Q17 17 22 19V5Q17 3 12 6V20')
const git='https://jcalepos146.github.io/',bc='https://bibliothecacatholica.com/'
const apps=[
['Eodem Sensu','Dogmatic theology','Trace Catholic doctrine through the councils, creeds and papal definitions collected in Denzinger’s Enchiridion.',git+'denzinger/'],
['Lectionarium','Liturgy & prayer','Explore rites and calendars, then open a guide to Mass or the daily office in your tradition.',git+'LECTIONARIUM/'],
['The Rule of Faith and Grace','Jacques-Bénigne Bossuet','Read Bossuet on grace, the Eucharist and authority in his History of the Variations.',git+'Bossuet-Rule-of-Faith-and-Grace/'],
['Bibliotheca Catholica','Doctors & authors','Meet the Doctors of the Church and explore their works, translations and source editions.',bc+'doctors/'],
['Theology Quiz','Personal assessment','Compare your answers with historical theological schools and explore your doctrine profile across twelve axes.',git+'Definitive-Catholic-Theology-Quiz/']]
const db=new Map(),all=[],saved=JSON.parse(localStorage.shelf||'[]'),recent=JSON.parse(localStorage.recent||'[]')
let slide=0,mode=0,limit=30,list=[],revision,books
function add(id,i,title,sub,detail='',url='',extra={}){let a={id,i,title,sub,detail,url,...extra};all.push(a);db.set(id,a);return a}
function track(id){if(!db.has(id))return;let k=recent.indexOf(id);if(k>=0)recent.splice(k,1);recent.unshift(id);recent.length=Math.min(60,recent.length);localStorage.recent=JSON.stringify(recent)}
const save=id=>`<button class="save ${saved.includes(id)?'yes':''}" data-save="${esc(id)}" aria-pressed="${saved.includes(id)}" aria-label="${saved.includes(id)?'Unsave':'Save'} ${esc(db.get(id).title)}">${icon('M6 3H18V21L12 16L6 21Z')}</button>`
const art=i=>`<div class="art ${i===4?'q':''}" style="--i:${i};--y:${['-88%','-12%','-15%','-12%','0%'][i]}"><img alt="" src="${i===4?'quiz':'art'}.webp"></div>`
const row=a=>`<div class="row"><a href="#${a.id}"><strong>${esc(a.title)}</strong><span class="small">${esc(a.sub)}</span></a>${save(a.id)}</div>`
const ext=(url,name)=>`<a class="btn" href="${esc(url)}" target="_blank" rel="noopener noreferrer">${esc(name)}</a>`
const tab=(id,label)=>`<button class="tab ${mode===id?'on':''}" data-tab="${id}">${label}</button>`
const page=id=>`<a class="trail" href="#${id}">${id==='home'?'Discover':esc(db.get(id).title)}</a>`
function hero(){
 let i=[0,3,2][slide],a=apps[i],pics=['hero.webp','art.webp','art.webp']
 return `<section class="hero" style="--pic:url(${pics[slide]});--pos:${['center 44%','right 20%','66.66% 14%'][slide]};--size:${slide?'400% auto':'cover'}"><div class="copy"><div class="tag">${book} Featured collection</div><h1>${a[0]}</h1><p>${a[2]}</p><div class="buttons"><a class="btn primary" href="#app${i}">${book} Explore collection</a>${save('app'+i)}</div></div><div class="controls"><button aria-label="Previous feature" data-slide="${(slide+2)%3}">${icon('M15 5L8 12L15 19')}</button>${[0,1,2].map(n=>`<button class="dot ${n===slide?'active':''}" aria-label="Feature ${n+1}" data-slide="${n}"></button>`).join('')}<button aria-label="Next feature" data-slide="${(slide+1)%3}">${icon('M9 5L16 12L9 19')}</button></div></section>`
}
function home(){
 return hero()+`<div class="line"><h2>Collections</h2><button id="view" class="small">${localStorage.compact==='1'?'Grid view':'List view'}</button></div><div class="grid ${localStorage.compact==='1'?'compact':''}">${apps.map(([title,sub],i)=>`<div class="card"><a href="#app${i}">${art(i)}<div class="desc"><h3>${title}</h3><span class="small">${sub}</span></div></a>${save('app'+i)}</div>`).join('')}</div><div class="line"><h2>${recent.length?'Continue exploring':'Suggested reading'}</h2>${recent.length?'<a class="link" href="#history">All history</a>':''}</div>`+(recent.length?recent.slice(0,4):['w-confessions','d-1839','a-thomas-aquinas',all.find(x=>x.i===2&&x.parts).id]).map(x=>db.get(x)).filter(Boolean).map(row).join('')
}
function rows(){return list.slice(0,limit).map(row).join('')+(list.length>limit?'<button class="btn more" id="more">Show more</button>':'')}
function results(items,empty='No matching items. Try a different search.'){list=items;return `<div id="rows">${items.length?rows():`<p class="empty">${empty}</p>`}</div>`}
function app(a){
 let i=a.i,subset=all.filter(x=>x.i===i&&!x.app),tabs='',lead=''
 if(i===3){tabs=['Doctors','All authors','Works','PRDL'].map((t,n)=>tab(n,t)).join('');subset=subset.filter(x=>mode===0?x.author?.doctor:mode===1?x.author:mode===2?x.work:x.prdl);lead=`<div class="line"><h2>Read in Atrium</h2><a class="link" href="#prdl">Reformation studies</a></div>${row(db.get('w-confessions'))}`}
 if(i===0){lead=`<div class="tabs">${['sources/','dogmatica/','research/','#continuity'].map((p,n)=>ext(a.url+p,['Source Library','Dogmatica','Research Atlas','Continuity'][n])).join('')}</div>`}
 if(i===1){let fam=[...new Set(subset.map(x=>x.family))];tabs=['All',...fam].map((t,n)=>tab(n,esc(t))).join('');if(mode)subset=subset.filter(x=>x.family===fam[mode-1])}
 return `${page('home')}<div class="tag">${esc(a.sub)}</div><h1>${a.title}</h1><p class="sub">${a.detail}</p><div class="buttons">${i===4?'<a class="btn primary" href="#assessment">Open assessment</a>':i===1?ext(a.url+'#/sanctuary','Pray today'):''}${ext(a.url,'Original site')}${save(a.id)}</div>${lead}<div class="tabs">${tabs}</div><h2>${subset.length.toLocaleString()} ${['entries','traditions','sections',['Doctors of the Church','authors','works','PRDL authors'][mode],'assessment questions'][i]}</h2>${results(subset)}`
}
function detail(a){
 let out=`${page('app'+a.i)}<div class="tag">${esc(a.sub)}</div><h1>${esc(a.title)}</h1><p class="sub">${esc(a.detail)}</p><div class="buttons">${save(a.id)}${a.url?ext(a.url,a.prdl?'View PRDL bibliography':['Read entry','Open tradition','Original section','Author page','Original quiz'][a.i]):''}${a.i===4?'<a class="btn primary" href="#assessment">Open assessment</a>':''}</div>`
 if(a.prdl){
 out+='<p class="empty">Suggested study topic. Groupings are editorial. PRDL links to editions at other libraries.</p>'
 if(a.prdl.editions.length)out+='<h2>Selected editions</h2>'+a.prdl.editions.map(e=>`<div class="row"><a href="${esc(e.source)}" target="_blank" rel="noopener"><strong>${esc(e.title)}</strong><small>${esc(e.label)}</small></a></div>`).join('')
 }
 if(a.author){let w=all.filter(o=>o.work&&o.work.authorId===a.author.id);out+=`<div class="line"><h2>Works in this catalog</h2></div>`+results(w,'See the author page for additional sources.')}
 if(a.work){
 let author=db.get('a-'+a.work.authorId)
 if(author)out+=`<div class="tabs">${page(author.id)}</div>`
 if(a.work.id==='confessions')out+=`<div class="line"><h2>Read in Atrium</h2></div>${books.map(row).join('')}<a class="link" href="pg-3296.txt">Complete edition and source notices</a>`
 out+='<div class="line"><h2>Source editions</h2></div>'+a.work.editions.map(e=>`<div class="row"><a href="${esc(e.source)}" target="_blank" rel="noopener"><strong>${esc(e.label)} · ${esc(e.language)}</strong><span class="small">${esc(e.editionCredit||e.sourceTitle)} ${esc(e.rights)}</span></a></div>`).join('')
 }
 if(a.parts){
 let seq=a.book?books:all.filter(x=>x.i===2&&x.parts),n=seq.indexOf(a)
 out+=`<article>${a.parts.map(p=>`<p>${esc(p)}</p>`).join('')}</article><div class="buttons">${n?`<a class="btn" href="#${seq[n-1].id}">Previous</a>`:''}${n+1<seq.length?`<a class="btn" href="#${seq[n+1].id}">Next ${a.book?'book':'section'}</a>`:''}${a.book?'<a class="link" href="#w-confessions">Edition & notices</a>':''}</div>`
 }
 if(a.options)out+=a.options.map(o=>`<div class="row">${esc(o[0])}</div>`).join('')
 return out
}
function render(){
 let id=location.hash.slice(1)||'home',a=db.get(id),q=search.value.trim().toLowerCase(),out=''
 document.querySelectorAll('nav a').forEach(n=>n.classList.toggle('on',!q&&n.hash==='#'+(['saved','history'].includes(id)?id:'home')))
 if(q){
 let hits=all.filter(x=>x.index.includes(q)).sort((x,y)=>Number(y.title.toLowerCase().includes(q))-Number(x.title.toLowerCase().includes(q)))
 let tabs=['All',...apps.map(x=>x[0])].map((t,i)=>tab(i,t)).join('')
 if(mode)hits=hits.filter(x=>x.i===mode-1)
 out=`<h1>Search results</h1><div class="tabs">${tabs}</div><p class="sub">${hits.length.toLocaleString()} matches for “${esc(search.value)}”</p>`+results(hits)
 }else if(id==='prdl'){out=page('app3')+'<h1>Reformation studies</h1><p class="sub">A selective guide to authors in the Post-Reformation Digital Library. Reading groups describe debates, not judgments of orthodoxy.</p>'+results(all.filter(x=>x.prdl))}else if(id==='saved'||id==='history'){
 let lib=id==='saved';out=`<h1>${lib?'My Library':'History'}</h1><p class="sub">${lib?'Bookmarked collections and passages on this device.':'Recently opened on this device.'}</p>${!lib&&recent.length?'<button class="link" id="clear">Clear history</button>':''}`+results((lib?saved:recent).map(k=>db.get(k)).filter(Boolean),lib?'Select the bookmark beside any item to keep it here.':'Open a collection to begin.')
 }else if(id==='credits')out=`${page('home')}<h1>Sources & editions</h1><p class="sub">Atrium is an independent interface. Catalogs are snapshots. The original projects remain the reference for updates.</p>${apps.map((x,i)=>`<div class="row"><a href="${x[3]}">${x[0]}</a>${ext('https://github.com/jcalepos146/'+['denzinger','LECTIONARIUM','Bossuet-Rule-of-Faith-and-Grace','bibliotheca-catholica','Definitive-Catholic-Theology-Quiz'][i],'Repository')}</div>`).join('')}<article>Author and work metadata from <a class="link" href="${bc}licensing/">Bibliotheca Catholica</a> (CC0 1.0), revision ${revision.slice(0,10)}. The Confessions, translated by E. B. Pusey, retains its <a class="link" href="pg-3296.txt">Project Gutenberg #3296 notices</a>. Public domain in the US. Check local terms elsewhere. Other editions retain their respective rights. Collection illustrations are AI-generated.</article>`
 else if(id==='assessment')out=page('app4')+'<iframe title="Theology assessment" src="quiz.html"></iframe>'
 else if(a)out=a.app?app(a):detail(a)
 else out=home()
 main.innerHTML=(!q&&(!a&&['','home'].includes(id)))?out:'<div class="page">'+out+'</div>'
 document.title=(q?'Search':a?.title||main.querySelector('h1')?.textContent||'Library')+' · Atrium'
}
function route(){limit=30;mode=0;search.value='';track(location.hash.slice(1));render();window.scrollTo(0,0)}
function init([[entries,trad,sections],lib,txt,qs,prdl]){
 revision=lib.revision
 apps.forEach(([name,sub,d,u],i)=>add('app'+i,i,name,sub,d,u,{app:true}))
 lib.authors.sort((a,b)=>a.name.localeCompare(b.name)).forEach(a=>add('a-'+a.id,3,a.name,(a.doctor?'Doctor of the Church · ':'')+a.era_label,a.summary,a.page_url,{author:a}))
 lib.works.forEach(w=>add('w-'+w.id,3,w.title,w.author,w.description,'',{work:w}))
 books=txt.split(/^(?=BOOK [IVX]+\s*$)/m).slice(1).map((s,i)=>add('book'+i,3,'Confessions · '+s.split('\n')[0].trim(),'Augustine of Hippo · E. B. Pusey','Project Gutenberg #3296','',{}))
 txt.split(/^(?=BOOK [IVX]+\s*$)/m).slice(1).forEach((s,i)=>Object.assign(books[i],{book:true,parts:s.split('*** END OF THE PROJECT')[0].split('\n').slice(1).join('\n').trim().split(/\r?\n\s*\r?\n/)}))
 sections.forEach(([id,no,title,parts])=>add(id,2,title,'Bossuet · '+id.split('-')[1].toUpperCase()+' · § '+no,'',apps[2][3]+'#'+id,{parts}))
 trad.forEach(([id,t,d,c,f])=>add('t-'+id,1,t,'Lectionarium · '+f,[d,c].filter(Boolean).join(' '),apps[1][3]+'#/t/'+id,{family:f}))
 qs.forEach(([id,q,options])=>add('q'+id,4,q,'Theology Quiz · Question preview','Answer in the assessment to include your response in a profile.','',{options}))
 prdl.forEach(x=>add('prdl-'+x.id,3,x.name,'PRDL · '+x.dates+' · '+x.group+(x.downloads?' · '+x.downloads+' editions':''),x.topic,x.url,{prdl:x}))
 entries.forEach(([id,t])=>add('d-'+id,0,t||'Denzinger '+id,'Denzinger · '+id,'',apps[0][3]+'n/'+encodeURIComponent(id)+'/'))
 all.forEach(a=>a.index=[a.title,a.sub,a.detail,...(a.prdl?.editions||[]).map(e=>e.title),...(a.parts||[])].join(' ').toLowerCase())
 window.onhashchange=route
 search.oninput=()=>{limit=30;mode=0;render();window.scrollTo(0,0)}
 document.onkeydown=e=>{if(e.key==='/'&&e.target!==search){e.preventDefault();search.focus()}if(e.key==='Escape'&&search.value)route()}
 document.onclick=e=>{
 let t=e.target.closest('button,a');if(!t)return
 if(t.tagName==='A'){if(t.getAttribute('href')===location.hash&&search.value)route();return}
 let {save:id,tab,slide:s}=t.dataset
 if(id){let j=saved.indexOf(id);if(j<0)saved.unshift(id);else saved.splice(j,1);localStorage.shelf=JSON.stringify(saved);if(location.hash==='#saved'&&!search.value)render();else document.querySelectorAll('[data-save]').forEach(b=>{if(b.dataset.save===id)b.outerHTML=save(id)})}
 if(s!=null){slide=+s;$('.hero').outerHTML=hero()}
 if(tab!=null){mode=+tab;limit=30;render()}
 if(t.id==='more'){limit+=30;$('#rows').innerHTML=rows()}
 if(t.id==='view'){localStorage.compact=localStorage.compact==='1'?'0':'1';render()}
 if(t.id==='clear'){recent.length=0;localStorage.removeItem('recent');render()}
 }
 route()
}
Promise.all(['catalog.json','library.json','pg-3296.txt','questions.json','authors-prdl.json'].map(async p=>{let r=await fetch(p);if(!r.ok)throw Error(p);return p.endsWith('txt')?r.text():r.json()})).then(init).catch(err=>{console.error(err);main.textContent='Could not open this library. Reload to try again.'})
