/* Quote finder (/quote-finder/). Paste a line; the page looks for it in the hosted texts and says only what the texts show.
   It runs in the browser on the same static index as /search-texts/ (data/search/, scripts/text-search.js): no server, no
   outside service, and nothing typed here is sent anywhere or recorded in analytics.
   Three outcomes, never more:
     Exact   the words occur in this order, with nothing between them, in one paragraph of a hosted edition (case, accents,
             and punctuation are ignored; spelling and wording are not).
     Close   most of the words occur in the same order in one paragraph, but not as an exact run. Marked "Close, not exact".
     None    no paragraph is close. This says only that the quote is not in the editions hosted here.
   The page never calls a quote genuine or false. Every result links to the exact paragraph (the reader's reading-p-N anchor). */
(function(root){
'use strict';
var BASE='/data/search/',SITE='https://bibliothecacatholica.com',MAXLOOK=10,MAXEXACT=6,MAXCLOSE=5,MAXBOOKS=8,CLOSE_MIN=0.6;
var TS=root.BCTextSearch||(typeof require==='function'?require('./text-search.js'):null);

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
 var ws=TS.words(clean(q)),seen={},look=ws.filter(function(w){if(S[w]||seen[w])return false;seen[w]=1;return true});
 if(look.length>MAXLOOK)look=look.slice().sort(function(a,b){return b.length-a.length||(a<b?-1:1)}).slice(0,MAXLOOK);
 return {words:ws,look:look};
}
/* The index of the first run of words in `para` equal to `ws`, or -1. */
function findRun(para,ws){
 outer:for(var i=0;i+ws.length<=para.length;i++){for(var j=0;j<ws.length;j++)if(para[i+j]!==ws[j])continue outer;return i}
 return -1;
}
/* Longest common subsequence of two word lists: its length and the words of `para` it uses (as index set). */
function lcs(ws,para){
 var n=ws.length,m=para.length,t=[],i,j;
 for(i=0;i<=n;i++){t.push(new Uint16Array(m+1))}
 for(i=1;i<=n;i++)for(j=1;j<=m;j++)t[i][j]=ws[i-1]===para[j-1]?t[i-1][j-1]+1:Math.max(t[i-1][j],t[i][j-1]);
 var used={};i=n;j=m;
 while(i>0&&j>0){if(ws[i-1]===para[j-1]){used[j-1]=1;i--;j--}else if(t[i-1][j]>=t[i][j-1])i--;else j--}
 return {len:t[n][m],used:used};
}
function esc(v){return String(v==null?'':v).replace(/[&<>"']/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]})}
/* The paragraph with the matched words marked; long paragraphs are cut around the first mark. */
function show(text,marks,exactRun){
 text=text.replace(/\s+/g,' ').trim();
 var toks=[],re=/[\p{L}\p{N}]+/gu,m,k=0;
 while((m=re.exec(text))){var w=TS.words(m[0]);if(w.length===1){toks.push({w:w[0],s:m.index,e:m.index+m[0].length})}else if(w.length>1){w.forEach(function(x){toks.push({w:x,s:m.index,e:m.index+m[0].length})})}}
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
/* Classify one paragraph against the quote: {kind:'exact',at,n} | {kind:'close',score,marks} | null */
function judge(P,paraText){
 var pw=TS.words(paraText),at=findRun(pw,P.words);
 if(P.words.length>=3&&at>=0)return {kind:'exact',at:at,n:P.words.length};
 var L=lcs(P.words,pw),score=L.len/P.words.length;
 if(P.words.length>=4&&score>=CLOSE_MIN)return {kind:'close',score:score,len:L.len,marks:L.used};
 return null;
}
var api={clean:clean,parse:parse,findRun:findRun,lcs:lcs,judge:judge,show:show,CLOSE_MIN:CLOSE_MIN};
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
  cite:{author:ed.a,title:ed.t,part:head?head[1]:'',edition:ed.c||ed.l,url:SITE+href}};
}
function card(man,r,kind,P){
 var x=info(man,r),li=document.createElement('li');li.className='qf-hit qf-'+kind;
 var tag=kind==='exact'?'<span class="qf-tag qf-tag-exact">Exact match</span>':'<span class="qf-tag qf-tag-close">Close, not exact</span> <span class="qf-score">'+r.j.len+' of '+P.words.length+' words, in order</span>';
 var body=kind==='exact'?show(r.text,null,r.j):show(r.text,r.j.marks,null);
 li.innerHTML='<p class="qf-line">'+tag+'</p><blockquote class="qf-passage">'+body+'</blockquote>'
  +'<p class="qf-where"><a href="'+esc(x.href)+'">'+esc(x.ed.t)+'</a> by '+esc(x.ed.a)+(x.head?' \u00b7 '+esc(x.head[1]):'')+'</p>'
  +'<p class="qf-ed small">'+esc(x.ed.c||x.ed.l||'')+'</p>'
  +'<p class="qf-acts"><a class="btn ghost" href="'+esc(x.href)+'">Read it in the book</a> <button type="button" class="btn ghost" data-k="link">Copy link</button> <button type="button" class="btn ghost" data-k="cite">Copy citation</button><span class="small qf-status" role="status" aria-live="polite"></span></p>';
 li.addEventListener('click',function(ev){
  var b=ev.target.closest('button[data-k]');if(!b)return;var st=li.querySelector('.qf-status'),C=root.BCCite;
  var txt=b.getAttribute('data-k')==='link'?x.abs:(C?C.citation(x.cite):x.abs);
  (navigator.clipboard?navigator.clipboard.writeText(txt):Promise.reject()).then(function(){st.textContent=' Copied.'},function(){st.textContent=' Could not copy. Select the link on the title and copy it.'});
 });
 return li;
}
function setState(s,msg){$('qf-meta').textContent=msg||'';var a=$('qf-ask');if(a)a.hidden=!(s==='close'||s==='none')}
function run(q){
 var out=$('qf-out');out.innerHTML='';q=String(q||'').trim();var mine=CUR={q:q};
 if(!q){setState('idle','');return}
 setState('busy','Looking\u2026');
 json('manifest.json').then(function(man){
  var P=parse(q,man.stop);
  if(P.words.length<4||!P.look.length){setState('idle','Paste a longer line (four words or more) so the match means something.');return}
  return candidates(man,P.look).then(function(count){
   if(CUR!==mine)return;
   return verify(man,P,fullMatches(count,P.look.length),MAXEXACT).then(function(found){
    var ex=found.filter(function(r){return r.j.kind==='exact'});
    if(ex.length){
     if(CUR!==mine)return;
     ex.forEach(function(r){out.appendChild(card(man,r,'exact',P))});
     setState('exact','Found word for word in '+ex.length+(ex.length===1?' edition':' editions')+' hosted here. This shows only that these texts contain the line; it does not settle who said it first or whether another edition reads differently.');return;
    }
    return verify(man,P,nearMatches(count,P.look.length),MAXCLOSE*3).then(function(found2){
     if(CUR!==mine)return;
     var cl=found2.filter(function(r){return r.j.kind==='close'}).sort(function(a,b){return b.j.score-a.j.score}).slice(0,MAXCLOSE);
     if(cl.length){cl.forEach(function(r){out.appendChild(card(man,r,'close',P))});
      setState('close','No paragraph has these exact words. These are the closest passages in the hosted texts. Compare the wording yourself: a close match is not the same quote.');return}
     setState('none','Not found in the '+man.eds.length+' editions hosted here. That does not show the line is genuine or false: it may sit in a book we do not host, be a paraphrase, or be translated differently.');
    });
   });
  });
 }).catch(function(){if(CUR===mine)setState('idle','The search index could not load. Check your connection and try again.')});
}
function init(){
 var form=$('qf-form'),input=$('qf-q');if(!form||!input)return;
 form.addEventListener('submit',function(ev){ev.preventDefault();var q=input.value.trim();history.replaceState(null,'','/quote-finder/'+(q?'?q='+encodeURIComponent(q.slice(0,500)):''));run(q)});
 var q=new URLSearchParams(location.search).get('q');if(q){input.value=q.slice(0,500);run(input.value)}
}
if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',init);else init();
})(typeof window!=='undefined'?window:globalThis);
