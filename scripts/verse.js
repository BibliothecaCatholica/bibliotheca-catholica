/* Open a Bible verse (December 30, 2026): "John 3:16", "Daniel 13", "1 Cor 13:4-7" open our own Douay-Rheims chapter page,
   at the verse. Replaces the Study Desk's Scripture form (which opened an outside Bible). The index is data/bible-index.json
   (tools/build_bible_index.py): every Douay-Rheims book we host, its chapters, and the names readers type. */
(function(root){
'use strict';
var WORDNUM={first:'1',second:'2',third:'3',fourth:'4','1st':'1','2nd':'2','3rd':'3','4th':'4',iv:'4',iii:'3',ii:'2',i:'1'};
function clean(s){return String(s||'').toLowerCase().replace(/[\u2013\u2014]/g,'-').replace(/(\d)\s*[.,]\s*(?=\d)/g,'$1:').replace(/\./g,' ').replace(/\s+/g,' ').trim()}
/* "1 cor 13:4-7" -> {name:'1 cor',ch:13,v:4,to:7}; null when it is not a reference. */
function parse(text){
 var s=clean(text),num='',m;
 if((m=/^(first|second|third|fourth|1st|2nd|3rd|4th|iii|ii|iv|i)\s+([a-z].*)$/.exec(s)))num=WORDNUM[m[1]],s=m[2];
 else if((m=/^(\d)\s*([a-z].*)$/.exec(s)))num=m[1],s=m[2];
 m=/^([a-z][a-z ]*?)(?:\s+(\d{1,3})(?:\s*[: ]\s*(\d{1,3})(?:\s*-\s*(\d{1,3}))?)?)?$/.exec(s);
 if(!m)return null;
 return {name:(num?num+' ':'')+m[1].trim(),ch:m[2]?+m[2]:0,v:m[3]?+m[3]:0,to:m[4]?+m[4]:0};
}
/* The books a name can mean: an exact name first; otherwise names that begin with it (three letters or more). */
function books(idx,name){
 var exact=idx.filter(function(b){return b.n.indexOf(name)>=0});
 if(exact.length)return exact;
 if(name.replace(/^\d /,'').length<3)return [];
 return idx.filter(function(b){return b.n.some(function(n){return n.indexOf(name)===0})});
}
function lookup(idx,text){
 var p=parse(text);if(!p)return {error:'Try a book, chapter, and verse, such as John 3:16 or Daniel 13.'};
 var bs=books(idx,p.name);if(!bs.length)return {error:'No book called "'+text.trim()+'" in the Douay-Rheims. Try the book name, such as Genesis, 1 Corinthians, or Apocalypse.'};
 var out=[];
 bs.forEach(function(b){
  var ch=p.ch||1,hit=b.c.filter(function(c){return c[0]===ch})[0];
  if(!hit){out.push({book:b.t,error:b.t+' has '+b.c.length+' chapters.'});return}
  var label=b.t.replace(/^The /,'')+' '+ch+(p.v?':'+p.v+(p.to&&p.to>p.v?'-'+p.to:''):'');
  out.push({id:b.id,book:b.t,label:label,href:'/work/'+b.id+'/ch/'+hit[1]+'/'+(p.v?'#v'+p.v:''),psalm:/psalms/.test(b.id)});
 });
 return {results:out};
}
var cache=null;
function load(cb){if(cache)return cb(cache);fetch('/data/bible-index.json').then(function(r){return r.json()}).then(function(d){cache=d;cb(d)}).catch(function(){cb(null)})}
root.BCVerse={parse:parse,lookup:lookup,load:load,looksLikeReference:function(t){var p=parse(t);return !!(p&&p.ch)}};
if(typeof module!=='undefined'&&module.exports)module.exports=root.BCVerse;
})(typeof window!=='undefined'?window:this);
