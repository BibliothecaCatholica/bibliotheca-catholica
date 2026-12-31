// Click-to-match for the Academic view of a paired text (Latin beside English).
//   - Click or tap a sentence and the sentence(s) that match it on the other side light up. A pale, dashed
//     highlight means the match is less sure (data/parallel/sentences/<edition>.json, "unsure" links).
//   - Double-click a Latin word (press and hold on a phone) for its meaning: dictionary headword, parsing and a short gloss
//     (data/latin-words/<edition>.json, from William Whitaker's WORDS).
// The texts are never changed: sentences are wrapped in <span class="cm"> at character offsets, and the text stays exactly
// as hosted. Called by scripts/library.js after each paint of the reader: BCClickMatch.after(article, layer, edition).
// Nothing here is stored or sent anywhere; the two data files are fetched only when a book has them.
(function(){
'use strict';
var W=typeof window!=='undefined'?window:this;
var DATA={},WORDS={},RAW={};

// ---------- pure core (unit-tested in tests/click-match.test.js) ----------
// Latin spelling as the word list keys it: lower case, ae/oe spelled out, no accents, u for v, i for j.
function norm(w){
 w=String(w).toLowerCase().replace(/æ/g,'ae').replace(/œ/g,'oe').replace(/ǽ/g,'ae');
 try{w=w.normalize('NFD').replace(/[\u0300-\u036f]/g,'')}catch(err){}
 return w.replace(/j/g,'i').replace(/v/g,'u');
}
// Where each raw-text offset falls in the text the page shows. The page drops the _emphasis_ marks, may drop the space after a
// paragraph number (drop-cap openings) and may fold line breaks. Returns an array of length raw.length+1 (offset into the shown
// text for every raw offset) or null if the two texts do not line up.
function mapOffsets(raw,shown){
 var map=new Array(raw.length+1),i=0,j=0,isWs=function(c){return /\s/.test(c)};
 while(i<raw.length){
  map[i]=j;
  var r=raw.charAt(i),s=shown.charAt(j);
  if(j<shown.length&&r===s){i++;j++;continue}
  if(r==='_'){i++;continue}
  if(isWs(r)&&(j>=shown.length||!isWs(s))){i++;continue}
  if(j<shown.length&&isWs(s)&&!isWs(r)){j++;continue}
  if(j<shown.length&&isWs(r)&&isWs(s)){i++;j++;continue}
  return null;
 }
 map[raw.length]=j;
 return map;
}
// The word under character offset `at` in `text` (letters, including the ligatures æ and œ), or ''.
function wordAt(text,at){
 var re=/[A-Za-zÀ-ÖØ-öø-ÿĀ-ſǽ]/;
 if(at<0||at>text.length)return '';
 var a=at,b=at;
 if(a>=text.length||!re.test(text.charAt(a))){if(a>0&&re.test(text.charAt(a-1)))a--;else return ''}
 b=a;
 while(a>0&&re.test(text.charAt(a-1)))a--;
 while(b<text.length&&re.test(text.charAt(b)))b++;
 return text.slice(a,b);
}
function shortGloss(g,n){g=String(g||'').replace(/^\|+/,'').trim();if(g.length<=n)return g;var cut=g.slice(0,n),k=Math.max(cut.lastIndexOf(';'),cut.lastIndexOf(','));return (k>n*0.5?cut.slice(0,k):cut.replace(/\s+\S*$/,''))+' …'}
// Group a word's analyses for display: one line per headword and part of speech, parsings joined.
function describeWord(forms){
 var out=[],idx={};
 (forms||[]).forEach(function(r){
  var k=r[0]+'|'+r[1]+'|'+r[3];
  if(idx[k]==null){idx[k]=out.length;out.push({head:r[0],pos:r[1],parsings:[],gloss:r[3]})}
  if(r[2]&&out[idx[k]].parsings.indexOf(r[2])<0)out[idx[k]].parsings.push(r[2]);
 });
 return out.slice(0,3);
}
var core={norm:norm,mapOffsets:mapOffsets,wordAt:wordAt,describeWord:describeWord,shortGloss:shortGloss};
if(typeof module!=='undefined'&&module.exports)module.exports=core;
if(typeof document==='undefined')return;

// ---------- the page ----------
function getJSON(url){
 if(!DATA[url])DATA[url]=fetch(url).then(function(r){if(!r.ok)throw 0;return r.json()}).catch(function(){return null});
 return DATA[url];
}
function getText(url){
 if(!RAW[url])RAW[url]=fetch(url).then(function(r){if(!r.ok)throw 0;return r.text()}).then(function(t){
  return t.replace(/\r/g,'').split(/\n\s*\n/).map(function(p){return p.trim()}).filter(Boolean);
 }).catch(function(){return null});
 return RAW[url];
}
function unwrap(art){
 Array.prototype.forEach.call(art.querySelectorAll('span.cm'),function(s){
  var p=s.parentNode;if(!p)return;
  while(s.firstChild)p.insertBefore(s.firstChild,s);
  p.removeChild(s);p.normalize();
 });
 art.classList.remove('cm-ready');
}
// Wrap the sentences `items` ([{s,e,k}] raw offsets, key) of one element whose raw text is `raw`.
function wrapElement(el,raw,items){
 var nodes=[],walker=document.createTreeWalker(el,NodeFilter.SHOW_TEXT,{acceptNode:function(n){return n.parentNode&&n.parentNode.closest('button,.sr-only')?NodeFilter.FILTER_REJECT:NodeFilter.FILTER_ACCEPT}}),n,pos=0,shown='';
 while((n=walker.nextNode())){nodes.push({node:n,start:pos,end:pos+n.nodeValue.length});pos+=n.nodeValue.length;shown+=n.nodeValue}
 var map=mapOffsets(raw,shown);
 if(!map)return 0;
 var jobs=[];
 items.forEach(function(it){
  var ds=map[it.s],de=map[it.e];
  if(ds==null||de==null||de<=ds)return;
  nodes.forEach(function(t){
   if(t.node.parentNode&&t.node.parentNode.closest&&t.node.parentNode.closest('.tqs,.us'))return;
   var a=Math.max(ds,t.start),b=Math.min(de,t.end);
   if(b>a)jobs.push({node:t.node,a:a-t.start,b:b-t.start,k:it.k});
  });
 });
 // split from the end of each text node so earlier offsets stay valid
 jobs.sort(function(x,y){return x.node===y.node?y.a-x.a:0});
 jobs.forEach(function(j){
  var mid=j.a>0?j.node.splitText(j.a):j.node;
  if(j.b-j.a<mid.nodeValue.length)mid.splitText(j.b-j.a);
  var sp=document.createElement('span');sp.className='cm';sp.setAttribute('data-k',j.k);
  mid.parentNode.insertBefore(sp,mid);sp.appendChild(mid);
 });
 return jobs.length;
}
var STATE={art:null,sent:null,link:null,hint:null};
function keyOf(side,b,s){return side+b+'.'+s}
function clearActive(art){
 Array.prototype.forEach.call(art.querySelectorAll('.cm-on,.cm-soft'),function(n){n.classList.remove('cm-on','cm-soft')});
 STATE.link=null;setNote('');
}
function setNote(t){
 var h=document.getElementById('cm-note');
 if(h)h.textContent=t;
}
function activate(art,li,side){
 clearActive(art);closePeek();
 var L=STATE.sent.links[li],soft=L.k!=='sure',other=[],mine=[];
 L.en.concat(L.la).forEach(function(x,i){
  var sd=i<L.en.length?'e':'l',k=keyOf(sd,x[0],x[1]);
  Array.prototype.forEach.call(art.querySelectorAll('span.cm[data-k="'+k+'"]'),function(n){
   n.classList.add('cm-on');if(soft)n.classList.add('cm-soft');
   (sd===side?mine:other).push(n);
  });
 });
 STATE.link=li;
 setNote(soft?'Possible match, less sure.':'');
 // A phone shows the Latin above its English, so the match can be off screen: show it in a small card with a way to jump to it.
 var hidden=other.length&&other.some(function(n){var r=n.getBoundingClientRect();return r.top<64||r.bottom>innerHeight-76});
 if(hidden)showPeek(art,other,side==='e'?'Latin':'English',soft);
}
// Keyboard: one tab stop (the first sentence); arrows step through the sentences in reading order and show each match;
// Enter or Space shows the match again; Shift+W steps through the words of a Latin sentence and shows each meaning; Escape clears.
function sentenceNodes(art){
 var seen={},out=[];
 Array.prototype.forEach.call(art.querySelectorAll('span.cm'),function(n){var k=n.getAttribute('data-k');if(!seen[k]){seen[k]=1;out.push(n)}});
 return out;
}
function setupKeys(art){
 var list=sentenceNodes(art);STATE.list=list;
 list.forEach(function(n,i){n.setAttribute('role','button');n.setAttribute('tabindex',i===0?'0':'-1');n.setAttribute('aria-label','Sentence, show its match')});
 if(art.__cmKeys)return;art.__cmKeys=true;
 art.addEventListener('keydown',function(ev){
  var n=ev.target.closest&&ev.target.closest('span.cm');if(!n||ev.altKey||ev.ctrlKey||ev.metaKey)return;
  var list=STATE.list||[],i=list.indexOf(n);if(i<0)return;
  var go=null;
  if(ev.key==='ArrowDown'||ev.key==='ArrowRight')go=i+1;else if(ev.key==='ArrowUp'||ev.key==='ArrowLeft')go=i-1;
  if(go!==null){ev.preventDefault();if(list[go]){list[i].setAttribute('tabindex','-1');list[go].setAttribute('tabindex','0');list[go].focus();list[go].click()}return}
  if(ev.key==='Enter'||ev.key===' '){ev.preventDefault();n.click();return}
  if((ev.key==='W'||ev.key==='w')&&ev.shiftKey&&n.closest('.la-line')){
   ev.preventDefault();var ws=n.textContent.match(/[A-Za-zÀ-ÖØ-öø-ÿĀ-ſǽ]+/g)||[];if(!ws.length)return;
   n.__w=((n.__w==null?-1:n.__w)+1)%ws.length;var r=n.getBoundingClientRect();showWord(ws[n.__w],r.left+r.width/2,r.top+r.height/2);
  }
 });
}
function closePeek(){var p=document.getElementById('cm-peek');if(p)p.remove()}
function showPeek(art,nodes,label,soft){
 var p=document.createElement('div');p.id='cm-peek';p.setAttribute('role','region');p.setAttribute('aria-label','Matching sentence');
 if(soft)p.classList.add('cm-soft');
 var h=document.createElement('div');h.className='cm-peek-h';
 var l=document.createElement('span');l.textContent=label+(soft?' (less sure match)':'');h.appendChild(l);
 var go=document.createElement('button');go.type='button';go.textContent='Show in text';
 go.onclick=function(){try{nodes[0].scrollIntoView({block:'center',behavior:matchMedia('(prefers-reduced-motion: reduce)').matches?'auto':'smooth'})}catch(err){}closePeek()};
 var x=document.createElement('button');x.type='button';x.setAttribute('aria-label','Close');x.textContent='×';x.onclick=closePeek;
 var bt=document.createElement('span');bt.appendChild(go);bt.appendChild(x);h.appendChild(bt);p.appendChild(h);
 var t=document.createElement('div');t.className='cm-peek-t';t.lang=label==='Latin'?'la':'en';
 t.textContent=nodes.map(function(n){return n.textContent}).join(' ').replace(/\s+/g,' ').trim();p.appendChild(t);
 document.body.appendChild(p);
}
function closePop(){var p=document.getElementById('cm-pop');if(p)p.remove()}
function showWord(word,x,y){
 var id=STATE.edition;
 // A shared list (the Bible books) is cut by first letter so a phone fetches one small piece; older books have their own file.
 var lex=STATE.sent&&STATE.sent.lexicon,nw=norm(word);
 getJSON(lex?'/data/latin-words/'+lex+'/'+nw.charAt(0)+'.json':'/data/latin-words/'+id+'.json').then(function(d){
  closePop();
  var pop=document.createElement('div');pop.id='cm-pop';pop.setAttribute('role','dialog');pop.setAttribute('aria-label','Meaning of '+word);
  var h=document.createElement('div');h.className='cm-pop-h';h.textContent=word;pop.appendChild(h);
  var rows=d&&d.forms?describeWord((d.forms[norm(word)]||[]).map(function(r){return [r[0],r[1],r[2],d.glosses[r[3]]]})):[];
  if(!rows.length){var none=document.createElement('p');none.className='cm-pop-none';none.textContent='No meaning found for this form. It may be a name, a Greek or Hebrew word, or a misprint in the printing.';pop.appendChild(none)}
  rows.forEach(function(r){
   var row=document.createElement('div');row.className='cm-pop-row';
   var hd=document.createElement('div');hd.className='cm-pop-hd';
   var b=document.createElement('b');b.textContent=r.head;hd.appendChild(b);
   var pos=document.createElement('span');pos.textContent=' '+r.pos+(r.parsings.length?' · '+r.parsings.slice(0,2).join(' / '):'');hd.appendChild(pos);
   row.appendChild(hd);
   var g=document.createElement('div');g.className='cm-pop-g';g.textContent=shortGloss(r.gloss,130);row.appendChild(g);
   pop.appendChild(row);
  });
  var cr=document.createElement('div');cr.className='cm-pop-cr';cr.textContent="Meanings: William Whitaker's WORDS";pop.appendChild(cr);
  document.body.appendChild(pop);
  var w=pop.offsetWidth,hgt=pop.offsetHeight,left=Math.max(8,Math.min(x-w/2,innerWidth-w-8)),top=y+18;
  if(top+hgt>innerHeight-8)top=Math.max(8,y-hgt-14);
  pop.style.left=left+scrollX+'px';pop.style.top=top+scrollY+'px';
 });
}
function pointWord(x,y){
 var node,off;
 if(document.caretPositionFromPoint){var cp=document.caretPositionFromPoint(x,y);if(cp){node=cp.offsetNode;off=cp.offset}}
 else if(document.caretRangeFromPoint){var cr=document.caretRangeFromPoint(x,y);if(cr){node=cr.startContainer;off=cr.startOffset}}
 if(!node||node.nodeType!==3)return null;
 var w=wordAt(node.nodeValue,off);
 return w?{word:w,node:node}:null;
}
function inLatin(node){var el=node&&(node.nodeType===1?node:node.parentElement);return el&&el.closest('.la-line')}
function wire(art){
 if(art.__cmWired)return;art.__cmWired=true;
 art.addEventListener('click',function(ev){
  var sp=ev.target.closest&&ev.target.closest('span.cm');
  if(!sp||!STATE.sent){if(!ev.target.closest('#cm-pop')){closePop();}return}
  var sel=getSelection&&getSelection();if(sel&&!sel.isCollapsed&&ev.detail<2)return;
  closePop();
  var k=sp.getAttribute('data-k'),li=STATE.sent.index[k];
  if(li!=null)activate(art,li,k.charAt(0));
 });
 art.addEventListener('dblclick',function(ev){
  var pw=pointWord(ev.clientX,ev.clientY);
  if(!pw||!inLatin(pw.node))return;
  showWord(pw.word,ev.clientX,ev.clientY);
 });
 // press and hold on a phone
 var timer=null,sx=0,sy=0;
 art.addEventListener('touchstart',function(ev){
  if(ev.touches.length!==1)return;var t=ev.touches[0];sx=t.clientX;sy=t.clientY;
  clearTimeout(timer);
  timer=setTimeout(function(){var pw=pointWord(sx,sy);if(pw&&inLatin(pw.node)){showWord(pw.word,sx,sy);try{getSelection().removeAllRanges()}catch(err){}}},520);
 },{passive:true});
 ['touchend','touchcancel'].forEach(function(n){art.addEventListener(n,function(){clearTimeout(timer)},{passive:true})});
 art.addEventListener('touchmove',function(ev){var t=ev.touches[0];if(Math.abs(t.clientX-sx)>10||Math.abs(t.clientY-sy)>10)clearTimeout(timer)},{passive:true});
 document.addEventListener('keydown',function(ev){if(ev.key==='Escape'){closePop();closePeek();if(STATE.art)clearActive(STATE.art)}});
 document.addEventListener('click',function(ev){if(!ev.target.closest('#cm-pop')&&!ev.target.closest('#reading-text'))closePop()});
}
// Called by library.js after every paint. `L` is the layer shown beside the English (null in Reading view).
function after(art,L,e){
 if(!art)return;
 unwrap(art);closePop();closePeek();
 STATE.art=art;STATE.sent=null;STATE.edition=e&&e.id;
 var note=document.getElementById('cm-note');
 if(!L||!e||!e.id){if(note)note.remove();return}
 var base='/data/parallel/sentences/'+e.id+'.json';
 Promise.all([getJSON(base),getText('/'+String(e.text||'').replace(/^\//,''))]).then(function(r){
  var d=r[0],en=r[1];
  if(!d||!en||!L.text||STATE.art!==art||!art.classList.contains('academic'))return;
  unwrap(art);
  var index={},byBlock={e:{},l:{}};
  d.links.forEach(function(lk,i){
   lk.en.forEach(function(x){index[keyOf('e',x[0],x[1])]=i;(byBlock.e[x[0]]=byBlock.e[x[0]]||{})[x[1]]=1});
   lk.la.forEach(function(x){index[keyOf('l',x[0],x[1])]=i;(byBlock.l[x[0]]=byBlock.l[x[0]]||{})[x[1]]=1});
  });
  var bad=0,done=0;
  Object.keys(byBlock.e).forEach(function(b){
   var el=document.getElementById('reading-p-'+b);if(!el||en[b]==null)return;
   var sp=d.sentences.en[b],items=Object.keys(byBlock.e[b]).map(function(s){return {s:sp[s][0],e:sp[s][1],k:keyOf('e',b,s)}});
   if(wrapElement(el,en[b],items))done++;else bad++;
  });
  Object.keys(byBlock.l).forEach(function(b){
   var el=art.querySelector('.la-sec[data-b="'+b+'"]');if(!el||L.text[b]==null)return;
   var sp=d.sentences.la[b],items=Object.keys(byBlock.l[b]).map(function(s){return {s:sp[s][0],e:sp[s][1],k:keyOf('l',b,s)}});
   if(wrapElement(el,L.text[b],items))done++;else bad++;
  });
  STATE.sent={links:d.links,index:index,lexicon:d.lexicon||null};
  art.setAttribute('data-cm',done+'/'+(done+bad));
  art.classList.add('cm-ready');
  setupKeys(art);
  if(!document.getElementById('cm-note')){
   var hint=document.getElementById('rt-view-hint');
   if(hint){var n=document.createElement('p');n.id='cm-note';n.className='small cm-note';n.setAttribute('role','status');n.setAttribute('aria-live','polite');hint.parentNode.appendChild(n)}
  }
  var hint2=document.getElementById('rt-view-hint');
  if(hint2&&!/Click a sentence/.test(hint2.textContent))hint2.textContent=hint2.textContent+' Click a sentence to see its match; double-click a Latin word for its meaning.';
  wire(art);
 });
}
W.BCClickMatch={after:after};
})();
