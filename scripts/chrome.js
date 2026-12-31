/* Shared header behaviour for pages that do not load app.js (/study/, December 10, 2026): dark-mode toggle, phone menu, the
   Search button, Escape and click-to-close for the section lists, and the group underline for the page's own section.
   app.js does the same on every other page; keep the two in step. Events go through BCAnalytics only (theme_toggle). */
(function(){
  var $=function(s){return document.querySelector(s)},TB=$('.topbar');if(!TB)return;
  var menu=$('#mainnav'),mb=$('#menuBtn'),sb=$('#searchBtn'),tb=$('#themeBtn'),q=$('#q'),mbDrop=null,mbScrollY=0;
  function menuSet(open){if(!menu||!mb)return;var was=menu.classList.contains('open');if(open===was)return;if(open){mbScrollY=window.scrollY||window.pageYOffset||0;document.body.style.position='fixed';document.body.style.top='-'+mbScrollY+'px';document.body.style.left='0';document.body.style.right='0';document.body.style.width='100%'}menu.classList.toggle('open',open);document.documentElement.classList.toggle('menu-open',open);mb.setAttribute('aria-expanded',String(open));mb.setAttribute('aria-label',open?'Close menu':'Open menu');var mp=mb.querySelector('path');if(mp)mp.setAttribute('d',open?'M6 6l12 12M18 6L6 18':'M4 7h16M4 12h16M4 17h16');if(open&&!mbDrop&&document.body){mbDrop=document.createElement('div');mbDrop.className='nav-backdrop';mbDrop.setAttribute('aria-hidden','true');mbDrop.addEventListener('click',function(){menuSet(false)});mbDrop.addEventListener('wheel',function(e){e.preventDefault()},{passive:false});mbDrop.addEventListener('touchmove',function(e){e.preventDefault()},{passive:false});document.body.appendChild(mbDrop)}if(!open){document.body.style.position='';document.body.style.top='';document.body.style.left='';document.body.style.right='';document.body.style.width='';try{window.scrollTo({top:mbScrollY,behavior:'instant'})}catch(e){window.scrollTo(0,mbScrollY)}}}
  function searchSet(open){if(!sb)return;TB.classList.toggle('search-open',open);sb.setAttribute('aria-expanded',String(open));sb.setAttribute('aria-label',open?'Close search':'Search');if(open&&q)q.focus()}
  if(tb)tb.addEventListener('click',function(){var t=document.documentElement.dataset.theme==='dark'?'light':'dark';document.documentElement.dataset.theme=t;try{localStorage.setItem('hub-theme',t)}catch(e){}try{window.BCAnalytics&&window.BCAnalytics.track('theme_toggle',{theme:t})}catch(e){}});
  if(mb)mb.addEventListener('click',function(){menuSet(!menu.classList.contains('open'))});
  window.addEventListener('resize',function(){if(window.innerWidth>720&&menu&&menu.classList.contains('open'))menuSet(false)});
  if(sb)sb.addEventListener('click',function(){searchSet(!TB.classList.contains('search-open'))});
  document.addEventListener('keydown',function(e){
    if(menu&&menu.classList.contains('open')){
      if(e.key==='Escape'){menuSet(false);mb.focus();return}
      if(e.key==='Tab'){var fs=[mb].concat(Array.prototype.slice.call(menu.querySelectorAll('a[href],button:not([disabled])')).filter(function(el){return el.offsetParent!==null}));
        var first=fs[0],last=fs[fs.length-1];if(e.shiftKey&&document.activeElement===first){e.preventDefault();last.focus()}else if(!e.shiftKey&&document.activeElement===last){e.preventDefault();first.focus()}}
    }
    if(e.key==='Escape'){var open=document.querySelectorAll('.nav-g:hover,.nav-g:focus-within,.nav-g.nav-open');if(open.length){var g=e.target.closest&&e.target.closest('.nav-g');Array.prototype.forEach.call(open,function(x){x.classList.add('nav-shut');x.classList.remove('nav-open')});if(g){var l=g.querySelector('.nav-gl');if(l&&l!==e.target)l.focus()}}}
    if((e.key==='ArrowDown'||e.key==='ArrowUp')&&!(menu&&menu.classList.contains('open'))){var ag=e.target.closest&&e.target.closest('.nav-g');if(ag){var ai=Array.prototype.slice.call(ag.querySelectorAll('.nav-sub a'));if(ai.length){if(e.target.classList&&e.target.classList.contains('nav-gl')){if(e.key==='ArrowDown'){e.preventDefault();ag.classList.remove('nav-shut');ag.classList.add('nav-open');ai[0].focus()}}else{var ix=ai.indexOf(e.target);if(ix>=0){e.preventDefault();ai[(ix+(e.key==='ArrowDown'?1:-1)+ai.length)%ai.length].focus()}}}}}
    if(e.key==='/'&&!/input|textarea|select/i.test(document.activeElement.tagName)&&q){e.preventDefault();q.focus()}});
  document.addEventListener('focusout',function(e){var g=e.target.closest&&e.target.closest('.nav-g');if(g&&!g.contains(e.relatedTarget))g.classList.remove('nav-shut')});
  Array.prototype.forEach.call(document.querySelectorAll('.nav-g'),function(g){g.addEventListener('mouseleave',function(){g.classList.remove('nav-shut')})});
  document.addEventListener('click',function(e){var a=e.target.closest&&e.target.closest('.nav-sub a'),g=a&&a.closest('.nav-g');if(g)g.classList.add('nav-shut')});
  /* Seasonal blocks in the shared footer: the same rule as BCSeason() in scripts/boot.js, which /study/ does not load. */
  (function(){var d=new Date(),t=d.getFullYear()+'-'+('0'+(d.getMonth()+1)).slice(-2)+'-'+('0'+d.getDate()).slice(-2);
   Array.prototype.forEach.call(document.querySelectorAll('[data-show-until],[data-show-from]'),function(e){var u=e.getAttribute('data-show-until'),f=e.getAttribute('data-show-from');
    if(u&&t>u){e.parentNode.removeChild(e);return}if(f&&t>=f)e.hidden=false})})();
  var k=window.BC_BOOT;if(k)Array.prototype.forEach.call(document.querySelectorAll('.nav-gl[data-nav]'),function(a){if((' '+a.getAttribute('data-nav')+' ').indexOf(' '+k+' ')>=0)a.classList.add('on')});
})();
/* Study desk (polish pass 7, December 10, 2026): with JavaScript, one tool shows at a time under the tool menu; without it, every section stays on the page. */
(function(){
  var nav=document.querySelector('.study-nav');if(!nav||window.BC_BOOT!=='study')return;
  var links=Array.prototype.slice.call(nav.querySelectorAll('a[href^="#"]')),secs=links.map(function(a){return document.getElementById(a.getAttribute('href').slice(1))}).filter(Boolean);
  if(!secs.length)return;
  document.documentElement.classList.add('study-tabs');
  function show(id){if(!document.getElementById(id)||secs.indexOf(document.getElementById(id))<0)id=secs[0].id;
    secs.forEach(function(s){s.hidden=s.id!==id});
    links.forEach(function(a){var on=a.getAttribute('href')==='#'+id;if(on)a.setAttribute('aria-current','true');else a.removeAttribute('aria-current')})}
  nav.addEventListener('click',function(e){var a=e.target.closest&&e.target.closest('a[href^="#"]');if(!a)return;e.preventDefault();var id=a.getAttribute('href').slice(1);show(id);if(history.replaceState)history.replaceState(null,'','#'+id)});
  window.addEventListener('hashchange',function(){show(location.hash.slice(1))});
  show(location.hash.slice(1));
})();
