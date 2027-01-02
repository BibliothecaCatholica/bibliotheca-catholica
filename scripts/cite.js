/* Paragraph links and citations on reading pages (static chapter pages and the reader).
   Every hosted paragraph already has a stable anchor, id="reading-p-N": N is the paragraph's block number in the hosted
   TXT (blank-line blocks, splitText() in scripts/library.js), so it never changes while the text's bytes do not, and the
   reader, reading plans, and the text search all use the same numbers. Without JavaScript the anchors still work.
   With it, each paragraph gets one small button (no text node, so the paragraph's textContent, which saved highlights
   are measured against, does not change) that opens a menu: Copy link, Copy citation. Nothing is sent anywhere. */
(function(root){
'use strict';
var SITE='https://bibliothecacatholica.com';
function personName(n){n=String(n||'').split(/, (?=[0-9-])/)[0].replace(/\s*\([^)]*\)/g,'').replace(/,\s*-?\d+\??\s*-?\s*\d*\??\s*$/,'').trim();var m=/^([^,]+),\s*([^,]+)$/.exec(n);return m?m[2].trim()+' '+m[1].trim():n}
function translators(list){return (list||[]).filter(function(c){return c&&/translator/i.test(c.role||'')}).map(function(c){return personName(c.name)})}
function oxford(xs){return xs.length<3?xs.join(' and '):xs.slice(0,-1).join(', ')+', and '+xs[xs.length-1]}
function stop(s){s=String(s||'').trim();return !s?'':/[.!?][”"’]?$/.test(s)?s:/”$/.test(s)?s.slice(0,-1)+'.”':s+'.'}
/* The citation: author, title, translator, part, the edition as credited on the page, the site, and the paragraph URL.
   info: {author, title, translators: [names], part, edition, url} */
function citation(info){
 return [stop(info.author),stop(info.title),info.translators&&info.translators.length?stop('Translated by '+oxford(info.translators)):'',
  stop(info.part),stop(info.edition),'Bibliotheca Catholica.',info.url].filter(Boolean).join(' ');
}
/* MLA-style citation string for a paragraph. */
function citationMLA(info){
 var parts=[];
 if(info.author)parts.push(stop(info.author));
 if(info.part)parts.push('"'+String(info.part).replace(/^"|"$/g,'').trim().replace(/\.$/,'')+'."');
 var work=String(info.title||'').trim();
 if(work){
  var tail=work;
  if(info.translators&&info.translators.length)tail+=', translated by '+oxford(info.translators);
  if(info.edition)tail+=', '+String(info.edition).replace(/\.$/,'').trim();
  tail+=', Bibliotheca Catholica';
  if(info.url)tail+=', '+info.url;
  parts.push(tail+'.');
 }
 return parts.filter(Boolean).join(' ');
}
/* Clean plain-text quote followed by Chicago-style citation. */
function quoteWithCitation(quoteText,info){
 var q=String(quoteText||'').replace(/\s+/g,' ').trim();
 if(!q)return citation(info);
 return '"'+q+'"\n\n'+citation(info);
}
/* Pure client-side HTML5 canvas PNG Quote Card generator (1200x675, serif parchment style, zero external deps). */
function _wrapLines(ctx,text,maxWidth,maxLines){
 var words=String(text||'').replace(/\s+/g,' ').trim().split(' ').filter(Boolean);
 var lines=[],line='';
 for(var i=0;i<words.length;i++){
  var test=line?line+' '+words[i]:words[i];
  if(ctx.measureText(test).width>maxWidth&&line){
   lines.push(line);line=words[i];
   if(maxLines&&lines.length===maxLines-1){
    var rest=words.slice(i).join(' ');
    if(ctx.measureText(rest).width>maxWidth){
     var cut=line;
     for(var j=i+1;j<words.length;j++){
      var nxt=cut+' '+words[j];
      if(ctx.measureText(nxt+'...').width<=maxWidth)cut=nxt;else break;
     }
     lines.push(cut.replace(/[,;:.\-]+$/,'')+'...');
     return lines;
    }
    lines.push(rest);
    return lines;
   }
  }else{line=test}
 }
 if(line)lines.push(line);
 return lines;
}
function renderQuoteCard(quoteText,info){
 if(typeof document==='undefined'||!document.createElement)return null;
 var c=document.createElement('canvas');c.width=1200;c.height=675;
 var ctx=c.getContext('2d');if(!ctx)return null;
 // Warm parchment ground and subtle double rule
 ctx.fillStyle='#FBF8F1';ctx.fillRect(0,0,1200,675);
 ctx.strokeStyle='#D8CFC0';ctx.lineWidth=3;ctx.strokeRect(28,28,1144,619);
 ctx.strokeStyle='#E6DFD2';ctx.lineWidth=1;ctx.strokeRect(38,38,1124,599);
 // Header eyebrow
 ctx.fillStyle='#7A6A55';ctx.font='600 18px Georgia, "Times New Roman", serif';
 ctx.textBaseline='top';ctx.fillText('BIBLIOTHECA CATHOLICA',72,68);
 // Quote excerpt
 var cleanQ=String(quoteText||'').replace(/\s+/g,' ').trim();
 if(cleanQ.length>340)cleanQ=cleanQ.slice(0,337).replace(/\s+\S*$/,'').replace(/[,;:.\-]+$/,'')+'...';
 ctx.fillStyle='#241E17';ctx.font='italic 34px Georgia, "Times New Roman", serif';
 var qLines=_wrapLines(ctx,'\u201C'+cleanQ+'\u201D',1056,8);
 var y=132;
 for(var i=0;i<qLines.length;i++){ctx.fillText(qLines[i],72,y);y+=50}
 // Attribution
 var attrY=Math.max(y+28,480);
 ctx.strokeStyle='#C7B9A3';ctx.lineWidth=1.5;ctx.beginPath();ctx.moveTo(72,attrY-16);ctx.lineTo(220,attrY-16);ctx.stroke();
 ctx.fillStyle='#241E17';ctx.font='700 24px Georgia, "Times New Roman", serif';
 ctx.fillText(String(info.author||'').trim(),72,attrY);
 var workLine=String(info.title||'').trim()+(info.part?', '+info.part:'');
 ctx.fillStyle='#5C4E3C';ctx.font='20px Georgia, "Times New Roman", serif';
 ctx.fillText(workLine,72,attrY+34);
 // Bottom watermark bar with edition & canonical URL
 ctx.fillStyle='#F2ECE0';ctx.fillRect(40,576,1120,60);
 ctx.fillStyle='#6E604C';ctx.font='15px Georgia, "Times New Roman", serif';
 var edText=String(info.edition||'Verified public-domain edition').trim();
 if(edText.length>72)edText=edText.slice(0,69)+'...';
 ctx.fillText(edText,72,598);
 var urlText=String(info.url||SITE).replace(/^https?:\/\//,'');
 if(urlText.length>62)urlText=urlText.slice(0,59)+'...';
 var uw=ctx.measureText(urlText).width;
 ctx.fillText(urlText,1128-uw,598);
 var slug=String(info.workId||info.title||'quote').toLowerCase().replace(/[^a-z0-9]+/g,'-').replace(/^-|-$/g,'')||'quote';
 var fn=slug+(info.para!=null?'-p'+info.para:'')+'-quote.png';
 try{
  var dataUrl=c.toDataURL('image/png');
  var a=document.createElement('a');a.href=dataUrl;a.download=fn;
  document.body.appendChild(a);a.click();a.remove();
  return dataUrl;
 }catch(err){return null}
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
 m.innerHTML='<div class="pmenu-row"><button type="button" class="btn ghost" data-k="link">Copy link</button><button type="button" class="btn ghost" data-k="cite">Copy Chicago</button><button type="button" class="btn ghost" data-k="mla">Copy MLA</button><button type="button" class="btn ghost" data-k="quote">Copy quote</button><button type="button" class="btn ghost" data-k="card">Download PNG card</button></div>'+
  '<p class="pmenu-cite" tabindex="-1"></p><p class="pmenu-status small" role="status" aria-live="polite"></p>';
 m.addEventListener('click',function(ev){var b=ev.target.closest('button[data-k]');if(!b||!UI.info)return;var k=b.getAttribute('data-k'),s=m.querySelector('.pmenu-status');
  if(k==='card'){var ok=renderQuoteCard(UI.info.quote,UI.info);s.textContent=ok?'PNG quote card downloaded.':'Could not create quote card in this browser.';return}
  var t=k==='link'?UI.info.url:k==='mla'?citationMLA(UI.info):k==='quote'?quoteWithCitation(UI.info.quote,UI.info):citation(UI.info);
  var msg=k==='link'?'Link copied.':k==='mla'?'MLA citation copied.':k==='quote'?'Verified quote and citation copied.':'Chicago citation copied.';
  copy(t).then(function(){s.textContent=msg;m.querySelector('.pmenu-cite').textContent=t},function(){s.textContent='Could not copy. Select the text above and copy it.';var c=m.querySelector('.pmenu-cite');c.textContent=t;c.focus();var r=document.createRange();r.selectNodeContents(c);var sel=getSelection();sel.removeAllRanges();sel.addRange(r)})});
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
 /* One quiet line says the marks exist; it sits outside the article, so no paragraph's text changes. */
 if(article.parentNode&&!(article.previousElementSibling&&article.previousElementSibling.classList.contains('cite-hint'))){
  var h=document.createElement('p');h.className='cite-hint small';h.textContent='Cite any paragraph: choose the \u00b6 mark beside it to copy its link or a citation.';article.parentNode.insertBefore(h,article)}
 Array.prototype.forEach.call(article.querySelectorAll('p[id^="reading-p-"]'),function(p){
  if(p.lastElementChild&&p.lastElementChild.classList.contains('pmark'))return;
  var n=Number(p.id.slice(10)),b=document.createElement('button');b.type='button';b.className='pmark';
  var lead=p.textContent.replace(/[_\[\]]/g,'').trim().split(/\s+/).slice(0,6).join(' ');
  b.setAttribute('aria-label','Link or cite the paragraph beginning “'+lead+'”');b.setAttribute('aria-haspopup','dialog');b.setAttribute('aria-expanded','false');b.setAttribute('aria-controls','bc-pmenu');
  var qText=p.textContent.replace(/[_\[\]]/g,'').replace(/\s+/g,' ').trim();
  b.addEventListener('click',function(ev){ev.preventDefault();var info=ctx.info(n);if(info&&!info.quote)info.quote=qText;if(info&&info.para==null)info.para=n;open(b,info)});p.appendChild(b);
 });
}
var verseTimer=null;
function showVerseToast(msg){
 if(typeof document==='undefined'||!document.body)return;
 var t=document.getElementById('bc-verse-toast');
 if(!t){t=document.createElement('div');t.id='bc-verse-toast';t.className='verse-toast';t.setAttribute('role','status');t.setAttribute('aria-live','polite');document.body.appendChild(t)}
 t.textContent=msg;t.hidden=false;t.classList.add('on');
 clearTimeout(verseTimer);verseTimer=setTimeout(function(){t.classList.remove('on');t.hidden=true},2400);
}
function markVerse(art,p){
 if(!art)return;
 Array.prototype.forEach.call(art.querySelectorAll('p.v-target'),function(x){if(x!==p)x.classList.remove('v-target')});
 if(p)p.classList.add('v-target');
}
function copyVerse(v,url,hash){
 if(!v)return;
 var vnum=(v.textContent||'').trim(),p=v.closest?v.closest('p'):v.parentNode,art=v.closest?v.closest('article.reading-text'):null;
 if(!vnum)return;
 markVerse(art,p);
 if(hash&&typeof history!=='undefined'&&history.replaceState){try{history.replaceState(history.state,'',hash)}catch(e){}}
 copy(url).then(function(){showVerseToast('Link to verse '+vnum+' copied.')},function(){showVerseToast('Verse link: '+url)});
}
/* "Spotted a mistake?" (December 30, 2026): a small form that needs no account. It opens already holding the book, the part, the
   edition, the page address and the words the reader had selected, so the reader only types the correction. It sends exactly those
   fields, plus a contact line only if the reader types one, to /api/mistake (functions/api/mistake.js). No cookie, no address stored. */
var SPOT={sel:'',box:null};
function spotWatch(article){
 if(!document.addEventListener)return;
 document.addEventListener('selectionchange',function(){var s=document.getSelection&&document.getSelection();if(!s||s.isCollapsed||!s.rangeCount)return;
  var n=s.anchorNode&&(s.anchorNode.nodeType===1?s.anchorNode:s.anchorNode.parentNode);if(n&&article.contains(n))SPOT.sel=s.toString().replace(/\s+/g,' ').trim().slice(0,600)})}
function spotBox(){
 if(SPOT.box)return SPOT.box;
 var m=document.createElement('div');m.className='spot-box';m.hidden=true;m.setAttribute('role','dialog');m.setAttribute('aria-modal','true');m.setAttribute('aria-labelledby','spot-h');
 m.innerHTML='<form class="spot-card" novalidate><h2 id="spot-h">Spotted a mistake?</h2><p class="spot-where small"></p>'
  +'<label>The words as they stand<textarea name="words" rows="2" maxlength="600"></textarea></label>'
  +'<label>What they should say<textarea name="fix" rows="3" maxlength="1200" required></textarea></label>'
  +'<label class="spot-opt">If you would like an answer, how to reach you (optional)<input name="contact" maxlength="200" autocomplete="off"></label>'
  +'<input class="spot-trap" name="site" tabindex="-1" autocomplete="off" aria-hidden="true">'
  +'<p class="small spot-keep">We keep only what you type here, the page and the time, to fix the text, and delete it after 180 days. No account needed, no cookies.</p>'
  +'<p class="spot-status small" role="status"></p><div class="spot-acts"><button type="submit" class="btn">Send</button><button type="button" class="spot-x">Close</button></div></form>';
 m.addEventListener('click',function(ev){if(ev.target===m||ev.target.classList.contains('spot-x'))spotClose()});
 m.addEventListener('keydown',function(ev){if(ev.key==='Escape')spotClose()});
 m.querySelector('form').addEventListener('submit',function(ev){ev.preventDefault();var f=ev.target,st=f.querySelector('.spot-status'),I=SPOT.info||{};
  if(!f.fix.value.trim()){st.textContent='Please say what the words should be.';f.fix.focus();return}
  var b=f.querySelector('button[type=submit]');b.disabled=true;st.textContent='Sending\u2026';
  fetch('/api/mistake',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({work:I.workId||'',edition:I.editionId||'',title:I.title||'',part:I.part||'',label:I.edition||'',url:I.url||'',words:f.words.value,fix:f.fix.value,contact:f.contact.value,site:f.site.value})})
   .then(function(r){if(!r.ok)throw 0;f.fix.value='';st.textContent='Thank you. A person will check the page against the scan before anything changes.';b.disabled=false})
   .catch(function(){st.textContent='That did not send. Please try again in a little while.';b.disabled=false})});
 document.body.appendChild(m);SPOT.box=m;return m;
}
function spotClose(){var m=SPOT.box;if(!m||m.hidden)return;m.hidden=true;if(SPOT.from&&document.body.contains(SPOT.from))SPOT.from.focus()}
function spot(info,from,words){
 var m=spotBox(),f=m.querySelector('form');SPOT.info=info;SPOT.from=from||null;
 m.querySelector('.spot-where').textContent=[info.title,info.part].filter(Boolean).join(' \u00b7 ');
 f.words.value=words||SPOT.sel||'';f.fix.value='';f.querySelector('.spot-status').textContent='';f.querySelector('button[type=submit]').disabled=false;
 m.hidden=false;(f.words.value?f.fix:f.words).focus({preventScroll:true});
}
/* A chapter page feeds "Continue reading" (the same list the reading room writes, key bc-recent): the work, edition, which chapter of how many,
   its name, and this page's address. Saved only in this browser. */
function saveRecent(d){
 try{
  if(!d.citeWork||!d.citeEditionId||!root.localStorage)return;
  var links=document.querySelectorAll('.ch-toc li a'),at=-1;Array.prototype.forEach.call(links,function(a,i){if(a.getAttribute('aria-current')==='page')at=i});
  if(at<0||links.length<2)return;
  var list=[];try{list=JSON.parse(localStorage.getItem('bc-recent'))||[]}catch(e){list=[]}
  list=list.filter(function(x){return x&&!(x.w===d.citeWork&&x.e===d.citeEditionId)});
  list.unshift({w:d.citeWork,e:d.citeEditionId,p:at,n:links.length,t:Date.now(),title:d.citeTitle,author:d.citeAuthor,label:(d.citePart||'').replace(/\s+/g,' ').slice(0,90),href:location.pathname});
  localStorage.setItem('bc-recent',JSON.stringify(list.slice(0,8)));
 }catch(e){}
}
/* Static chapter and story pages: the article carries the work, edition, and part as data attributes (tools/build_static.py). */
function staticPage(){
 var art=document.querySelector('article.reading-text[data-cite-work]');if(!art)return;var d=art.dataset; saveRecent(d);
 /* the contents column travels with the reader (CSS sticky); it opens with the current chapter in view */
 var toc=document.querySelector('.ch-toc'),here=toc&&toc.querySelector('a[aria-current="page"]');
 if(here&&toc.scrollHeight>toc.clientHeight){var tr=toc.getBoundingClientRect(),hr=here.getBoundingClientRect();toc.scrollTop+=hr.top-tr.top-toc.clientHeight/3}
 art.addEventListener('click',function(ev){var v=ev.target.closest&&ev.target.closest('.vn');if(!v)return;ev.preventDefault();var n=(v.textContent||'').trim();if(!n)return;var h=location.pathname+'#v'+n;copyVerse(v,SITE+h,h)});
 if(/^#v\d+$/.test(location.hash||'')){var vt=document.getElementById(location.hash.slice(1));if(vt)markVerse(art,vt.closest&&vt.closest('p'))}
 art.addEventListener('click',function(ev){var v=ev.target.closest&&ev.target.closest('.vn');if(!v)return;var b=v.parentNode.querySelector('.pmark');if(b)b.click()});
 spotWatch(art);
 var inf={workId:d.citeWork,editionId:d.citeEditionId||'',author:d.citeAuthor,title:d.citeTitle,part:d.citePart,edition:d.citeEdition,url:SITE+location.pathname};
 if(!document.querySelector('.spot-line')){var q=document.createElement('p');q.className='spot-line small';q.innerHTML='<button type="button" class="spot-open">Spotted a mistake?</button>';
  art.parentNode.insertBefore(q,art.nextSibling);q.firstChild.addEventListener('click',function(){spot(inf,q.firstChild)})}
 var tr=d.citeTranslators?d.citeTranslators.split('|'):[];
 decorate(art,{info:function(n){return {author:d.citeAuthor,title:d.citeTitle,translators:tr,part:d.citePart,edition:d.citeEdition,url:SITE+location.pathname+'#reading-p-'+n}}});
}
/* The reader (scripts/library.js read()): the same controls on the section shown. */
function reader(article,w,e){
 var T=(root.TEXT_PAGES||{})[w.id],parts=T&&T.edition===e.id?T.i:[],kind=T&&T.k==='story'?'story':'ch',noun=T&&T.k==='story'?'Story':'Chapter';
 if(article&&!article.dataset.verseWired){
  article.dataset.verseWired='1';
  article.addEventListener('click',function(ev){var v=ev.target.closest&&ev.target.closest('.vn');if(!v)return;ev.preventDefault();var vn=(v.textContent||'').trim(),p=v.closest&&v.closest('p[id^="reading-p-"]'),pn=p?Number(p.id.slice(10)):0;
   var x=(parts||[]).filter(function(pt){return pn>=pt[3]&&pn<=pt[4]})[0];
   var url=x?SITE+'/work/'+w.id+'/'+kind+'/'+x[0]+'/#v'+vn:paragraphUrl(w.id,e.id,pn,parts,kind);
   copyVerse(v,url,null)});
 }
 decorate(article,{info:function(n){var x=parts.filter(function(p){return n>=p[3]&&n<=p[4]})[0];
  return {author:w.author,title:w.title,translators:translators(e.contributors),part:partLabel(x,noun),edition:e.editionCredit||e.label,url:paragraphUrl(w.id,e.id,n,parts,kind)}}});
}
var api={citation:citation,citationMLA:citationMLA,quoteWithCitation:quoteWithCitation,renderQuoteCard:renderQuoteCard,paragraphUrl:paragraphUrl,translators:translators,partLabel:partLabel,decorate:decorate,reader:reader,staticPage:staticPage,spot:spot,spotWatch:spotWatch,copyVerse:copyVerse};
if(typeof module!=='undefined'&&module.exports)module.exports=api;
root.BCCite=api;
if(typeof document!=='undefined'){if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',staticPage);else staticPage()}
})(typeof window!=='undefined'?window:globalThis);
