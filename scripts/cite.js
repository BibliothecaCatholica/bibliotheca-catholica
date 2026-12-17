/* Paragraph links and citations on reading pages (static chapter pages and the reader).
   Every hosted paragraph already has a stable anchor, id="reading-p-N": N is the paragraph's block number in the hosted
   TXT (blank-line blocks, splitText() in scripts/library.js), so it never changes while the text's bytes do not, and the
   reader, reading plans, and the text search all use the same numbers. Without JavaScript the anchors still work.
   With it, each paragraph gets one small button (no text node, so the paragraph's textContent, which saved highlights
   are measured against, does not change) that opens a menu: Copy link, Copy citation. Nothing is sent anywhere. */
(function(root){
'use strict';
var SITE='https://bibliothecacatholica.com';
function translators(list){return (list||[]).filter(function(c){return c&&/translator/i.test(c.role||'')}).map(function(c){return String(c.name).split(/, (?=[0-9])/)[0]})}
function oxford(xs){return xs.length<3?xs.join(' and '):xs.slice(0,-1).join(', ')+', and '+xs[xs.length-1]}
function stop(s){s=String(s||'').trim();return !s?'':/[.!?][”"’]?$/.test(s)?s:/”$/.test(s)?s.slice(0,-1)+'.”':s+'.'}
/* The citation: author, title, translator, part, the edition as credited on the page, the site, and the paragraph URL.
   info: {author, title, translators: [names], part, edition, url} */
function citation(info){
 return [stop(info.author),stop(info.title),info.translators&&info.translators.length?stop('Translated by '+oxford(info.translators)):'',
  stop(info.part),stop(info.edition),'Bibliotheca Catholica.',info.url].filter(Boolean).join(' ');
}
/* The paragraph's public link. A paragraph inside a designed edition's chapter (or story) page links to that page,
   which works without JavaScript; any other paragraph links to its place in the reader. */
function paragraphUrl(wid,eid,n,parts,kind){
 var x=(parts||[]).filter(function(p){return n>=p[3]&&n<=p[4]})[0];
 if(x)return SITE+'/work/'+wid+'/'+(kind||'ch')+'/'+x[0]+'/#reading-p-'+n;
 return SITE+'/#/read/'+wid+'/'+eid+'/'+Math.floor(n/35)+'/'+n;
}
function partLabel(x,noun){if(!x)return '';var lead=noun+' '+x[1];
 return /^([0-9]+|[IVXLC]+)$/.test(x[1])&&x[2].toLowerCase().indexOf(lead.toLowerCase())!==0?lead+', “'+x[2]+'”':x[2]}

var UI={menu:null,btn:null,info:null};
function copy(text){
 if(navigator.clipboard&&navigator.clipboard.writeText)return navigator.clipboard.writeText(text).catch(function(){return fallback(text)});
 return fallback(text);
 function fallback(t){return new Promise(function(ok,no){var a=document.createElement('textarea');a.value=t;a.setAttribute('readonly','');a.style.position='fixed';a.style.opacity='0';document.body.appendChild(a);a.select();var done=false;try{done=document.execCommand('copy')}catch(err){}a.remove();(done?ok:no)()})}
}
function menu(){
 if(UI.menu)return UI.menu;
 var m=document.createElement('div');m.className='pmenu';m.id='bc-pmenu';m.setAttribute('role','dialog');m.setAttribute('aria-label','Link or cite this paragraph');m.hidden=true;
 m.innerHTML='<div class="pmenu-row"><button type="button" class="btn ghost" data-k="link">Copy link</button><button type="button" class="btn ghost" data-k="cite">Copy citation</button></div>'+
  '<p class="pmenu-cite" tabindex="-1"></p><p class="pmenu-status small" role="status" aria-live="polite"></p>';
 m.addEventListener('click',function(ev){var b=ev.target.closest('button[data-k]');if(!b||!UI.info)return;var k=b.getAttribute('data-k'),t=k==='link'?UI.info.url:citation(UI.info),s=m.querySelector('.pmenu-status');
  copy(t).then(function(){s.textContent=k==='link'?'Link copied.':'Citation copied.'},function(){s.textContent='Could not copy. Select the text above and copy it.';var c=m.querySelector('.pmenu-cite');c.textContent=t;c.focus();var r=document.createRange();r.selectNodeContents(c);var sel=getSelection();sel.removeAllRanges();sel.addRange(r)})});
 m.addEventListener('keydown',function(ev){if(ev.key==='Escape'){ev.stopPropagation();close(true)}
  else if(ev.key==='Tab'){var f=Array.prototype.slice.call(m.querySelectorAll('button')),i=f.indexOf(document.activeElement);if(ev.shiftKey&&i===0){ev.preventDefault();f[f.length-1].focus()}else if(!ev.shiftKey&&i===f.length-1){ev.preventDefault();f[0].focus()}}});
 document.addEventListener('mousedown',function(ev){if(!m.hidden&&!m.contains(ev.target)&&ev.target!==UI.btn)close(false)});
 addEventListener('hashchange',function(){close(false)});
 addEventListener('scroll',function(){if(!m.hidden&&!m.contains(document.activeElement))close(false);else if(!m.hidden)close(true)},{passive:true});
 document.body.appendChild(m);UI.menu=m;return m;
}
function close(restore){var m=UI.menu;if(!m||m.hidden)return;m.hidden=true;if(UI.btn){UI.btn.setAttribute('aria-expanded','false');if(restore&&document.body.contains(UI.btn))UI.btn.focus()}UI.btn=null;UI.info=null}
function open(btn,info){
 var m=menu();if(UI.btn===btn&&!m.hidden){close(true);return}close(false);
 UI.btn=btn;UI.info=info;btn.setAttribute('aria-expanded','true');
 m.querySelector('.pmenu-cite').textContent=citation(info);m.querySelector('.pmenu-status').textContent='';m.hidden=false;
 // placed in the viewport (position:fixed) under the button, or above it when there is no room; scrolling closes it
 var r=btn.getBoundingClientRect(),w=Math.min(m.offsetWidth||360,innerWidth-16),h=m.offsetHeight,left=Math.min(Math.max(8,r.right-w),innerWidth-w-8),top=r.bottom+6;
 if(top+h+8>innerHeight&&r.top-h-6>8)top=r.top-h-6;
 m.style.left=left+'px';m.style.top=Math.max(8,top)+'px';m.querySelector('button').focus({preventScroll:true});
}
/* decorate(article, ctx): ctx.info(n) returns the citation info for paragraph n. */
function decorate(article,ctx){
 if(!article||!document.createElement)return;
 Array.prototype.forEach.call(article.querySelectorAll('p[id^="reading-p-"]'),function(p){
  if(p.lastElementChild&&p.lastElementChild.classList.contains('pmark'))return;
  var n=Number(p.id.slice(10)),b=document.createElement('button');b.type='button';b.className='pmark';
  var lead=p.textContent.replace(/[_\[\]]/g,'').trim().split(/\s+/).slice(0,6).join(' ');
  b.setAttribute('aria-label','Link or cite the paragraph beginning “'+lead+'”');b.setAttribute('aria-haspopup','dialog');b.setAttribute('aria-expanded','false');b.setAttribute('aria-controls','bc-pmenu');
  b.addEventListener('click',function(ev){ev.preventDefault();open(b,ctx.info(n))});p.appendChild(b);
 });
}
/* Static chapter and story pages: the article carries the work, edition, and part as data attributes (tools/build_static.py). */
function staticPage(){
 var art=document.querySelector('article.reading-text[data-cite-work]');if(!art)return;var d=art.dataset;
 var tr=d.citeTranslators?d.citeTranslators.split('|'):[];
 decorate(art,{info:function(n){return {author:d.citeAuthor,title:d.citeTitle,translators:tr,part:d.citePart,edition:d.citeEdition,url:SITE+location.pathname+'#reading-p-'+n}}});
}
/* The reader (scripts/library.js read()): the same controls on the section shown. */
function reader(article,w,e){
 var T=(root.TEXT_PAGES||{})[w.id],parts=T&&T.edition===e.id?T.i:[],kind=T&&T.k==='story'?'story':'ch',noun=T&&T.k==='story'?'Story':'Chapter';
 decorate(article,{info:function(n){var x=parts.filter(function(p){return n>=p[3]&&n<=p[4]})[0];
  return {author:w.author,title:w.title,translators:translators(e.contributors),part:partLabel(x,noun),edition:e.editionCredit||e.label,url:paragraphUrl(w.id,e.id,n,parts,kind)}}});
}
var api={citation:citation,paragraphUrl:paragraphUrl,translators:translators,partLabel:partLabel,decorate:decorate,reader:reader,staticPage:staticPage};
if(typeof module!=='undefined'&&module.exports)module.exports=api;
root.BCCite=api;
if(typeof document!=='undefined'){if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',staticPage);else staticPage()}
})(typeof window!=='undefined'?window:globalThis);
