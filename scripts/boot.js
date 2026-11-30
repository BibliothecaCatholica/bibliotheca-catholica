/* Keep plain pages useful when the interactive application cannot start. No telemetry or storage.
   The notice's words are written here, not in the page, so crawlers and text-only readers never see an error message
   in the HTML; the empty #app-status (data-nosnippet) is filled only after a real startup failure. */
(function(root){
'use strict';
var ready=false,failed=false,timer=null;
var critical=/\/(?:app\.js|data\/(?:data|library)\.js|scripts\/(?:library|search|saints|timeline|rights)\.js)(?:\?|$)/;
var NOTICE='<p>Some interactive features did not load. All plain pages, directories, and source editions still work: '
 +'<a href="/library/">reading room</a>, <a href="/authors/">authors</a>, <a href="/saints/">saints</a>, and the <a href="/search/">title and author directory</a>.</p>'
 +'<p><button id="app-reload" type="button" class="btn ghost">Reload this page</button> '
 +'<a class="small" href="https://github.com/BibliothecaCatholica/bibliotheca-catholica/issues/new?template=site_problem.yml" target="_blank" rel="noopener">Report a site problem ↗</a></p>';
function show(){
 if(!document.body)return;
 var notice=document.getElementById('app-status');if(!notice)return;
 if(!notice.innerHTML)notice.innerHTML=NOTICE;
 var reload=document.getElementById('app-reload');if(reload)reload.onclick=function(){root.location.reload()};
 notice.hidden=false;
 document.documentElement.classList.add('app-unavailable');
 document.querySelectorAll('a[href]').forEach(function(a){
  var href=a.getAttribute('href'),m=/^#\/(author|work|editions|reading|saints)\/([a-z0-9-]+)$/.exec(href||'');
  if(m)a.href='/'+m[1]+'/'+m[2]+'/';
 });
}
function fail(){failed=true;clearTimeout(timer);show()}
root.BCBoot={ready:function(){ready=true;clearTimeout(timer);if(!failed){var n=document.getElementById('app-status');if(n)n.hidden=true}},fail:fail};
root.addEventListener('error',function(e){var src=e.target&&e.target.tagName==='SCRIPT'?e.target.src:e.filename;
 if(!ready&&src&&critical.test(src))fail();
},true);
root.addEventListener('DOMContentLoaded',function(){
 if(failed)show();else if(!ready)timer=setTimeout(fail,10000);
});
})(window);
