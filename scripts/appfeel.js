/* Phone-app feel (December 23, 2026): a quiet "Add to your phone" invitation and an opening screen for the home-screen app.
   Nothing here is shown on a first visit, and nothing leaves the device: no analytics, no personal data.
   Opening screen: only when the site is opened from the home-screen icon (standalone), once per launch.
   Invitation: only from a second day of visiting, never in standalone, dismissed for good by "Not now" or by installing.
   Storage: bc-visit-days (list of day strings), bc-install-dismissed. */
(function(){
'use strict';
var W=window,D=document,DAYS='bc-visit-days',DISMISS='bc-install-dismissed',deferred=null;
function get(k){try{return localStorage.getItem(k)}catch(e){return null}}
function set(k,v){try{localStorage.setItem(k,v)}catch(e){}}
function standalone(){return !!((W.matchMedia&&W.matchMedia('(display-mode: standalone)').matches)||W.navigator.standalone===true)}
function reduced(){return !!(W.matchMedia&&W.matchMedia('(prefers-reduced-motion: reduce)').matches)}
function isIOS(){var u=W.navigator.userAgent||'';return /iPad|iPhone|iPod/.test(u)||(W.navigator.platform==='MacIntel'&&W.navigator.maxTouchPoints>1)}
function today(){var d=new Date();return d.getFullYear()+'-'+('0'+(d.getMonth()+1)).slice(-2)+'-'+('0'+d.getDate()).slice(-2)}
function noteVisit(){var l;try{l=JSON.parse(get(DAYS)||'[]')}catch(e){l=[]}if(!Array.isArray(l))l=[];var t=today();if(l.indexOf(t)<0){l.push(t);set(DAYS,JSON.stringify(l.slice(-30)))}return l.length}
var MARK='<svg class="brand-mark" viewBox="0 0 64 64" aria-hidden="true" focusable="false"><circle cx="32" cy="32" r="30" fill="none" stroke="currentColor" stroke-width="2.5"/><g fill="currentColor"><rect x="28" y="11" width="8" height="43" rx="4"/><rect x="11" y="26" width="42" height="8" rx="4"/><circle cx="32" cy="8" r="4"/><circle cx="27.5" cy="12" r="3.2"/><circle cx="36.5" cy="12" r="3.2"/><circle cx="32" cy="56" r="4"/><circle cx="27.5" cy="52" r="3.2"/><circle cx="36.5" cy="52" r="3.2"/><circle cx="8" cy="30" r="4"/><circle cx="12" cy="25.5" r="3.2"/><circle cx="12" cy="34.5" r="3.2"/><circle cx="56" cy="30" r="4"/><circle cx="52" cy="25.5" r="3.2"/><circle cx="52" cy="34.5" r="3.2"/></g></svg>';
var SHARE='<svg class="ai-share" viewBox="0 0 24 24" width="22" height="22" aria-label="Share" role="img"><path d="M12 15V3M12 3 8 7M12 3l4 4" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/><path d="M8 10H6.5A1.5 1.5 0 0 0 5 11.5v8A1.5 1.5 0 0 0 6.5 21h11a1.5 1.5 0 0 0 1.5-1.5v-8a1.5 1.5 0 0 0-1.5-1.5H16" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/></svg>';

/* Opening screen */
function splash(){
 if(!standalone())return;
 try{if(W.sessionStorage.getItem('bc-splashed'))return;W.sessionStorage.setItem('bc-splashed','1')}catch(e){return}
 var s=D.createElement('div');s.id='app-splash';s.setAttribute('aria-hidden','true');
 s.innerHTML='<img class="as-art" src="/assets/app/splash-james-1000.webp" srcset="/assets/app/splash-james-640.webp 640w, /assets/app/splash-james-1000.webp 1000w" sizes="100vw" alt=""><div class="as-shade"></div><div class="as-text">'+MARK+'<div class="as-eyebrow">Bibliotheca Catholica</div><div class="as-title">Tolle Lege</div><div class="as-trans">Take up and read</div></div>';
 D.documentElement.appendChild(s);
 var gone=false;function done(){if(gone)return;gone=true;s.classList.add('out');setTimeout(function(){if(s.parentNode)s.parentNode.removeChild(s)},reduced()?0:700)}
 ['pointerdown','keydown','touchstart','wheel'].forEach(function(t){D.addEventListener(t,done,{once:true,passive:true})});setTimeout(done,reduced()?400:1100);
}
splash();

/* Invitation */
function dismissed(){return !!get(DISMISS)}
function close(box,remember){if(remember)set(DISMISS,String(Date.now()));if(box&&box.parentNode)box.parentNode.removeChild(box)}
function invite(){
 if(standalone()||dismissed()||D.getElementById('app-invite'))return;
 var ios=isIOS();if(!ios&&!deferred)return;
 var b=D.createElement('aside');b.id='app-invite';b.setAttribute('aria-label','Add to your phone');
 b.innerHTML='<button type="button" class="ai-x" aria-label="Close and do not ask again">×</button><div class="ai-head"><span class="ai-icon">'+MARK+'</span><div><div class="ai-eyebrow">Keep it close</div><div class="ai-title">Add to your phone</div></div></div><p class="ai-lede">Open it like an app, read offline, and return to the page you left.</p>'
  +(ios?'<ol class="ai-steps"><li>Tap the Share button '+SHARE+' in Safari</li><li>Choose “Add to Home Screen”</li></ol>':'')
  +'<div class="ai-actions">'+(ios?'':'<button type="button" class="ai-go">Add to Home screen</button>')+'<button type="button" class="ai-no">Not now</button></div>';
 D.body.appendChild(b);
 b.querySelector('.ai-x').onclick=b.querySelector('.ai-no').onclick=function(){close(b,true)};
 var go=b.querySelector('.ai-go');if(go)go.onclick=function(){var p=deferred;deferred=null;close(b,true);if(p&&p.prompt)p.prompt()};
 b.addEventListener('keydown',function(ev){if(ev.key==='Escape')close(b,true)});
}
W.addEventListener('beforeinstallprompt',function(ev){ev.preventDefault();deferred=ev});
W.addEventListener('appinstalled',function(){set(DISMISS,String(Date.now()));var b=D.getElementById('app-invite');if(b)close(b,false)});
var days=noteVisit();
if(days>=2&&!standalone()&&!dismissed())setTimeout(invite,9000);
if(W.BC_APPFEEL_TEST)W.BC_APPFEEL={invite:invite,splash:splash,standalone:standalone};
})();
