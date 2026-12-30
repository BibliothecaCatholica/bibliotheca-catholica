/* Standalone Catholic Citation & Quote Card Generator (/cite/).
   Zero external dependencies; reuses BCCite from /scripts/cite.js and reads /data/library.json. */
(function(){
'use strict';
var SITE='https://bibliothecacatholica.com';
var WORKS=[];

function byId(id){return document.getElementById(id)}
function clean(s){return String(s||'').replace(/\s+/g,' ').trim()}
function stripDot(s){return clean(s).replace(/\.$/,'')}
function stop(s){s=clean(s);return !s?'':/[.!?]["']?$/.test(s)?s:s+'.'}

function pickEdition(w){
 var eds=w&&w.editions||[];
 for(var i=0;i<eds.length;i++){
  if(eds[i]&&eds[i].text)return eds[i];
 }
 return eds[0]||null;
}

function getTranslators(ed){
 var list=(ed&&ed.contributors)||[];
 return list.filter(function(c){return c&&/translator/i.test(c.role||'')})
  .map(function(c){return String(c.name||'').split(/, (?=[0-9])/)[0].trim()})
  .filter(Boolean);
}

function buildInfo(){
 var sel=byId('bc-cite-work');
 var wid=sel?sel.value:'';
 var w=null;
 for(var i=0;i<WORKS.length;i++){if(WORKS[i].id===wid){w=WORKS[i];break}}
 var part=clean((byId('bc-cite-part')||{}).value);
 var quote=clean((byId('bc-cite-quote')||{}).value);
 if(!w){
  return {quote:quote,info:{author:'',title:'',translators:[],part:part,edition:'',url:SITE,workId:''}};
 }
 var ed=pickEdition(w);
 var tr=getTranslators(ed);
 var edLabel=(ed&&(ed.editionCredit||ed.label||ed.sourceTitle||ed.source))||'Verified public-domain edition';
 var url=SITE+'/work/'+w.id+'/';
 return {
  quote:quote,
  info:{
   author:w.author||'',
   title:w.title||'',
   translators:tr,
   part:part,
   edition:String(edLabel),
   url:url,
   workId:w.id
  }
 };
}

function citationTurabian(info){
 var parts=[];
 if(info.author)parts.push(stop(info.author));
 if(info.title)parts.push(stop(info.title));
 if(info.translators&&info.translators.length){
  parts.push(stop('Translated by '+info.translators.join(', ')));
 }
 if(info.part)parts.push(stop(info.part));
 if(info.edition)parts.push(stop(info.edition));
 parts.push('Bibliotheca Catholica.');
 if(info.url)parts.push(info.url+'.');
 return parts.filter(Boolean).join(' ');
}

function updateOutputs(){
 var data=buildInfo();
 var info=data.info;
 var chEl=byId('bc-cite-chicago');
 var mlaEl=byId('bc-cite-mla');
 var turEl=byId('bc-cite-turabian');
 var qPreview=byId('bc-cite-preview');
 if(!info.title){
  if(chEl)chEl.textContent='Select a hosted work above to generate a citation.';
  if(mlaEl)mlaEl.textContent='';
  if(turEl)turEl.textContent='';
  if(qPreview)qPreview.textContent='';
  return;
 }
 var BC=window.BCCite;
 var ch=BC&&BC.citation?BC.citation(info):citationTurabian(info);
 var mla=BC&&BC.citationMLA?BC.citationMLA(info):ch;
 var tur=citationTurabian(info);
 if(chEl)chEl.textContent=ch;
 if(mlaEl)mlaEl.textContent=mla;
 if(turEl)turEl.textContent=tur;
 if(qPreview)qPreview.textContent=data.quote?('\u201C'+data.quote+'\u201D\n\n'+info.author+', '+info.title+(info.part?', '+info.part:'')):'Add an optional quote excerpt above to preview and download a parchment PNG Quote Card.';
}

function copyText(text,btn){
 if(!text)return;
 var orig=btn?btn.textContent:'';
 function done(){
  if(!btn)return;
  btn.textContent='Copied';
  setTimeout(function(){btn.textContent=orig},1600);
 }
 if(navigator.clipboard&&navigator.clipboard.writeText){
  navigator.clipboard.writeText(text).then(done,function(){fallbackCopy(text,done)});
 }else{
  fallbackCopy(text,done);
 }
}

function fallbackCopy(text,cb){
 var ta=document.createElement('textarea');
 ta.value=text;ta.style.position='fixed';ta.style.opacity='0';
 document.body.appendChild(ta);ta.select();
 try{document.execCommand('copy')}catch(e){}
 ta.remove();
 if(cb)cb();
}

function populateWorks(data){
 var raw=(data&&data.works)||[];
 var sel=byId('bc-cite-work');
 if(!sel)return;
 WORKS=raw.filter(function(w){
  return w&&w.id&&w.title&&(w.editions||[]).some(function(e){return e&&e.text});
 }).sort(function(a,b){
  return String(a.title).localeCompare(String(b.title));
 });
 sel.innerHTML='';
 var opt0=document.createElement('option');
 opt0.value='';opt0.textContent='Choose a hosted work ('+WORKS.length+' verified editions)';
 sel.appendChild(opt0);
 for(var i=0;i<WORKS.length;i++){
  var w=WORKS[i];
  var o=document.createElement('option');
  o.value=w.id;
  o.textContent=w.title+(w.author?' ('+w.author+')':'');
  sel.appendChild(o);
 }
 // Default to Confessions if present for immediate live preview
 var def='';
 for(var j=0;j<WORKS.length;j++){if(WORKS[j].id==='confessions'){def='confessions';break}}
 if(!def&&WORKS.length)def=WORKS[0].id;
 if(def)sel.value=def;
 updateOutputs();
}

function init(){
 var sel=byId('bc-cite-work');
 if(!sel)return;
 var partEl=byId('bc-cite-part');
 var quoteEl=byId('bc-cite-quote');
 sel.addEventListener('change',updateOutputs);
 if(partEl)partEl.addEventListener('input',updateOutputs);
 if(quoteEl)quoteEl.addEventListener('input',updateOutputs);

 var copyButtons=document.querySelectorAll('[data-cite-copy]');
 for(var i=0;i<copyButtons.length;i++){
  (function(btn){
   btn.addEventListener('click',function(){
    var target=byId(btn.getAttribute('data-cite-copy'));
    if(target)copyText(target.textContent,btn);
   });
  })(copyButtons[i]);
 }

 var pngBtn=byId('bc-cite-png');
 if(pngBtn){
  pngBtn.addEventListener('click',function(){
   var data=buildInfo();
   if(!data.info.title){updateOutputs();return}
   var q=data.quote||'Read verified Catholic primary texts free online without ads or accounts.';
   if(window.BCCite&&window.BCCite.renderQuoteCard){
    window.BCCite.renderQuoteCard(q,data.info);
   }
  });
 }

 fetch('/data/library.json')
  .then(function(r){return r.json()})
  .then(function(d){populateWorks(d);try{var w=new URLSearchParams(location.search).get('work'),s=byId('bc-cite-work');if(w&&s&&Array.prototype.some.call(s.options,function(o){return o.value===w})){s.value=w;s.dispatchEvent(new Event('change'))}}catch(e){}})
  .catch(function(){
   var sel2=byId('bc-cite-work');
   if(sel2)sel2.innerHTML='<option value="">Unable to load library catalog. Visit /library/ directly.</option>';
  });
}

if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',init);
else init();
})();
