/* Shared header behaviour for pages that do not load app.js (/study/, December 10, 2026): dark-mode toggle, phone menu, the
   Search button, Escape and click-to-close for the section lists, and the group underline for the page's own section.
   app.js does the same on every other page; keep the two in step. Events go through BCAnalytics only (theme_toggle). */
(function(){
  var $=function(s){return document.querySelector(s)},TB=$('.topbar');if(!TB)return;
  var menu=$('#mainnav'),mb=$('#menuBtn'),sb=$('#searchBtn'),tb=$('#themeBtn'),q=$('#q');
  function menuSet(open){if(!menu||!mb)return;menu.classList.toggle('open',open);mb.setAttribute('aria-expanded',String(open));mb.setAttribute('aria-label',open?'Close menu':'Open menu')}
  function searchSet(open){if(!sb)return;TB.classList.toggle('search-open',open);sb.setAttribute('aria-expanded',String(open));sb.setAttribute('aria-label',open?'Close search':'Search');if(open&&q)q.focus()}
  if(tb)tb.addEventListener('click',function(){var t=document.documentElement.dataset.theme==='dark'?'light':'dark';document.documentElement.dataset.theme=t;try{localStorage.setItem('hub-theme',t)}catch(e){}try{window.BCAnalytics&&window.BCAnalytics.track('theme_toggle',{theme:t})}catch(e){}});
  if(mb)mb.addEventListener('click',function(){menuSet(!menu.classList.contains('open'))});
  if(sb)sb.addEventListener('click',function(){searchSet(!TB.classList.contains('search-open'))});
  document.addEventListener('keydown',function(e){
    if(e.key==='Escape'){if(menu&&menu.classList.contains('open')){menuSet(false);mb.focus();return}
      var g=e.target.closest&&e.target.closest('.nav-g');if(g){g.classList.add('nav-shut');var l=g.querySelector('.nav-gl');if(l&&l!==e.target)l.focus()}}
    if(e.key==='/'&&!/input|textarea|select/i.test(document.activeElement.tagName)&&q){e.preventDefault();q.focus()}});
  document.addEventListener('focusout',function(e){var g=e.target.closest&&e.target.closest('.nav-g');if(g&&!g.contains(e.relatedTarget))g.classList.remove('nav-shut')});
  Array.prototype.forEach.call(document.querySelectorAll('.nav-g'),function(g){g.addEventListener('mouseleave',function(){g.classList.remove('nav-shut')})});
  document.addEventListener('click',function(e){var a=e.target.closest&&e.target.closest('.nav-sub a'),g=a&&a.closest('.nav-g');if(g)g.classList.add('nav-shut')});
  var k=window.BC_BOOT;if(k)Array.prototype.forEach.call(document.querySelectorAll('.nav-gl[data-nav]'),function(a){if((' '+a.getAttribute('data-nav')+' ').indexOf(' '+k+' ')>=0)a.classList.add('on')});
})();
