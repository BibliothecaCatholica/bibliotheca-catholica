/* Quote finder (/quote-finder/). Paste a line; the page looks for it in the hosted texts and says only what the texts show.
   It runs in the browser on the same static index as /search-texts/ (data/search/, scripts/text-search.js): no server, no
   outside service, and nothing typed here is sent anywhere or recorded in analytics.
   Outcomes, never more:
     Exact   the words occur in this order, with nothing between them, in one paragraph of a hosted edition (case, accents,
             and punctuation are ignored; spelling and wording are not). "Same words, older spelling" is the same test after
             thee, thou, hath, doth and the like are read as you, you, has, does (labeled, never called exact).
     Pieces  the line is two or more sentences and each one is in the books, though not joined this way. Labeled as such.
     Close   most of the words, and of its uncommon words, occur in order within a short stretch of one paragraph, but not as an
             exact run. Marked "Close, not exact".
     None    no paragraph is close. This says only that the quote is not in the editions hosted here.
   A line that matches a saying in /quotes/ also links to that page.
   The page never calls a quote genuine or false. Every result links to the exact paragraph (the reader's reading-p-N anchor). */
(function(root){
'use strict';
var BASE='/data/search/',SITE='https://bibliothecacatholica.com',MAXLOOK=10,MAXEXACT=6,MAXCLOSE=5,MAXBOOKS=8,CLOSE_MIN=0.6,CONTENT_MIN=0.7;
var TS=root.BCTextSearch||(typeof require==='function'?require('./text-search.js'):null);
/* Every word of a string, one-letter words included (the index leaves those out; a match must not): same folding as the index. */
function W(s){return TS.norm(s).match(/[\p{L}\p{N}]+/gu)||[]}

/* The words of a pasted line: surrounding quotation marks, a trailing attribution after a dash, and numbering such as
   "[12]" or "(Ch. 3)" are not part of the quote. */
function clean(q){
 q=String(q||'').replace(/\s+/g,' ').trim();
 q=q.replace(/\s+[\u2014\u2013-]{1,2}\s*[A-Z][^"\u201d]{0,60}$/,'');   // "... — Augustine"
 q=q.replace(/^["\u201c\u2018']+|["\u201d\u2019']+$/g,'').trim();
 return q;
}
/* parse(q, stop): {words: every word in order, look: up to MAXLOOK rarest-looking words (longest first, common words dropped)} */
function parse(q,stop){
 var S={};(stop||[]).forEach(function(w){S[w]=1});
 var ws=W(clean(q)),seen={},look=ws.filter(function(w){if(w.length<2||S[w]||seen[w])return false;seen[w]=1;return true});
 if(look.length>MAXLOOK)look=look.slice().sort(function(a,b){return b.length-a.length||(a<b?-1:1)}).slice(0,MAXLOOK);
 return {words:ws,look:look,stopSet:S};
}
/* The index of the first run of words in `para` equal to `ws`, or -1. */
function findRun(para,ws){
 outer:for(var i=0;i+ws.length<=para.length;i++){for(var j=0;j<ws.length;j++)if(para[i+j]!==ws[j])continue outer;return i}
 return -1;
}
/* Older English read as modern, one word for one word, so word positions never move. Mirror: nothing in the index; the
   verdict pages (tools/quote_checks.py) do not use it. */
var OLD={thee:'you',thou:'you',ye:'you',thy:'your',thine:'your',thyself:'yourself',hath:'has',hast:'have',doth:'does',dost:'do',
 art:'are',wilt:'will',shalt:'shall',unto:'to',saith:'says',wert:'were',madest:'made',hadst:'had',canst:'can',wouldst:'would',
 shouldst:'should',didst:'did',cometh:'comes',goeth:'goes',loveth:'loves',giveth:'gives'};
function modern(ws){return ws.map(function(w){return OLD[w]||w})}
/* Length of the longest common subsequence of two word lists, and the words of `para` it uses (index set). */
function lcs(ws,para){
 var n=ws.length,m=para.length,t=[],i,j;
 for(i=0;i<=n;i++){t.push(new Uint16Array(m+1))}
 for(i=1;i<=n;i++)for(j=1;j<=m;j++)t[i][j]=ws[i-1]===para[j-1]?t[i-1][j-1]+1:Math.max(t[i-1][j],t[i][j-1]);
 var used={};i=n;j=m;
 while(i>0&&j>0){if(ws[i-1]===para[j-1]){used[j-1]=1;i--;j--}else if(t[i-1][j]>=t[i][j-1])i--;else j--}
 return {len:t[n][m],used:used};
}
/* Best LCS within a window of the paragraph no longer than twice the line (plus four words), so words scattered over a long
   paragraph are not a match. Marks are paragraph word positions. Mirror: best_lcs() in tools/quote_checks.py. */
function bestLcs(ws,para,offsetMap){
 var W=2*ws.length+4;
 if(para.length<=W){var r=lcs(ws,para);return {len:r.len,used:remap(r.used,0,offsetMap)}}
 var step=Math.max(1,Math.floor(ws.length/2)),best=null;
 for(var i=0;i<para.length-W+step;i+=step){var r2=lcs(ws,para.slice(i,i+W));if(!best||r2.len>best.len)best={len:r2.len,used:remap(r2.used,i,offsetMap)}}
 return best;
}
function remap(used,base,map){var o={};Object.keys(used).forEach(function(k){var j=+k+base;o[map?map[j]:j]=1});return o}
function esc(v){return String(v==null?'':v).replace(/[&<>"']/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]})}
/* The paragraph with the matched words marked; long paragraphs are cut around the first mark. */
function show(text,marks,exactRun){
 text=text.replace(/\s+/g,' ').trim();
 var toks=[],re=/[\p{L}\p{N}]+/gu,m;
 while((m=re.exec(text))){W(m[0]).forEach(function(x){toks.push({w:x,s:m.index,e:m.index+m[0].length})})}
 var spans=[];
 if(exactRun&&exactRun.n){spans.push([toks[exactRun.at].s,toks[exactRun.at+exactRun.n-1].e])}
 else toks.forEach(function(t,i){if(marks&&marks[i])spans.push([t.s,t.e])});
 var first=spans.length?spans[0][0]:0,lo=Math.max(0,first-260),hi=Math.min(text.length,first+700);
 if(lo>0){var sp=text.indexOf(' ',lo);if(sp>=0&&sp<first)lo=sp+1}
 if(hi<text.length){var sp2=text.lastIndexOf(' ',hi);if(sp2>first)hi=sp2}
 var out=lo>0?'\u2026':'',at=lo;
 spans.forEach(function(x){if(x[0]<at||x[1]>hi)return;out+=esc(text.slice(at,x[0]))+'<mark>'+esc(text.slice(x[0],x[1]))+'</mark>';at=x[1]});
 return out+esc(text.slice(at,hi))+(hi<text.length?'\u2026':'');
}
/* Classify one paragraph against the quote: {kind:'exact',at,n,old} | {kind:'close',score,len,marks} | null.
   P.stop is the index's list of common words: a close match must also hold most of the line's uncommon words. */
function judge(P,paraText){
 var pw=W(paraText),at=findRun(pw,P.words);
 if(P.words.length>=3&&at>=0)return {kind:'exact',at:at,n:P.words.length,old:false};
 if(P.words.length>=3){var at2=findRun(modern(pw),modern(P.words));if(at2>=0)return {kind:'exact',at:at2,n:P.words.length,old:true}}
 var S=P.stopSet||{},cw=P.words.filter(function(w){return !S[w]});
 if(P.words.length<4||cw.length<3)return null;
 var L=bestLcs(P.words,pw),score=L.len/P.words.length;
 if(score<CLOSE_MIN)return null;
 var cpw=[],map=[];pw.forEach(function(w,i){if(!S[w]){cpw.push(w);map.push(i)}});
 var C=bestLcs(cw,cpw);if(C.len/cw.length<CONTENT_MIN)return null;
 return {kind:'close',score:score,len:L.len,marks:L.used};
}
/* A pasted line split into its sentences (at . ! ? ;), keeping those of four words or more. */
function sentences(q){
 return clean(q).split(/(?<=[.!?;])\s+/).map(function(x){return x.trim()}).filter(function(x){return W(x).length>=4});
}
/* Is the pasted line one of the sayings in data/quote-checks.json (the saying as shared, or a hosted wording of it)? */
function sameSaying(qw,item){
 return [item.saying].concat(item.hosted||[],item.also||[]).some(function(t){var sw=W(t);if(!sw.length||!qw.length)return false;
  return lcs(qw,sw).len/Math.max(qw.length,sw.length)>=0.8});
}
/* The matched words as they stand in the paragraph (for the picture card). */
function spanText(text,run){
 text=text.replace(/\s+/g,' ').trim();
 var toks=[],re=/[\p{L}\p{N}]+/gu,m;
 while((m=re.exec(text))){W(m[0]).forEach(function(){toks.push({s:m.index,e:m.index+m[0].length})})}
 return toks[run.at]&&toks[run.at+run.n-1]?text.slice(toks[run.at].s,toks[run.at+run.n-1].e):text;
}
/* "Powered by Magisterium AI": passages from their Search API, via /api/magisterium-search (functions/api/magisterium-search.js).
   Shown apart from our own results, in their own section, with the words exactly as returned. Never mixed with the books' matches. */
/* The passage's words are never changed; only its layout is: blank lines start a paragraph, other line breaks (hard wraps) become spaces, and a Markdown heading marker (#) is shown as bold text. */
/* The service sends some text with HTML entities already written out (audit 10): show the characters themselves. */
function unent(s){return String(s).replace(/&(apos|quot|amp|lt|gt|nbsp|#\d+|#x[0-9a-f]+);/gi,function(m,e){e=e.toLowerCase();return {apos:"'",quot:'"',amp:'&',lt:'<',gt:'>',nbsp:' '}[e]||(e[0]==='#'?String.fromCodePoint(e[1]==='x'?parseInt(e.slice(2),16):+e.slice(1)):m)})}
function magText(t){
 return unent(t||'').split(/\n\s*\n/).map(function(p){p=p.replace(/\s+/g,' ').trim();if(!p)return '';
  var h=/^#{1,6}\s+(.*)$/.exec(p);return h?'<strong>'+esc(h[1])+'</strong>':esc(p)}).filter(Boolean).join('<br><br>');
}
function magHtml(res){
 return res.map(function(r){
  var src=r.source?(r.url?'<a href="'+esc(r.url)+'" target="_blank" rel="noopener">'+esc(r.source)+'</a>':esc(r.source)):(r.url?'<a href="'+esc(r.url)+'" target="_blank" rel="noopener">Open source</a>':'');
  return '<li class="qf-mag-hit"><blockquote class="qf-passage" tabindex="0">'+magText(r.text)+'</blockquote>'+(src?'<p class="qf-where">'+src+'</p>':'')+'</li>';
 }).join('');
}
var api={W:W,magHtml:magHtml,clean:clean,parse:parse,findRun:findRun,lcs:lcs,bestLcs:bestLcs,modern:modern,judge:judge,show:show,sentences:sentences,sameSaying:sameSaying,CLOSE_MIN:CLOSE_MIN};
if(typeof module!=='undefined'&&module.exports)module.exports=api;
root.BCQuoteFinder=api;
if(typeof document==='undefined')return;

var J={},TXT={},CUR=null;
function $(id){return document.getElementById(id)}
function json(p){if(!J[p])J[p]=fetch(BASE+p).then(function(r){if(!r.ok)throw Error(p);return r.json()});return J[p]}
function book(ed){
 if(!TXT[ed.e]){
  TXT[ed.e]=fetch(ed.x).then(function(r){if(!r.ok)throw Error(ed.x);return r.text()}).then(function(raw){
   var p=raw.replace(/\r/g,'').split(/\n\s*\n/).map(function(s){return s.trim()}).filter(Boolean);if(ed.n&&p.length!==ed.n)throw Error(ed.x);return p});
  TXT[ed.e].catch(function(){delete TXT[ed.e]})}
 return TXT[ed.e];
}
function heads(ed){return json('h/'+ed.e+'.json').catch(function(){return []})}
/* Candidate paragraphs: {edition index: {block: how many of the looked-up words it holds}} from the word shards. */
function candidates(man,look){
 return Promise.all(look.map(function(w){return json('t/'+TS.shardName(w,man.shards)+'.json').then(function(sh){return TS.postings(sh[w])})})).then(function(lists){
  var count={};
  lists.forEach(function(L){Object.keys(L).forEach(function(k){(count[k]=count[k]||{});L[k].forEach(function(b){count[k][b]=(count[k][b]||0)+1})})});
  return count;
 });
}
function fullMatches(count,n){var out=[];Object.keys(count).forEach(function(k){Object.keys(count[k]).forEach(function(b){if(count[k][b]===n)out.push({k:+k,b:+b})})});return out}
function nearMatches(count,n){
 var need=Math.max(2,Math.ceil(CLOSE_MIN*n)),out=[];
 Object.keys(count).forEach(function(k){Object.keys(count[k]).forEach(function(b){var c=count[k][b];if(c>=need)out.push({k:+k,b:+b,c:c})})});
 return out.sort(function(x,y){return y.c-x.c||x.k-y.k||x.b-y.b}).slice(0,60);
}
/* Check candidates against the books' own text, a few books at a time. */
function verify(man,P,list,want){
 var byBook={},order=[];list.forEach(function(h){if(!byBook[h.k]){byBook[h.k]=[];order.push(h.k)}byBook[h.k].push(h)});
 var found=[];
 /* Exact candidates (every searched word present): read first the books where they are densest per paragraph, so a line
    from a famous book is not crowded out by the editions that merely come first in the index (audit 9, December 30, 2026). */
 if(list.length&&list[0].c==null)order.sort(function(a,b){return (byBook[b].length/(man.eds[b].n||1))-(byBook[a].length/(man.eds[a].n||1))||a-b});
 return order.slice(0,MAXBOOKS).reduce(function(chain,k){
  return chain.then(function(){
   if(found.length>=want)return;
   var ed=man.eds[k];
   return Promise.all([book(ed),heads(ed)]).then(function(got){
    byBook[k].forEach(function(h){var t=got[0][h.b];if(t==null)return;var j=judge(P,t);if(j)found.push({k:k,b:h.b,j:j,text:t,heads:got[1]})});
   }).catch(function(){});
  });
 },Promise.resolve()).then(function(){return found});
}
function info(man,r){
 var ed=man.eds[r.k],head=TS.headFor(r.heads,r.b),href=TS.hitHref(ed,r.b,head);
 return {ed:ed,head:head,href:href,abs:SITE+href,
  cite:{author:ed.a,title:ed.t,part:head?head[1]:'',edition:ed.c||ed.l,url:SITE+href,workId:ed.w,para:r.b}};
}
var TAGS={exact:'<span class="qf-tag qf-tag-exact">Exact match</span>',old:'<span class="qf-tag qf-tag-exact">Same words, older spelling</span>',
 piece:'<span class="qf-tag qf-tag-close">One part of your line</span>'};
function card(man,r,kind,P){
 var x=info(man,r),li=document.createElement('li');li.className='qf-hit qf-'+(kind==='close'?'close':'exact');
 var tag=kind==='close'?'<span class="qf-tag qf-tag-close">Close, not exact</span> <span class="qf-score">'+r.j.len+' of '+P.words.length+' words, in order</span>'
  :kind==='exact'&&r.j.old?TAGS.old:kind==='piece'?TAGS.piece+' <span class="qf-score">\u201c'+esc(r.part)+'\u201d</span>':TAGS.exact;
 var body=kind==='close'?show(r.text,r.j.marks,null):show(r.text,null,r.j);
 var pic=kind==='close'?'':' <button type="button" class="btn ghost" data-k="card">Save as picture</button>';
 li.innerHTML='<p class="qf-line">'+tag+'</p><blockquote class="qf-passage">'+body+'</blockquote>'
  +'<p class="qf-where"><a href="'+esc(x.href)+'">'+esc(x.ed.t)+'</a> by '+esc(x.ed.a)+(x.head?' \u00b7 '+esc(x.head[1]):'')+'</p>'
  +'<p class="qf-ed small">'+esc(x.ed.c||x.ed.l||'')+'</p>'
  +'<p class="qf-acts"><a class="btn ghost" href="'+esc(x.href)+'">Read it in the book</a> <button type="button" class="btn ghost" data-k="link">Copy link</button> <button type="button" class="btn ghost" data-k="cite">Copy citation</button>'+pic+'<span class="small qf-status" role="status" aria-live="polite"></span></p>';
 li.addEventListener('click',function(ev){
  var b=ev.target.closest('button[data-k]');if(!b)return;var st=li.querySelector('.qf-status'),C=root.BCCite,k=b.getAttribute('data-k');
  if(k==='card'){var q=spanText(r.text,r.j),ok=C&&C.renderQuoteCard&&C.renderQuoteCard(q,Object.assign({quote:q},x.cite));st.textContent=ok?' Picture saved.':' Could not make the picture in this browser.';return}
  var txt=k==='link'?x.abs:(C?C.citation(x.cite):x.abs);
  (navigator.clipboard?navigator.clipboard.writeText(txt):Promise.reject()).then(function(){st.textContent=' Copied.'},function(){st.textContent=' Could not copy. Select the link on the title and copy it.'});
 });
 return li;
}
var KNOWN=null;
function known(){if(!KNOWN)KNOWN=fetch('/data/quote-checks.json').then(function(r){return r.ok?r.json():{items:[]}}).catch(function(){return {items:[]}});return KNOWN}
function knownRow(item){
 var li=document.createElement('li');li.className='qf-known';
 li.innerHTML='<p class="qf-line"><span class="qf-tag qf-tag-exact">A saying we have checked</span></p><p>This line is one of the sayings credited to '+esc(item.name)+': \u201c'+esc(item.saying)+'\u201d <a href="/quotes/'+esc(item.id)+'/">See what the books show</a>.</p>';
 return li;
}
var MAGON=null;
/* Is the search switched on (a key is set)? Until it answers yes, the page keeps its old promise: nothing typed leaves the browser. */
function magOn(){
 if(!MAGON)MAGON=fetch('/api/magisterium-search?status=1',{headers:{Accept:'application/json'}}).then(function(r){return r.ok}).catch(function(){return false}).then(function(on){
  if(on){var p=$('qf-priv'),n=$('qf-priv-note');if(p)p.textContent='Your line stays in your browser unless nothing in our books matches it, even closely; then it is sent to Magisterium AI\u2019s search (see the note under the form).';if(n)n.hidden=false}
  return on});
 return MAGON;
}
function mag(mine){
 var box=$('qf-mag'),ul=$('qf-mag-out');if(!box||!ul||!mine.q)return;
 magOn().then(function(on){if(!on||CUR!==mine)return;return fetch('/api/magisterium-search?q='+encodeURIComponent(mine.q.slice(0,500)),{headers:{Accept:'application/json'}}).then(function(r){if(!r.ok)throw Error('x');return r.json()}).then(function(d){
  if(CUR!==mine||!d||!d.results||!d.results.length)return;
  ul.innerHTML=magHtml(d.results);box.hidden=false;
 })}).catch(function(){});
}
function setState(s,msg){$('qf-meta').textContent=msg||'';
 var mb=$('qf-mag');if(mb&&(s==='busy'||s==='idle'||s==='exact')){mb.hidden=true;$('qf-mag-out').innerHTML=''}
 if(s==='none'&&CUR)mag(CUR);
 var a=$('qf-ask');if(a)a.hidden=!(s==='close'||s==='none'||s==='pieces');var sh=$('qf-share');if(sh)sh.hidden=!(s==='exact'||s==='close'||s==='pieces')}
/* Exact matches of one parsed line, or [] */
function exactFor(man,P){
 if(P.words.length<4||!P.look.length)return Promise.resolve([]);
 return candidates(man,P.look).then(function(count){return verify(man,P,fullMatches(count,P.look.length),MAXEXACT).then(function(found){return found.filter(function(r){return r.j.kind==='exact'})})});
}
function run(q){
 var out=$('qf-out');out.innerHTML='';q=String(q||'').trim();var mine=CUR={q:q};
 if(!q){setState('idle','');return}
 setState('busy','Looking\u2026');
 Promise.all([json('manifest.json'),known()]).then(function(got){
  var man=got[0],P=parse(q,man.stop);
  if(P.words.length<4||!P.look.length){setState('idle','Paste a longer line (four words or more) so the match means something.');return}
  var hit=(got[1].items||[]).filter(function(it){return sameSaying(P.words,it)})[0];
  if(hit)out.appendChild(knownRow(hit));
  return candidates(man,P.look).then(function(count){
   if(CUR!==mine)return;
   return verify(man,P,fullMatches(count,P.look.length),MAXEXACT).then(function(found){
    var ex=found.filter(function(r){return r.j.kind==='exact'});
    if(ex.length){
     if(CUR!==mine)return;
     ex.forEach(function(r){out.appendChild(card(man,r,'exact',P))});
     setState('exact','Found word for word in '+ex.length+(ex.length===1?' edition':' editions')+' hosted here'+(ex.some(function(r){return r.j.old})?' (some with older spelling, as marked)':'')+'. This shows only that these texts contain the line; it does not settle who said it first or whether another edition reads differently.');return;
    }
    return verify(man,P,nearMatches(count,P.look.length),MAXCLOSE*3).then(function(found2){
     if(CUR!==mine)return;
     var cl=found2.filter(function(r){return r.j.kind==='close'}).sort(function(a,b){return b.j.score-a.j.score}).slice(0,MAXCLOSE);
     if(cl.length){cl.forEach(function(r){out.appendChild(card(man,r,'close',P))});
      setState('close','No paragraph has these exact words. These are the closest passages in the hosted texts. Compare the wording yourself: a close match is not the same quote.');return}
     var parts=sentences(q);
     if(parts.length<2){setState('none',none(man));return}
     return Promise.all(parts.map(function(t){return exactFor(man,parse(t,man.stop))})).then(function(res){
      if(CUR!==mine)return;
      var n=0;res.forEach(function(rs,i){if(rs[0]){rs[0].part=parts[i];out.appendChild(card(man,rs[0],'piece',P));n++}});
      if(n)setState('pieces',n===parts.length?'Each sentence of your line is in the books, but not joined together this way. Someone may have put the pieces together, so read each one in its own place.':n+' of the '+parts.length+' sentences are in the books; the rest are not found in the books we host.');
      else setState('none',none(man));
     });
    });
   });
  });
 }).catch(function(){if(CUR===mine)setState('idle','The search index could not load. Check your connection and try again.')});
}
function none(man){return 'Not found in the '+man.eds.length+' editions hosted here. That does not show the line is genuine or false: it may sit in a book we do not host, be a paraphrase, or be translated differently.'}
function init(){
 var form=$('qf-form'),input=$('qf-q');if(!form||!input)return;
 magOn();
 form.addEventListener('submit',function(ev){ev.preventDefault();var q=input.value.trim();history.replaceState(null,'','/quote-finder/'+(q?'?q='+encodeURIComponent(q.slice(0,500)):''));run(q)});
 input.addEventListener('keydown',function(ev){if(ev.key==='Enter'&&(!ev.shiftKey||ev.ctrlKey||ev.metaKey)){ev.preventDefault();if(form.requestSubmit)form.requestSubmit();else form.dispatchEvent(new Event('submit',{cancelable:true,bubbles:true}))}});
 var sh=$('qf-share');if(sh)sh.addEventListener('click',function(){var u=SITE+'/quote-finder/?q='+encodeURIComponent(input.value.trim().slice(0,500));var st=$('qf-share-st');(navigator.clipboard?navigator.clipboard.writeText(u):Promise.reject()).then(function(){st.textContent=' Link to this search copied.'},function(){st.textContent=' Could not copy. The address bar has the link.'})});
 var q=new URLSearchParams(location.search).get('q');if(q){input.value=q.slice(0,500);run(input.value)}
}
if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',init);else init();
})(typeof window!=='undefined'?window:globalThis);
