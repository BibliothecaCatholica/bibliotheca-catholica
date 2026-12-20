/* Search inside the hosted texts (/search-texts/). Everything runs in the browser from the static index that
   tools/build_text_search.py writes to data/search/ at build time: no server, no outside service, and no analytics event.
   The index lists, for each word, the paragraphs that contain it; a query loads one small shard per word. Snippets are
   read from the hosted TXT itself (this site's copy, the bytes the index was built from), so the index holds positions
   only. Cloudflare Pages ignores byte-range requests, so a book's whole TXT is fetched, once per visit. Texts load for the first AUTO books of each page of
   results; the others load when the reader asks. Paragraph N is the reader's reading-p-N, so every result links to the
   exact paragraph. */
(function(root){
'use strict';
var BASE='/data/search/',PAGE=20,AUTO=3,SIZE=35;
var FOLD={'ł':'l','Ł':'L','ø':'o','Ø':'O','đ':'d','Đ':'D','ð':'d','Ð':'D','þ':'th','Þ':'Th','æ':'ae','Æ':'Ae','œ':'oe','Œ':'Oe','ß':'ss','ı':'i','ħ':'h','Ħ':'H'};
/* Mirror of norm() and words() in tools/build_text_search.py. */
function norm(s){return String(s||'').replace(/[łŁøØđĐðÐþÞæÆœŒßıħĦ]/g,function(c){return FOLD[c]}).normalize('NFD').replace(/\p{M}/gu,'').toLowerCase()}
function words(s){return (norm(s).match(/[\p{L}\p{N}]+/gu)||[]).filter(function(w){return w.length>1})}
/* Mirror of fnv1a(): 32-bit FNV-1a over code points. */
function fnv(w){var h=0x811c9dc5;for(var i=0;i<w.length;i++){var c=w.codePointAt(i);if(c>0xffff)i++;h^=c;h=Math.imul(h,0x01000193)>>>0}return h>>>0}
function shardName(w,n){var s=String(fnv(w)%n);return s.length<3?('00'+s).slice(-3):s}  /* '%03d': four digits once the build has more than 1,000 shards */
function unb36(s){var out=[],a=0;s.split(',').forEach(function(x,i){var v=parseInt(x,36);a=i?a+v:v;out.push(a)});return out}
/* Postings "<ed>:<b>,<d>,...;<ed>:..." -> {ed: [blocks]} */
function postings(s){var m={};if(!s)return m;s.split(';').forEach(function(part){var c=part.indexOf(':');m[parseInt(part.slice(0,c),36)]=unb36(part.slice(c+1))});return m}
function intersect(a,b){var out=[],i=0,j=0;while(i<a.length&&j<b.length){if(a[i]===b[j]){out.push(a[i]);i++;j++}else if(a[i]<b[j])i++;else j++}return out}
/* parse(q): the words to look up (common words dropped), and the quoted phrases a paragraph must contain word for word. */
function parse(q,stop){
 var S={};(stop||[]).forEach(function(w){S[w]=1});
 var phrases=[],m,re=/["“”]([^"“”]+)["“”]/g;while((m=re.exec(q)))if(words(m[1]).length>1)phrases.push(words(m[1]));
 var all=words(q),seen={},look=all.filter(function(w){if(S[w]||seen[w])return false;seen[w]=1;return true});
 return {words:all,look:look,phrases:phrases};
}
function hasPhrase(ws,ph){outer:for(var i=0;i+ph.length<=ws.length;i++){for(var j=0;j<ph.length;j++)if(ws[i+j]!==ph[j])continue outer;return true}return false}
/* Order hits: editions with the most matching paragraphs first, then by place in the book. */
function rank(lists){
 var eds=Object.keys(lists).map(Number).map(function(k){return {k:k,b:lists[k]}}).filter(function(x){return x.b.length});
 eds.sort(function(x,y){return y.b.length-x.b.length||x.k-y.k});
 var out=[];eds.forEach(function(x){x.b.forEach(function(b){out.push({k:x.k,b:b})})});return out;
}
/* A short snippet around the first quoted phrase (else the first looked-up word), with the phrase and every
   looked-up word marked; common words are marked only inside a phrase. */
function snippet(text,look,phrases){
 text=text.replace(/\s+/g,' ').trim();
 var map=[],n='';for(var i=0;i<text.length;i++){var c=text.codePointAt(i),ch=String.fromCodePoint(c),f=norm(ch);for(var j=0;j<f.length;j++)map.push(i);n+=f;if(c>0xffff)i++}
 map.push(text.length);
 var toks=[],re=/[\p{L}\p{N}]+/gu,m;while((m=re.exec(n)))if(m[0].length>1)toks.push({w:m[0],s:map[m.index],e:map[m.index+m[0].length]});
 var want={},spans=[],first=null;(look||[]).forEach(function(w){want[w]=1});
 (phrases||[]).forEach(function(ph){for(var i=0;i+ph.length<=toks.length;i++){var ok=true;for(var j=0;j<ph.length;j++)if(toks[i+j].w!==ph[j]){ok=false;break}
  if(ok){spans.push([toks[i].s,toks[i+ph.length-1].e]);if(first==null||toks[i].s<first)first=toks[i].s}}});
 toks.forEach(function(t){if(want[t.w])spans.push([t.s,t.e])});
 spans.sort(function(x,y){return x[0]-y[0]||y[1]-x[1]});
 if(first==null)first=spans.length?spans[0][0]:0;
 var lo=Math.max(0,first-90),hi=Math.min(text.length,first+190);
 if(lo>0){var sp=text.indexOf(' ',lo);if(sp>=0&&sp<first)lo=sp+1}
 if(hi<text.length){var sp2=text.lastIndexOf(' ',hi);if(sp2>first)hi=sp2}
 var out=(lo>0?'…':''),at=lo;
 spans.forEach(function(x){if(x[0]<at||x[1]>hi)return;out+=esc(text.slice(at,x[0]))+'<mark>'+esc(text.slice(x[0],x[1]))+'</mark>';at=x[1]});
 return out+esc(text.slice(at,hi))+(hi<text.length?'…':'');
}
function esc(v){return String(v==null?'':v).replace(/[&<>"']/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]})}
/* The link for paragraph b: its designed chapter page when it has one (works without JavaScript), else the reader. */
function hitHref(ed,b,head){
 if(head&&head[2]&&b<=head[3])return '/'+head[2]+'#reading-p-'+b;
 return '/#/read/'+ed.w+'/'+ed.e+'/'+Math.floor(b/SIZE)+'/'+b;
}
function headFor(heads,b){var h=null;(heads||[]).forEach(function(x){if(x[0]<=b)h=x});return h}

var api={norm:norm,words:words,fnv:fnv,shardName:shardName,unb36:unb36,postings:postings,intersect:intersect,parse:parse,hasPhrase:hasPhrase,rank:rank,snippet:snippet,hitHref:hitHref,headFor:headFor};
if(typeof module!=='undefined'&&module.exports)module.exports=api;
root.BCTextSearch=api;
if(typeof document==='undefined')return;

var J={},TXT={};
function json(path){if(!J[path])J[path]=fetch(BASE+path).then(function(r){if(!r.ok)throw Error(path);return r.json()});return J[path]}
function splitText(raw){return raw.replace(/\r/g,'').split(/\n\s*\n/).map(function(p){return p.trim()}).filter(Boolean)}
/* A book's paragraphs, from this site's copy of the hosted TXT: the very bytes the index was built from. A file whose
   paragraph count is not the indexed one is not used. */
function book(ed){
 if(!TXT[ed.e]){
  TXT[ed.e]=fetch(ed.x).then(function(r){if(!r.ok||!/^text\/plain/.test(r.headers.get('content-type')||'text/plain'))throw Error(ed.x);return r.text()})
   .then(function(raw){var p=splitText(raw);if(ed.n&&p.length!==ed.n)throw Error(ed.x);return p});
  TXT[ed.e].catch(function(){delete TXT[ed.e]})}
 return TXT[ed.e];
}

var S=null;  // the current search
function $(id){return document.getElementById(id)}
function run(q){
 var meta=$('ts-meta'),out=$('ts-out'),more=$('ts-more-p');out.innerHTML='';more.hidden=true;
 q=String(q||'').trim();if(!q){meta.textContent='';return}
 meta.textContent='Searching…';
 var mine=S={q:q};
 json('manifest.json').then(function(man){
  var P=parse(q,man.stop);
  if(!P.look.length){meta.textContent=P.words.length?'Those words are too common to search on their own. Add a less common word, or put a phrase in quotation marks with one.':'Enter a word or phrase.';return}
  return Promise.all(P.look.map(function(w){return json('t/'+shardName(w,man.shards)+'.json').then(function(sh){return postings(sh[w])})})).then(function(lists){
   if(S!==mine)return;
   var acc=lists[0];lists.slice(1).forEach(function(L){var next={};Object.keys(acc).forEach(function(k){if(L[k]){var x=intersect(acc[k],L[k]);if(x.length)next[k]=x}});acc=next});
   mine.man=man;mine.P=P;mine.hits=rank(acc);mine.at=0;mine.shown=0;mine.books=Object.keys(acc).length;
   meta.textContent=summary(mine);if(mine.hits.length)page(mine,true);
  });
 }).catch(function(){if(S===mine)meta.textContent='The search index could not load. Check your connection and try again.'});
}
function summary(s){
 var n=s.hits.length,b=s.books,many=s.P.look.length>1;
 if(!n)return 'No paragraphs contain '+(many?'all of these words':'this word')+'. Try fewer words or another spelling.';
 return n.toLocaleString('en-US')+' paragraph'+(n===1?'':'s')+' in '+b+' book'+(b===1?'':'s')+' contain'+(n===1?'s':'')+' '+(many?'all of these words':'this word')+(s.P.phrases.length?'; showing those with the exact phrase.':'.');
}
function row(s,h){
 var ed=s.man.eds[h.k],li=document.createElement('li');li.setAttribute('data-k',h.k);li.setAttribute('data-b',h.b);
 li.innerHTML='<a href="'+esc(hitHref(ed,h.b,null))+'"><span class="ts-where">'+esc(ed.t)+' · '+esc(ed.a)+' · <span class="ts-sec">Section '+(Math.floor(h.b/SIZE)+1)+'</span></span><span class="ts-snip"></span><span class="ts-ed">'+esc(ed.c||ed.l)+'</span></a>';
 if(s.P.phrases.length)li.hidden=true;  // shown once the phrase is confirmed in the paragraph
 return li;
}
/* Fill a row: its heading and chapter-page link (from the small heading list) and, once the book is loaded, its snippet. */
function fill(s,li,heads,paras){
 var k=+li.getAttribute('data-k'),b=+li.getAttribute('data-b'),ed=s.man.eds[k],head=headFor(heads,b),a=li.querySelector('a');
 li.hidden=false;a.setAttribute('href',hitHref(ed,b,head));if(head)li.querySelector('.ts-sec').textContent=head[1];
 if(paras&&paras[b]!=null){li.querySelector('.ts-snip').innerHTML=snippet(paras[b],s.P.look,s.P.phrases);var btn=li.querySelector('.ts-load');if(btn)btn.remove()}
}
function heads(ed){return json('h/'+ed.e+'.json').catch(function(){return []})}
/* Load one book's text and fill (and, for a phrase, check) its rows on screen. */
function loadBook(s,k){
 var ed=s.man.eds[k];
 return Promise.all([heads(ed),book(ed)]).then(function(got){
  if(S!==s)return;
  Array.prototype.forEach.call($('ts-out').querySelectorAll('li[data-k="'+k+'"]'),function(li){
   var b=+li.getAttribute('data-b'),ws=words(got[1][b]||'');
   if(s.P.phrases.some(function(ph){return !hasPhrase(ws,ph)})){li.remove();s.shown--;return}
   fill(s,li,got[0],got[1]);
  });
 });
}
/* The next PAGE results. A phrase needs each book's text to check it, so phrase searches load books until PAGE rows
   are confirmed or four books were read; a plain search shows its rows at once and loads the text for the first AUTO books on the page. */
function page(s,first){
 var out=$('ts-out'),more=$('ts-more-p'),start=out.children.length,auto=0,seen={},books=0;more.hidden=true;
 function next(){
  if(S!==s)return;
  if(s.P.phrases.length&&books>=AUTO+1)return finish();  // a phrase: at most four books' texts per page
  var rows=[];
  while(s.at<s.hits.length&&s.shown<start+PAGE&&(!s.P.phrases.length||!rows.length||rows[0].k===s.hits[s.at].k)){var h=s.hits[s.at++];rows.push(h);s.shown++}
  if(!rows.length)return finish();
  rows.forEach(function(h){out.appendChild(row(s,h))});
  var ks=[];rows.forEach(function(h){if(!seen[h.k]){seen[h.k]=1;ks.push(h.k);books++}});
  return Promise.all(ks.map(function(k){var ed=s.man.eds[k];
   if(s.P.phrases.length||auto++<AUTO)return loadBook(s,k).catch(function(){markLater(s,k)});
   return heads(ed).then(function(hd){Array.prototype.forEach.call(out.querySelectorAll('li[data-k="'+k+'"]'),function(li){fill(s,li,hd,null)});markLater(s,k)});
  })).then(function(){return s.P.phrases.length?next():finish()});
 }
 function finish(){
  if(S!==s)return;
  if(!s.shown)$('ts-meta').textContent=s.at>=s.hits.length?'No paragraph has that exact phrase. Try it without quotation marks.':'No exact match in the books checked so far. Choose Show more to keep looking.';
  more.hidden=s.at>=s.hits.length;
  if(!first&&out.children[start])out.children[start].querySelector('a').focus();
 }
 next();
}
/* Rows whose book text has not loaded get one button per book to load its passages. */
function markLater(s,k){
 var ed=s.man.eds[k],rows=$('ts-out').querySelectorAll('li[data-k="'+k+'"]');
 Array.prototype.forEach.call(rows,function(li,i){
  if(li.querySelector('.ts-load')||li.querySelector('.ts-snip').innerHTML||i)return;
  var b=document.createElement('button');b.type='button';b.className='btn ghost ts-load';b.textContent='Show passages from '+ed.t;
  b.addEventListener('click',function(){b.disabled=true;b.textContent='Loading…';loadBook(s,k).then(function(){Array.prototype.forEach.call($('ts-out').querySelectorAll('li[data-k="'+k+'"] .ts-load'),function(x){x.remove()})},function(){b.disabled=false;b.textContent='Could not load the text. Try again'})});
  li.appendChild(b);
 });
}
function init(){
 var form=$('ts-form'),input=$('ts-q'),more=$('ts-more');if(!form||!input)return;
 form.addEventListener('submit',function(ev){ev.preventDefault();var q=input.value.trim();history.replaceState(null,'','/search-texts/'+(q?'?q='+encodeURIComponent(q):''));run(q)});
 more.addEventListener('click',function(){if(S&&S.hits)page(S,false)});
 var q=new URLSearchParams(location.search).get('q');if(q){input.value=q.slice(0,200);run(input.value)}
}
if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',init);else init();
})(typeof window!=='undefined'?window:globalThis);
