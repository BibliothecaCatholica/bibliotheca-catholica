/* Saints & Hagiography (phase 1). Data: data/saints.js (window.SAINTS_DATA), built by tools/build_saints.py
   from data/saints.json and lazy-loaded on first use. Pure helpers live in BCSaints.core (tested in
   tests/saints.test.js). Rights: CatholicSaints.Info is link-only and appears only where the data has a
   mapped tier-1 link, after New Advent and Vatican News. Vatican News day lists are labelled as such,
   never as the General Roman Calendar. See AGENTS.md and docs/SAINTS.md. */
(function(root){
  'use strict';
  var VER='4ab5ac545c';
  var MONTHS=['January','February','March','April','May','June','July','August','September','October','November','December'];
  var HON={saint:1,st:1,sts:1,saints:1,blessed:1,bl:1,bd:1,pope:1,the:1};
  /* Same normalization as tools/build_saints.py key(): NFKD, strip diacritics, lowercase, drop apostrophes,
     collapse other punctuation and spaces, drop leading honorifics. Exact keys only: no fuzzy matching. */
  function key(s){s=String(s==null?'':s).normalize('NFKD').replace(/[\u0300-\u036f]/g,'').toLowerCase().replace(/[’'`]/g,'').replace(/[^a-z0-9]+/g,' ').trim();
    var w=s?s.split(' '):[];while(w.length>1&&HON[w[0]])w.shift();return w.join(' ')}
  /* Pray audit (2026-11-30): the order and A–Z letter of a name. Same as key(), and a leading "Mother" is dropped too
     (Mother Teresa of Calcutta files under T, as her initial already does); key() itself is unchanged, so alias keys stay as built.
     Mirrored by s_sort() in tools/build_static.py. */
  function sortKey(n){var w=key(n).split(' ');while(w.length>1&&w[0]==='mother')w.shift();return w.join(' ')}
  function byName(a,b){return sortKey(a.name).localeCompare(sortKey(b.name))||a.name.localeCompare(b.name)}
  function lookup(D,q){var k=key(q);if(!k||!D)return null;if(D.aliases[k])return {id:D.aliases[k],key:k};if(D.collisions[k])return {collision:D.collisions[k].slice(),key:k};return null}
  function esc(s){return String(s==null?'':s).replace(/[&<>"']/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]})}
  function fmtDate(md){var m=/^(\d\d)-(\d\d)$/.exec(md||'');return m?(+m[2])+' '+MONTHS[+m[1]-1]:''}
  function mdOf(d){d=d||new Date();return ('0'+(d.getMonth()+1)).slice(-2)+'-'+('0'+d.getDate()).slice(-2)}
  function onDay(D,md){var vn=[],other=[];D.saints.forEach(function(s){var f=s.feasts||{};
      if((f.vatican_news||[]).some(function(v){return v.date===md}))vn.push(s);
      else if(((f.other_wikidata||{}).dates||[]).indexOf(md)>=0)other.push(s)});
    return {vn:vn.sort(byName),other:other.sort(byName)}}
  function href(s){return s.tier===1&&s.author_id&&!s.art?'#/author/'+s.author_id:'#/saints/'+s.id}
  function statusLabel(s){var v=(s.status||{}).value;return v==='archangel'?'Archangel':v==='saint'?'Saint':v==='blessed'?'Blessed':v==='venerable'?'Venerable':'Status not recorded'}
  function years(s){if(s.years_hidden)return '';if(s.years_display)return s.years_display;var f=function(y){return y<0?(-y)+' BC':String(y)};var b=s.born&&s.born.year||null,d=s.died&&s.died.year||null;
    if(b!=null&&d!=null)return (d<1000?'c. ':'')+f(b)+' – '+f(d);if(d!=null)return 'd. '+(d<1000?'c. ':'')+f(d);if(b!=null)return 'b. '+f(b);return ''}
  var FLAGL={'tradition':'Tradition and legend','tradition-with-historical-core':'Historical core, later legend','angel':'Archangel'};
  /* the flag's label, or '' when it only repeats the status (Michael: status Archangel, flag "angel"), so a row never reads "Archangel Archangel" */
  function flagLabel(s){var f=(s.historicity||{}).flag;if(!f)return '';var l=FLAGL[f]||f;return l===statusLabel(s)?'':l}
  /* Full-year calendar (facts only; docs/SAINTS-CALENDAR.md). D.cal = {n:{MM-DD:count},total} (one merged list per day)
     from tools/build_saints.py when data/saints-days.json exists. No source links per entry. Day pages are static (/saints/calendar/<MM-DD>/), so day links use real paths.
     No analytics event: these are plain links. */
  function calCount(D,md){return D&&D.cal&&D.cal.n?(D.cal.n[md]||0):0}
  function dayHref(D,md){return D&&D.cal?'/saints/calendar/'+md+'/':'#/saints/calendar/'+md}
  function calLine(D,md){var n=calCount(D,md);return n?'<a href="'+dayHref(D,md)+'">'+(n>1?n+' saints, blessed, and feasts':'1 saint')+' kept on '+esc(fmtDate(md))+'</a>':''}
  var core={readerHref:readerHref,key:key,sortKey:sortKey,byName:byName,flagLabel:flagLabel,lookup:lookup,fmtDate:fmtDate,mdOf:mdOf,onDay:onDay,href:href,statusLabel:statusLabel,years:years,FLAGL:FLAGL,calCount:calCount,dayHref:dayHref,calLine:calLine};

  /* ---------- browser ---------- */
  var D=null,WAIT=[],LOADING=false;
  function load(cb){if(D){cb&&cb(D);return}if(cb)WAIT.push(cb);if(LOADING)return;LOADING=true;
    function done(){D=root.SAINTS_DATA||null;if(D){D.byId={};D.saints.forEach(function(s){D.byId[s.id]=s})}WAIT.splice(0).forEach(function(f){try{f(D)}catch(e){console.warn(e)}})}
    if(root.SAINTS_DATA){setTimeout(done,0);return}var sc=document.createElement('script');sc.src='data/saints.js?v='+VER;sc.onload=done;sc.onerror=done;document.head.appendChild(sc)}
  function ext(u,l,cls){return '<a class="'+(cls||'chip')+'" href="'+esc(u)+'" target="_blank" rel="noopener">'+esc(l)+'</a>'}
  function lib(){return (root.LIBRARY_DATA||{works:[]}).works}
  function work(id){return lib().find(function(w){return w.id===id})||null}
  function hosted(w){return w&&w.editions.find(function(e){return e.text})}
  function lv(id){return ((root.LIBRIVOX||{}).work||{})[id]||[]}
  function track(name,params){try{if(root.BCAnalytics&&typeof root.BCAnalytics.track==='function')root.BCAnalytics.track(name,params)}catch(e){}}
  function flagBadge(s){var l=flagLabel(s);return l?'<span class="saint-flag f-'+esc(s.historicity.flag)+'">'+esc(l)+'</span>':''}
  function statusChip(s){var v=(s.status||{}).value;return '<span class="saint-status s-'+esc(v||'unknown')+'">'+esc(statusLabel(s))+'</span>'}
  function head(eyebrow,h1,lede){return '<div class="page-head"><div class="eyebrow">'+esc(eyebrow)+'</div><h1>'+esc(h1)+'</h1>'+(lede?'<p class="lede">'+lede+'</p>':'')+'</div>'}
  function crumbs(extra){return '<a class="backlink" href="#/saints">Saints &amp; Hagiography</a> <a class="backlink" href="#/timeline/saints">Saints on the timeline</a>'+(extra||'')}
  // Design part 2: a portrait beside each name where the linked author has a self-hosted public-domain one, an initial otherwise.
  function pt(s){return root.BCPortrait?root.BCPortrait(s.tier===1?s.author_id:null,s.name,40):''}
  function srow(s){var f=(s.feasts||{}).vatican_news||[];return '<li class="saint-row">'+pt(s)+'<span class="saint-row-t"><a href="'+href(s)+'"><b>'+esc(s.name)+'</b></a> '+statusChip(s)+flagBadge(s)+
    '<span class="saint-meta">'+esc(years(s))+(f.length?(years(s)?' · ':'')+'Vatican News: '+esc(f.map(function(v){return fmtDate(v.date)}).join(', ')):'')+(s.tier===1?' · Writer in the library':'')+'</span></span></li>'}
  function searchBox(){return '<form class="hero-search saint-search" role="search" data-saint-search><input name="q" placeholder="Find a saint: “Little Flower”, “Aquinas”, “Laurence”…" aria-label="Find a saint by name"><button class="btn">Find</button></form><div class="saint-search-out" aria-live="polite"></div>'}
  function wireSearch(){var f=document.querySelector('[data-saint-search]');if(!f)return;f.addEventListener('submit',function(e){e.preventDefault();var q=f.q.value.trim(),out=document.querySelector('.saint-search-out');if(!q)return;var r=lookup(D,q);
      if(r&&r.id){location.hash=href(D.byId[r.id]);return}
      if(r&&r.collision){out.innerHTML='<p class="callout">Several saints are called “'+esc(q)+'”. Did you mean: '+r.collision.map(function(i){var s=D.byId[i];return '<a href="'+href(s)+'">'+esc(s.name)+'</a>'}).join(', ')+'?</p>';return}
      location.hash='#/search/'+encodeURIComponent(q)})}
  /* Static and dateless (P0 pattern, tools/site_copy.py SAINTS_TODAY is its twin on the static page): never stale in the HTML. */
  var SAINTS_TODAY='<p class="home-today" id="saints-today"><span class="k">Today</span> <a href="/saints/calendar/">Today in the saints calendar</a> · <a href="/prayers/">Today’s readings and prayers</a></p>';
  var VN_NOTE='Vatican News “Saint of the day” lists also include saints of the Roman Martyrology who are not in the General Roman Calendar, so these dates are shown as Vatican News lists them, not as the official calendar.';

  /* Prayer cards (tools/prayer_cards.py is the static twin): the card block on a saint's page, drawn from D.cards. */
  var PC_LINE='<p class="home-today pc-landing"><span class="k">Pray</span> <a href="/prayer-cards/">Pray with the saints: free printable prayer cards</a></p>';
  function cardBlock(s,ht){var cs=(D.cards||{})[s.id];if(!cs||!cs.length)return '';var h=ht||'h2';
    return '<section class="pc-block" aria-label="Prayer cards"><'+h+'>Pray with '+esc(cs[0].name)+'</'+h+'>'+cs.map(function(c){var L=c.lines;
      return '<div class="pc-block-row"><div class="pc-face pc-front"><img src="/assets/prayer-cards/'+esc(c.id)+'.webp" width="900" height="1260" alt="'+esc(c.alt)+'" decoding="async" loading="lazy"><span class="pc-cap">'+esc(c.caption||('SAINT '+c.name.toUpperCase()))+'</span></div>'+
      '<div class="pc-block-text"><p class="pc-kind">'+esc(c.kind)+'</p>'+(c.long?'<p class="pc-text">'+esc(c.title)+'</p><p class="pc-attr">'+esc(c.attribution)+'</p>':(L.length===1?'<p class="pc-text">\u201c'+esc(L[0])+'\u201d</p>':'<p class="pc-text pc-verse">'+L.map(function(x){return '<span>'+esc(x)+'</span>'}).join('')+'</p>'))+'<p class="pc-source">'+esc(c.source)+'</p><p><a href="/prayer-cards/#'+esc(c.id)+'">'+(c.long?'Read the prayer and print the card':'See and print the card')+'</a></p></div></div>'}).join('')+'</section>'}
  function landing(render){var md=mdOf(),t=onDay(D,md),n={1:0,2:0,3:0};D.saints.forEach(function(s){n[s.tier]++});
    var h=(root.withPageArt||function(k,x){return x})('saints',head('Sancti · the saints','Saints & Hagiography','A small, sourced guide to '+D.saints.length+' saints: the writers already in the library, the saints people look up most, and a few famous figures of legend. Every fact links to its source, and the old lives of the saints are on the hagiography shelf.'))+searchBox();
    // Design part 2 fix: today is one plain line, or a short list with portraits; the Vatican News caveat lives on the calendar page.
    // Pray audit (2026-11-30): the Today line is the home page's (SAINTS_TODAY, dateless until BCTodayLine in app.js fills in the
    // reader's date and that day's celebration from data/study/calendar.json); the Vatican News list follows it.
    h+='<section class="saint-today" aria-labelledby="saint-today-h"><h2 id="saint-today-h" class="sr-only">Today</h2>'+SAINTS_TODAY+PC_LINE+(t.vn.length?'<p class="saint-today-l">Saints in this guide today, as listed by Vatican News:</p><ul class="saint-list">'+t.vn.map(srow).join('')+'</ul>':'<p class="saint-today-l">No saint in this guide is listed by Vatican News today.'+(calCount(D,md)?' '+calLine(D,md):' <a href="'+dayHref(D,md)+'">This day in the calendar</a>')+'</p>')+(t.vn.length&&calCount(D,md)?'<p class="saint-today-l">'+calLine(D,md)+'</p>':'')+'</section>';
    var tiles=[['#/timeline/saints','T','Historical timeline','Follow saints through the centuries and open their writings, biographies, and sources.',''],
      ['#/saints/calendar','◷','Calendar','The year day by day, with the date each saint is listed by Vatican News, and other calendars labelled.',''],
      ['#/saints/az','A','A–Z','Every saint in the guide by name, with other names and spellings.',D.saints.length],
      ['#/saints/patrons','P','Patron saints','Who is patron of what: trades, places, and causes, each linked to the saint and the page that names it.',D.saints.filter(function(x){return x.pf&&x.pf.patron&&x.pf.patron.length}).length],
      ['#/saints/writers','✎','Writers who are saints','Saints, blesseds, and venerables whose own books are in the library.',n[1]],
      ['#/saints/books','❦','The hagiography shelf','Butler, Baring-Gould, the Golden Legend, the Roman Martyrology (1897), and more, all public domain.',D.shelf.length],
      ['#/saints/legend','?','Saints of legend','Saints whose stories come mostly from tradition, and what that does and does not mean.',n[3]],
      ['#/saints/about','i','Sources & method','Where every date and status comes from, calendars explained, and our rights rules.','']];
    /* Polish pass 7 (December 10, 2026): one line of ways in (no captions) and four saints to begin with; the full list is A to Z. */
    h+='<p class="saint-ways-row" aria-label="Ways into the saints">'+tiles.map(function(x){return '<a href="'+x[0]+'">'+esc(x[2])+'</a>'}).join(' · ')+'</p>';
    /* Polish pass 8: the saints with large public-domain portraits (assets/home-portraits, 600 px or more) are the featured gallery. */
    var begin=['augustine-of-hippo','thomas-aquinas','teresa-of-avila','john-henry-newman','bede-the-venerable','catherine-of-siena'].map(function(i){return D.byId[i]}).filter(Boolean);
    h+='<h2 class="saint-ways-h">Begin with</h2><ul class="saint-gallery">'+begin.map(function(s){return '<li><a class="sg-arch" href="'+href(s)+'" aria-hidden="true" tabindex="-1"><img src="/assets/home-portraits/'+s.id+'.webp" width="600" height="840" loading="lazy" decoding="async" alt=""></a><p class="sg-n"><a href="'+href(s)+'">'+esc(s.name)+'</a></p><p class="sg-d">'+esc(years(s))+'</p></li>'}).join('')+'</ul><p class="saint-all"><a href="#/saints/az">All '+D.saints.length+' saints, A to Z</a></p>';
    h+=(root.SITE_COPY&&root.SITE_COPY.studyAsks&&root.SITE_COPY.studyAsks.saints)||'';
    render(h,'saints');wireSearch();if(root.BCTodayLine)root.BCTodayLine(document.getElementById('saints-today'))}
  /* Patron index: every patronage line on a saint page (from the saints calendar facts), grouped A to Z by what it is for. */
  function patrons(render,letter){var M={};D.saints.forEach(function(s){((s.pf||{}).patron||[]).forEach(function(t){var k=t.toLowerCase();(M[k]=M[k]||{t:t,s:[]}).s.push(s)})});
    var key2=function(t){return t.toLowerCase().replace(/^(against|for|of)\s+/,'')},items=Object.keys(M).map(function(k){return M[k]}).sort(function(a,b){return key2(a.t).localeCompare(key2(b.t))||a.t.localeCompare(b.t)});
    var L={};items.forEach(function(it){var c=key2(it.t).charAt(0).toUpperCase();(L[c]=L[c]||[]).push(it)});var ks=Object.keys(L).sort();letter=(letter||'').toUpperCase();
    var shown=letter&&L[letter]?[letter]:ks;
    var h=crumbs()+head('Sancti · Patrons','Patron saints',items.length+' patronages across '+D.saints.filter(function(x){return x.pf&&x.pf.patron&&x.pf.patron.length}).length+' saints, as listed on each saint page with its source. A patronage is a tradition of devotion, not a doctrine.')+
      '<nav class="az-bar" aria-label="Letters"><a href="#/saints/patrons"'+(!letter?' aria-current="true"':'')+'>All</a>'+ks.map(function(k){return '<a href="#/saints/patrons/'+k+'"'+(k===letter?' aria-current="true"':'')+'>'+k+'</a>'}).join('')+'</nav>'+
      shown.map(function(k){return '<section class="pat-grp"><h2>'+k+'</h2><dl class="pat-list">'+L[k].map(function(it){return '<div><dt>'+esc(it.t)+'</dt><dd>'+it.s.sort(byName).map(function(x){return '<a href="'+href(x)+'">'+esc(x.name)+'</a>'}).join(', ')+'</dd></div>'}).join('')+'</dl></section>'}).join('');
    render(h,'saints');document.title='Patron saints · Saints · Bibliotheca Catholica'}
  function az(render,letter){var L={};D.saints.forEach(function(s){var c=sortKey(s.name).charAt(0).toUpperCase();(L[c]=L[c]||[]).push(s)});var ks=Object.keys(L).sort();letter=(letter||'').toUpperCase();
    var list=(letter&&L[letter]?L[letter]:D.saints).slice().sort(byName);
    var h=crumbs()+head('Sancti · A–Z','Saints A–Z',D.saints.length+' saints, blesseds, venerables, and one archangel. Writers link to their author pages.')+
      '<nav class="az-bar" aria-label="Letters"><a href="#/saints/az"'+(!letter?' aria-current="true"':'')+'>All</a>'+ks.map(function(k){return '<a href="#/saints/az/'+k+'"'+(k===letter?' aria-current="true"':'')+'>'+k+'</a>'}).join('')+'</nav>'+
      '<ul class="saint-list">'+list.map(function(s){var al=s.aliases.filter(function(a){return key(a)!==key(s.name)}).slice(0,4);return srow(s).replace('</li>',al.length?'<span class="saint-aka">Also: '+esc(al.join(' · '))+'</span></li>':'</li>')}).join('')+'</ul>';
    render(h,'saints');document.title='Saints A–Z · Bibliotheca Catholica'}
  function calendar(render){var c={};D.saints.forEach(function(s){(s.feasts.vatican_news||[]).forEach(function(v){c[v.date]=(c[v.date]||0)+1})});var today=mdOf();
    var h='<nav class="crumbs small" aria-label="Breadcrumb"><a href="/">Bibliotheca Catholica</a> › <a href="/saints/">Saints &amp; Hagiography</a> › <span aria-current="page">Calendar</span></nav>'+(root.withPageArt||function(k,x){return x})('saints-calendar',head('Sancti · the calendar','Saints’ calendar',D.cal?'Every day of the year opens one list of the saints, blessed, and feasts kept on it, with short facts and a note wherever calendars disagree. Shaded days have a saint from our guide listed by Vatican News. '+esc(VN_NOTE):'Days on which Vatican News lists a saint from our guide. '+esc(VN_NOTE)));
    // Pray audit (2026-11-30): Jump to today (the reader's own date, an outlined secondary button) and a key for the two day marks.
    h+='<p class="cal-jump"><a class="btn ghost" href="'+dayHref(D,today)+'">Jump to today, '+esc(fmtDate(today))+'</a></p>';
    h+='<p class="cal-legend small"><span class="cal-key"><span class="cal-d has" aria-hidden="true">8</span> A saint from our guide is listed by Vatican News</span> <span class="cal-key"><span class="cal-d today" aria-hidden="true">8</span> Today</span></p>';
    h+=(root.SITE_COPY&&root.SITE_COPY.saintsCalAffiliate)||'';
    h+='<div class="cal-grid">'+MONTHS.map(function(m,i){var mm=('0'+(i+1)).slice(-2),n=new Date(2024,i+1,0).getDate(),cells='';for(var d=1;d<=n;d++){var md=mm+'-'+('0'+d).slice(-2);var k=calCount(D,md);cells+='<a class="cal-d'+(c[md]?' has':'')+(md===today?' today':'')+'" href="'+dayHref(D,md)+'"'+(md===today?' aria-current="date"':'')+' aria-label="'+d+' '+m+(md===today?', today':'')+(c[md]?': '+c[md]+' saint'+(c[md]>1?'s':'')+' in our guide':'')+(k?(c[md]?';':':')+' '+k+' in the calendar':'')+'">'+d+'</a>'}
      return '<section class="cal-m"><h2>'+m+'</h2><div class="cal-days">'+cells+'</div></section>'}).join('')+'</div>';
    render(h,'prayers');document.title='Saints’ calendar · Bibliotheca Catholica'}
  function day(render,md){if(!/^(0[1-9]|1[0-2])-(0[1-9]|[12]\d|3[01])$/.test(md)){location.replace('#/saints/calendar');return}
    if(D.cal&&!(root.BC_BOOT==='saints/calendar/'+md&&!location.hash)){location.replace(dayHref(D,md));return}var t=onDay(D,md),m=+md.slice(0,2),dd=+md.slice(3);
    var h=crumbs(' · <a class="backlink" href="#/saints/calendar">Calendar</a>')+head('Sancti · '+MONTHS[m-1],fmtDate(md),'');
    h+='<section><h2>Listed by Vatican News</h2>'+(t.vn.length?'<ul class="saint-list">'+t.vn.map(function(s){var v=s.feasts.vatican_news.filter(function(x){return x.date===md})[0];return srow(s).replace('</li>','<span class="saint-src">“'+esc(v.title_on_source)+'” · <a href="'+esc(v.source_url)+'" target="_blank" rel="noopener">Vatican News</a></span></li>')}).join('')+'</ul>':'<p class="muted">No saint in our guide is listed by Vatican News for this day. <a href="https://www.vaticannews.va/en/saints/'+md.replace('-','/')+'.html" target="_blank" rel="noopener">See Vatican News for '+esc(fmtDate(md))+'</a></p>')+'<p class="small muted">'+esc(VN_NOTE)+'</p></section>';
    var grcS=D.saints.filter(function(s){var g=(s.feasts||{}).general_roman_calendar;return g&&g.date===md});
    h+='<section><h2>General Roman Calendar</h2>'+(grcS.length?'<ul class="saint-list">'+grcS.map(function(s){var g=s.feasts.general_roman_calendar;return '<li class="saint-row"><b>'+esc(s.name)+'</b> <span class="saint-meta">'+esc(g.rank)+', “'+esc(g.title)+'”</span></li>'}).join('')+'</ul>':'<p class="muted">Not yet checked against the Roman Missal (2002) for the saints in this guide on this day.</p>')+'</section>';
    if(t.other.length)h+='<section><h2>Other calendars (Wikidata)</h2><p class="small muted">Eastern, local, and older dates recorded in Wikidata. Calendars differ, and these are unverified.</p><ul class="saint-list">'+t.other.map(srow).join('')+'</ul></section>';
    var prev=new Date(2024,m-1,dd-1),next=new Date(2024,m-1,dd+1);h+='<p class="cal-nav"><a href="#/saints/calendar/'+mdOf(prev)+'">'+esc(fmtDate(mdOf(prev)))+'</a><a href="#/saints/calendar/'+mdOf(next)+'">'+esc(fmtDate(mdOf(next)))+'</a></p>';
    render(h,'prayers');document.title=fmtDate(md)+': saints of the day · Bibliotheca Catholica'}
  function writers(render){var L=D.saints.filter(function(s){return s.tier===1}).sort(byName);
    render(crumbs()+head('Sancti · scriptores','Writers who are saints',L.length+' writers in the library who are saints, blesseds, or venerables, or who have a cult without formal status. Each links to the author page, which has a Saint panel with sources.')+'<ul class="saint-list">'+L.map(srow).join('')+'</ul>','saints');document.title='Writers who are saints · Bibliotheca Catholica'}
  function legend(render){var L=D.saints.filter(function(s){return s.historicity}).sort(byName);
    render(crumbs()+head('Sancti · legenda','Saints of legend','Some much-loved saints are known almost entirely from later legend. Being removed from the General Roman Calendar in the 1969 reform (in force from 1970), as Christopher, Barbara, and Valentine were, is not the same as being declared “not a saint”: Christopher and Barbara, for example, remain in the Roman Martyrology. Philomena is the exception here: in 1961 the Holy See removed her from all liturgical calendars.')+
      '<ul class="saint-list">'+L.map(function(s){return srow(s).replace('</li>','<span class="saint-src">'+esc(s.historicity.note)+' <a href="'+esc(s.historicity.source_url)+'" target="_blank" rel="noopener">Source</a></span></li>')}).join('')+'</ul>','saints');document.title='Saints of legend · Bibliotheca Catholica'}
  function bookLink(b){var w=b.work_id&&work(b.work_id),e=hosted(w);return w?(e?'<a class="shelf-read" href="#/read/'+w.id+'/'+e.id+'">Read here</a> <a class="chip" href="#/work/'+w.id+'">About this edition</a>':'<a class="chip" href="#/work/'+w.id+'">In the reading room</a>'):''}
  function shelfCover(b){var w=b.work_id&&work(b.work_id),e=hosted(w);return e?'<a class="shelf-cv" href="#/read/'+w.id+'/'+e.id+'" tabindex="-1" aria-hidden="true"><img class="shelf-cover" src="/assets/covers/'+esc(e.id)+'.webp" width="96" height="144" loading="lazy" decoding="async" alt="" onerror="this.parentNode.className+=\' gone\'"></a>':'<span class="shelf-cv shelf-nocover" aria-hidden="true"></span>'}
  function shelfItem(b){return '<li class="shelf-item">'+shelfCover(b)+'<div class="shelf-main"><div class="shelf-t"><b>'+esc(b.title)+'</b>'+(b.fiction?' <span class="saint-flag f-fiction">Novel</span>':'')+'<span class="saint-meta">'+esc(b.author)+'</span></div>'+
      '<dl class="shelf-dl">'+(b.edition?'<dt>Edition</dt><dd>'+esc(b.edition)+'</dd>':'')+'<dt>Imprint</dt><dd>'+esc(b.imprint)+'</dd><dt>Translator or editor</dt><dd>'+esc(b.translator_editor)+'</dd><dt>Rights</dt><dd>'+esc(b.public_domain)+': '+esc(b.evidence)+' (checked '+esc(b.checked)+')</dd></dl>'+
      '<div class="shelf-a">'+bookLink(b)+ext(b.url,b.source)+'</div></div></li>'}
  function books(render){var h=crumbs()+head('Sancti · bibliotheca','The hagiography shelf','Public-domain lives of the saints, with the edition, imprint, translator, and rights evidence for each. Books hosted in the reading room open here; the rest link to their scans. Baring-Gould was an Anglican priest, and the Golden Legend is a medieval collection of legends: read both with that in mind.');
    D.shelf_groups.forEach(function(g){var L=D.shelf.filter(function(b){return b.group===g[0]});if(!L.length)return;h+='<section class="shelf-g"><h2>'+esc(g[1])+'</h2><ul class="shelf">'+L.map(shelfItem).join('')+'</ul></section>'});
    h+=(window.SITE_COPY||{}).acta||'';
    render(h,'saints');document.title='The hagiography shelf · Bibliotheca Catholica'}
  function about(render){render(crumbs()+head('Sancti · de fontibus','Sources & method','How this guide is built, and what each date and label means.')+
    '<div class="prose saint-about"><h2>Where the facts come from</h2><ul><li><b>Names, other names, and dates of birth and death</b> come from Wikidata (CC0) and are marked “(Wikidata)”.</li><li><b>Status</b> (saint, blessed, or venerable) comes from the title on the Vatican News “Saint of the day” page where there is one, otherwise from Wikidata. Wikidata’s status information is not always reliable, so each status links its source, and some are marked for review. They have not yet been checked against the Dicastery for the Causes of Saints.</li><li><b>Catholic Encyclopedia</b> links go to New Advent’s copy of the 1907–1914 encyclopedia.</li><li><b>CatholicSaints.Info</b> is linked, never copied, and only for writers whose profile was checked by hand. Its own terms forbid copying, so nothing here is taken from it.</li></ul>'+
    '<h2>Three kinds of date</h2><ol><li><b>General Roman Calendar.</b> The Church’s current universal calendar, from the <i>Calendarium Romanum</i> (1969) as revised for the Roman Missal (2002) and later decrees. This guide has not yet checked its dates against the Missal, so no official rank or date is shown.</li><li><b>Vatican News “Saint of the day”.</b> A Holy See news outlet’s daily list. It is good evidence for a saint’s day, but it also lists saints who are only in the Roman Martyrology, so it is labelled separately.</li><li><b>Other calendars (Wikidata).</b> Eastern, local, and older dates. Calendars differ, and these are unverified.</li></ol>'+
    '<p>The <a href="https://archive.org/details/romanmartyrology00cath" target="_blank" rel="noopener">Roman Martyrology (1897 English edition)</a> is a historical witness, not today’s calendar.</p>'+
    '<h2>Legend and history</h2><p>Some saints are known mainly from later legend. We flag them, cite the source of the flag, and explain it. Removal from the General Roman Calendar is not the same as being declared “not a saint”.</p>'+
    '<h2>Corrections</h2><p>Corrections are welcome: <a href="mailto:micahwatson@bibliothecacatholica.com?subject=Saints%20correction">tell us ✉</a>.</p><ul><li><b>24 December 2026, Agatha of Sicily.</b> Her page showed a beatification in 1994. That date belongs to Blessed Elisabetta Canori Mora, whose calendar entry had been linked to Agatha by mistake. The link is removed and the entry now holds only Elisabetta’s own dates.</li><li><b>24 December 2026, Bede.</b> The page said he was canonized in 1899. In that year Leo XIII decreed his feast and the title of Doctor of the Church, which the page still shows.</li></ul></div>','saints');document.title='Saints: sources and method · Bibliotheca Catholica'}
  var MONTH_VOLS=[['butler-lives-january-march',[1,2,3]],['butler-lives-july',[7]],['baring-gould-lives-january',[1]],['baring-gould-lives-february',[2]],['baring-gould-lives-march',[3]]];
  function livesBlock(s,ht){var h=ht||'h3',out=[];(s.lives_about||[]).forEach(function(bid){var b=D.shelf.find(function(x){return x.id===bid});if(!b)return;var w=b.work_id&&work(b.work_id),e=hosted(w);
      out.push('<li>'+(e?'<a href="#/read/'+w.id+'/'+e.id+'">'+esc(b.title)+'</a> <span class="k read">Read here</span>':'<a href="'+esc(b.url)+'" target="_blank" rel="noopener">'+esc(b.title)+'</a>')+' <span class="muted">'+esc(b.author)+', '+esc(b.imprint_date)+'</span></li>')});
    var seen={};(s.lives_about||[]).forEach(function(bid){var b=D.shelf.find(function(x){return x.id===bid});if(b&&b.work_id)seen[b.work_id]=1});(s.reading_room_works||[]).forEach(function(id){seen[id]=1});
    (s.works_about||[]).forEach(function(id){var w=work(id);if(!w||seen[id])return;seen[id]=1;var e=hosted(w);
      out.push('<li><a href="'+(e?'#/read/'+w.id+'/'+e.id:'#/work/'+w.id)+'">'+esc(w.title)+'</a>'+(e?' <span class="k read">Read here</span>':'')+((D.novels||[]).indexOf(id)>=0?' <span class="saint-flag f-fiction">Novel</span>':'')+' <span class="muted">'+esc(w.author)+'</span></li>')});
    var months={};((s.feasts||{}).vatican_news||[]).forEach(function(v){months[+v.date.slice(0,2)]=v.date});
    MONTH_VOLS.forEach(function(x){var w=work(x[0]),e=hosted(w);if(!e)return;var md=x[1].map(function(m){return months[m]}).filter(Boolean)[0];if(!md)return;
      out.push('<li><a href="#/read/'+w.id+'/'+e.id+'">'+esc(w.title)+'</a> <span class="muted">look near '+esc(fmtDate(md))+'; these volumes follow the older calendar, so the day may differ</span></li>')});
    return out.length?'<'+h+'>Read about this saint</'+h+'><ul class="linklist saint-lives">'+out.join('')+'</ul>':''}
  /* A writer-saint's writings that sit in a shared volume (the Apostolic Fathers), so the author page's own list does not carry them. */
  function sharedBlock(s){var W=(s.reading_room_works||[]).map(work).filter(function(w){return w&&w.authorId!==s.author_id});if(!W.length)return '';
    return '<h2>Writings in shared volumes</h2><ul class="linklist saint-lives">'+W.map(function(w){var e=hosted(w);return '<li><a href="'+(e?'#/read/'+w.id+'/'+e.id:'#/work/'+w.id)+'">'+esc(w.title)+'</a>'+(e?' <span class="k read">Read here</span>':'')+' <span class="muted">'+esc(w.author)+'</span></li>'}).join('')+'</ul>'}
  function feastBlock(s){var f=s.feasts||{},vn=f.vatican_news||[],ow=(f.other_wikidata||{}).dates||[];
    return (s.note?'<p class="small saint-note">'+esc(s.note)+'</p>':'')+'<dl class="saint-feasts"><dt>Vatican News “Saint of the day”</dt><dd>'+(vn.length?vn.map(function(v){return esc(fmtDate(v.date))+': “'+esc(v.title_on_source)+'” <a href="'+esc(v.source_url)+'" target="_blank" rel="noopener">Vatican News</a>'}).join('<br>'):'<span class="muted">Not found on Vatican News for the candidate dates.</span>')+'</dd>'+
      '<dt>General Roman Calendar</dt><dd>'+((f.general_roman_calendar&&f.general_roman_calendar.date)?(esc(fmtDate(f.general_roman_calendar.date))+': '+esc(f.general_roman_calendar.rank)+', “'+esc(f.general_roman_calendar.title)+'”'):'<span class="muted">Not yet checked against the Roman Missal.</span>')+'</dd>'+
      (ow.length?'<dt>Other calendars (Wikidata)</dt><dd>'+esc(ow.map(fmtDate).join(' · '))+' <a href="'+esc(f.other_wikidata.source_url)+'" target="_blank" rel="noopener">Wikidata</a> <span class="small muted">calendars differ; unverified</span></dd>':'')+'</dl>'}
  function statusLine(s){var st=s.status||{},vn=/vaticannews/.test(st.source_url||''),wd=/wikidata\.org/.test(st.source_url||'');
    var src=vn?'From the title on <a href="'+esc(st.source_url)+'" target="_blank" rel="noopener">Vatican News</a>':'From <a href="'+esc(st.source_url)+'" target="_blank" rel="noopener">'+esc(wd?'Wikidata':(st.source_label||'a cited source'))+'</a>; not yet checked against the Dicastery for the Causes of Saints';
    return '<p class="saint-statusline">'+statusChip(s)+' <span class="small muted">'+(st.value==='archangel'?'An archangel, not a human saint. ':'')+src+'.'+(st.note?' '+esc(st.note):'')+(st.review?' Under review: '+esc(st.review):'')+'</span></p>'}
  function histBox(s){var h=s.historicity;if(!h)return '';var gen=h.flag==='angel'?'':' Being removed from the General Roman Calendar is not the same as being declared “not a saint”.';
    return '<aside class="saint-hist" role="note"><b>'+esc(FLAGL[h.flag]||h.flag)+'.</b> '+esc(h.note)+gen+' <a href="'+esc(h.source_url)+'" target="_blank" rel="noopener">Source</a> · <a href="#/saints/legend">About saints of legend</a></aside>'}
  function linkChips(s){var L=[];if(s.catholic_encyclopedia)L.push(ext(s.catholic_encyclopedia.url,'Catholic Encyclopedia (New Advent)'));
    var vn=((s.feasts||{}).vatican_news||[])[0];if(vn)L.push(ext(vn.source_url,'Vatican News'));
    if(s.catholicsaints&&s.catholicsaints.url){L.push(ext(s.catholicsaints.url,'CatholicSaints.Info'));if(s.catholicsaints.wayback_url)L.push(ext(s.catholicsaints.wayback_url,'CatholicSaints.Info (archived copy)'))}
    if(s.wikipedia)L.push(ext(s.wikipedia,'Wikipedia'));L.push(ext(s.wikidata,'Wikidata '+s.qid));return '<div class="au-key saint-links">'+L.join('')+'</div>'}
  function worksBlock(s){var W=(s.reading_room_works||[]).map(work).filter(Boolean);if(!W.length)return '';
    return '<h3>Read and listen</h3><ul class="linklist">'+W.map(function(w){var e=hosted(w),a=lv(w.id);return '<li><a href="'+(e?'#/read/'+w.id+'/'+e.id:'#/work/'+w.id)+'">'+esc(w.title)+'</a> <span class="k read">Read here</span>'+(a.length?' <a class="k listen" href="'+esc(a[0].url)+'" target="_blank" rel="noopener">Listen on LibriVox</a>':'')+'</li>'}).join('')+'</ul>'}
  /* Profile additions (docs/SAINTS.md, "Profile additions"): patronage and a short facts line from the facts-only calendar (s.pf),
     and one line in the saint's own words (s.words), copied exactly from a hosted text and linked to its paragraph in the reader.
     Both are built by tools/build_saints.py; nothing here is written by hand into a page. */
  function readerHref(w){return '#/read/'+w.work+'/'+w.edition+'/'+Math.floor(w.block/35)+'/'+w.block}
  function factsBlock(s){var p=s.pf;if(!p)return '';var bits=[];
    [['born','Born'],['died','Died'],['beatified','Beatified'],['canonized','Canonized']].forEach(function(k){if(p[k[0]])bits.push('<span><b>'+k[1]+'</b> '+esc(p[k[0]])+'</span>')});
    if(s.doctor)bits.push(s.doctor.year?'<span><b>Doctor of the Church</b> '+esc(s.doctor.year+', '+s.doctor.pope)+'</span>':'<span><b>Title</b> Doctor of the Church</span>');
    if(!bits.length&&!(p.patron&&p.patron.length))return '';
    return '<div class="saint-facts-line">'+(bits.length?'<p class="saint-factline">'+bits.join(' · ')+'</p>':'')+
      (p.patron&&p.patron.length?'<p class="saint-patron"><b>Patronage</b> '+esc(p.patron.join(', '))+'</p>':'')+
      (p.disagree?'<p class="small muted saint-disagree">'+esc(p.disagree)+'</p>':'')+
      '<p class="small muted">Facts from the calendar credited on the <a href="/resources/">Resources</a> page.</p></div>'}
  /* A life in our own words (data/saints-bio.json): shown only once a separate reader has checked each sentence against its sources. */
  var BIO_SRC={ce:'Catholic Encyclopedia (1913)',wd:'Wikidata',cal:'the saints calendar',hosted:'a hosted text in our library',vat:'the Holy See (vatican.va)'};
  function bioBlock(s,ht){var b=s.bio;if(!b)return '';var h=ht||'h2',seen={},hs=(b.hosted||[]).map(function(r){var ed=r.split(':')[1],w=lib().find(function(x){return(x.editions||[]).some(function(e){return e.id===ed})});if(!w||seen[w.id])return '';seen[w.id]=1;return '<a href="#/read/'+w.id+'/'+ed+'"><i>'+esc(w.title)+'</i></a>'+(w.author?', by '+esc(w.author):'')}).filter(Boolean),
      names=b.src.filter(function(k){return k!=='hosted'||!hs.length}).map(function(k){return esc(BIO_SRC[k]||k)}).concat(hs).join(', ');
    return '<section class="v2-bio"><'+h+'>Life in brief</'+h+'><p class="v2-life">'+esc(b.text)+'</p><small class="cr">Written by Bibliotheca Catholica from '+names+'.'+(b.ce?' <a href="'+esc(b.ce)+'" target="_blank" rel="noopener">Read the full Catholic Encyclopedia entry</a>.':'')+((b.vat||[]).length?' Vatican pages: '+b.vat.map(function(u,i){return '<a href="'+esc(u)+'" target="_blank" rel="noopener">'+(i+1)+'</a>'}).join(', ')+'.':'')+'</small></section>'}
  /* Emblems in art: one passage of Jameson's Sacred and Legendary Art (data/saints-emblems.json), verbatim, with the printing. */
  function emblemBlock(s){var e=s.emblem;if(!e)return '';return '<section class="v2-emblem"><h2>In art</h2><p class="v2-life">'+esc(e.text)+'</p><small class="cr">'+esc(e.by)+', <i>Sacred and Legendary Art</i> ('+esc(e.printing.replace(/^Jameson, Sacred and Legendary Art, /,''))+'). <a href="'+readerHref(e)+'">Read it in the book</a></small></section>'}
  function wordsBlock(s){var w=s.words;if(!w)return '';var wk=work(w.work);if(!wk)return '';
    var e=wk.editions.find(function(x){return x.id===w.edition}),tr=e&&(e.contributors||[]).filter(function(c){return c.role==='translator'}).map(function(c){return c.name.split(',')[0]}).slice(0,2).join(' and ');
    return '<section class="saint-words" aria-label="In their own words"><h2>'+(/^Words attributed/.test(w.by||'')?'In her words, as Augustine records them':'In their own words')+'</h2><blockquote><p>“'+esc(w.quote)+'”</p><footer><cite>'+esc(wk.title)+'</cite>'+(tr?', translated by '+esc(tr):'')+' · <a href="'+readerHref(w)+'">Read it in the text</a></footer></blockquote></section>'}
  function opened(s){track('saint_open',{saint_id:s.id,saint_tier:s.tier})}
  function profile(render,id){var s=D.byId[id];if(!s){render('<div class="empty"><h2>Saint not found</h2><p><a href="#/saints/az">Browse saints A–Z</a></p></div>','saints');return}
    if(s.art){render(pageV2(s)+(s.tier===1&&s.author_id?'<p class="v2-more"><a href="#/author/'+esc(s.author_id)+'">'+esc(s.name)+' as an author: all writings and commentary</a></p>':''),'saints');document.title=s.name+' · Saints · Bibliotheca Catholica';opened(s);return}
    if(s.tier===1&&s.author_id){location.replace('#/author/'+s.author_id);return}
    var h=crumbs()+'<div class="page-head has-art plain-band"><div class="eyebrow">'+esc(statusLabel(s))+(years(s)?' · '+esc(years(s))+' <span class="small">('+esc(s.years_source||'Wikidata')+')</span>':'')+'</div><h1>'+esc(s.name)+'</h1></div><article class="saint-page"><header class="au-head">'+flagBadge(s)+statusLine(s)+histBox(s)+factsBlock(s)+'</header>'+bioBlock(s)+wordsBlock(s)+linkChips(s)+
      '<section class="panel"><h2>Feast days</h2>'+feastBlock(s)+'<p class="small muted">'+esc(VN_NOTE)+' <a href="#/saints/about">How dates are labelled</a></p></section>'+
      cardBlock(s)+(worksBlock(s)||livesBlock(s)?'<section class="panel">'+worksBlock(s)+livesBlock(s)+'</section>':'')+
      (s.aliases.length?'<p class="small muted saint-aka">Also known as: '+esc(s.aliases.join(' · '))+' (<a href="'+esc(s.aliases_source||s.wikidata)+'" target="_blank" rel="noopener">Wikidata</a>)</p>':'')+'</article>';
    render(h,'saints');document.title=s.name+' · Saints · Bibliotheca Catholica';opened(s)}

  /* ---------- Saint page, version 2 (preview at #/saints/preview/<id>; not linked from anywhere until the owner chooses it) ----------
     One template with two looks: the painted hero (a dark single-figure museum painting, data/saints-art.json) and a simple light
     hero for a saint without one. A part with no data is left out, never shown empty. Facts are labelled with where they come from. */
  function srcTag(t){return '<span class="v2-src">'+esc(t)+'</span>'}
  function lifeYears(s){var f=function(y){return y<0?(-y)+' BC':String(y)},b=s.born&&s.born.year,d=s.died&&s.died.year;return b!=null&&d!=null?f(b)+' to '+f(d):d!=null?'died '+f(d):''}
  /* The gold line under the name is read back from the Born and Died rows beside it, so the two can never disagree
     (a test walks every saint). "c." stays wherever the row has it. */
  function rowYear(t){t=String(t||'');var m=/\bc\.\s*(\d{1,4})\b(\s*BC)?/i.exec(t),c=!!m;if(!m)m=/\b(\d{3,4})\b(\s*BC)?/.exec(t);if(!m){m=/\b(\d{1,2})\s*BC\b/.exec(t);if(m)m[2]=' BC'}return m?(c?'c. ':'')+m[1]+(m[2]?' BC':''):''}
  function heroYears(facts){var b='',d='';facts.forEach(function(f){if(f[0]==='Born')b=rowYear(f[1]);if(f[0]==='Died')d=rowYear(f[1])});return b&&d?b+' to '+d:d?'died '+d:b?'born '+b:''}
  function v2Books(s){var out=[],seen={};function add(id,rel){var w=work(id),e=hosted(w);if(!w||!e||seen[id])return;seen[id]=1;out.push({w:w,e:e,rel:rel})}
    (s.reading_room_works||[]).forEach(function(id){add(id,'By '+s.name.split(' ')[0])});
    if(s.tier===1&&s.author_id)lib().forEach(function(w){if(w.authorId===s.author_id)add(w.id,'By '+s.name.split(' ')[0])});
    (s.lives_about||[]).forEach(function(bid){var b=D.shelf.find(function(x){return x.id===bid});if(b&&b.work_id)add(b.work_id,'About')});
    (s.works_about||[]).forEach(function(id){add(id,'About')});return out.slice(0,8)}
  function v2Glance(s){var p=s.pf||{},w=s.wd||{},R=[];function row(k,v,src){if(v&&v.length)R.push('<div><dt>'+k+'</dt><dd>'+v+(src?srcTag(src):'')+'</dd></div>')}
    var names=(s.aliases||[]).filter(function(a){return key(a)!==key(s.name)}).slice(0,8);row('Other names',esc(names.join(', ')),'Wikidata');
    var days=(((s.feasts||{}).vatican_news)||[]).map(function(v){return v.date});(p.days||[]).forEach(function(d){if(days.indexOf(d)<0)days.push(d)});
    row('Feast days',esc(days.sort().map(fmtDate).join(' · ')),'Vatican News, saints calendar');
    row('Cause of death',esc((w.cause_of_death||[]).join(', ')),'Wikidata');
    row('Beatified',esc(p.beatified||''),'Saints calendar');row('Canonized',esc(p.canonized||''),'Saints calendar');
    row('Religious order',esc((w.order||[]).join(', ')),'Wikidata');
    row('Known as',esc((w.occupations||[]).join(', ')),'Wikidata');
    row('Places',esc(((w.work_places||[]).concat(w.residences||[])).filter(function(x,i,a){return a.indexOf(x)===i}).join(', ')),'Wikidata');
    var fam=[['father','Father'],['mother','Mother'],['siblings','Siblings'],['spouse','Spouse'],['children','Children'],['relatives','Relatives']].map(function(k){return w[k[0]]?k[1]+': '+w[k[0]].join(', '):''}).filter(Boolean);
    row('Family',esc(fam.join(' · ')),'Wikidata');
    row('Teachers and pupils',esc([w.teachers?'Teachers: '+w.teachers.join(', '):'',w.pupils?'Companions and pupils: '+w.pupils.join(', '):''].filter(Boolean).join(' · ')),'Wikidata');
    row('Buried',esc((w.burial||[]).join('; ')),'Wikidata');
    var ws=v2Books(s).filter(function(b){return b.rel.indexOf('By')===0});row('Writings in our library',ws.map(function(b){return '<a href="#/read/'+b.w.id+'/'+b.e.id+'">'+esc(b.w.title)+'</a>'}).join(' · '),'Our library');
    return R.length?'<section class="v2-glance"><h2>At a glance</h2><dl>'+R.join('')+'</dl></section>':''}
  function v2Facts(s){var p=s.pf||{};
    var facts=[['Feast',(((s.feasts||{}).vatican_news||[])[0]||{}).date?fmtDate(s.feasts.vatican_news[0].date):((p.days||[])[0]?fmtDate(p.days[0]):'')],['Born',p.born],['Died',p.died],['Canonized',p.canonized],['Beatified',p.beatified],[s.doctor&&s.doctor.year?'Doctor of the Church':'Title',s.doctor?(s.doctor.year?s.doctor.year+', '+s.doctor.pope:'Doctor of the Church'):'']].filter(function(x){return x[1]});
    var wd=s.wd||{},yr=function(k){var y=s[k]&&s[k].year;return y==null||(y>=0&&y<2)?'':(y<0?(-y)+' BC':String(y))};  /* years 0 and 1 are placeholders in the guide, not dates */
    if(!p.born&&(yr('born')||wd.birth_place))facts.push(['Born',[yr('born'),wd.birth_place?(yr('born')?'at ':'')+wd.birth_place[0]:''].filter(Boolean).join(' ')]);
    if(!p.died&&(yr('died')||wd.death_place))facts.push(['Died',[yr('died'),wd.death_place?(yr('died')?'at ':'')+wd.death_place[0]:''].filter(Boolean).join(' ')]);
    var bd=facts.filter(function(f){return f[0]==='Born'||f[0]==='Died'});
    if(bd.length===2&&bd[0][1]==='date not known'&&bd[1][1]==='date not known')facts=facts.filter(function(f){return f[0]!=='Born'&&f[0]!=='Died'}).concat([['Dates','not known']]);
    var ord={Dates:1,Feast:0,Born:1,Died:2,Canonized:3,Beatified:4,'Doctor of the Church':5,Title:5};facts.sort(function(a,b){return ord[a[0]]-ord[b[0]]});
    return facts}
  function pageV2(s){var A=s.art,p=s.pf||{},light=!A,sa=s.start,W=s.words,L=s.life;
    var facts=v2Facts(s);
    var fig=A?'<figure class="v2-art'+(A.clear?' below':'')+'"><img src="/assets/saint-art/'+esc(A.img)+'" style="object-position:'+esc(A.pos||'50% 30%')+'" alt="" width="1200" height="1200" fetchpriority="high"></figure>':'';
    var cred=A?'<p class="v2-credit">'+A.caption+'</p>':'';
    var h='<div class="v2"><header class="v2-hero'+(light?' light':'')+'">'+fig+'<div class="v2-in"><div class="v2-txt"><div class="v2-eye">'+esc([statusLabel(s)!=='Status not recorded'?statusLabel(s):'',(s.years_hidden?'':heroYears(facts))].filter(Boolean).join(' · '))+'</div><h1>'+esc(s.name)+'</h1>'+
      (facts.length?'<dl class="v2-facts">'+facts.map(function(f){return '<div><dt>'+f[0]+'</dt><dd>'+esc(f[1])+'</dd></div>'}).join('')+'</dl>':'')+
      (p.patron&&p.patron.length?'<div class="v2-patron"><span>Patron of</span><ul class="v2-chips" aria-label="Patronage">'+p.patron.map(function(x){return '<li>'+esc(x)+'</li>'}).join('')+'</ul></div>':'')+'</div>'+cred+'</div></header><div class="v2-body"><div>';
    if(W){var wk=work(W.work);if(wk)h+='<section><h2>'+(/^Words attributed/.test(W.by||'')?'In her words, as Augustine records them':'In their own words')+'</h2><blockquote class="v2-q"><p>“'+esc(W.quote)+'”</p><footer><cite>'+esc(wk.title)+'</cite> · <a href="'+readerHref(W)+'">Read it in the text</a></footer></blockquote></section>'}
    if(L){var lw=work(L.work);h+='<section><h2>A short life</h2><p class="v2-life">'+esc(L.text)+'</p><small class="cr">'+esc(L.printing)+'. '+(L.note?esc(L.note)+' ':'')+'<a href="'+readerHref(L)+'">Read the full entry</a></small></section>'}
    if(!L)h+=bioBlock(s);
    h+=emblemBlock(s);
    if(A&&A.more)h+='<section class="v2-pan"><h2>'+esc(A.more.heading)+'</h2><div class="v2-pan-row">'+A.more.items.map(function(it){return '<figure><img src="/assets/saint-art/'+esc(it.img)+'" alt="" loading="lazy"><figcaption><b>'+esc(it.line)+'</b><small>'+esc(it.credit)+'</small></figcaption></figure>'}).join('')+'</div></section>';
    if(sa){var w2=work(sa.work),e2=hosted(w2);if(w2&&e2)h+='<section><h2>Start here</h2><a class="v2-start" href="#/read/'+w2.id+'/'+e2.id+'"><img src="/assets/covers/'+esc(e2.id)+'.webp" alt="" width="72" height="108"><div><b>'+esc(w2.title)+'</b><span>'+esc(sa.why)+'</span></div></a></section>'}
    var bk=v2Books(s);if(bk.length)h+='<section><h2>Read here</h2><div class="v2-books">'+bk.map(function(b){return '<a class="v2-b" href="#/read/'+b.w.id+'/'+b.e.id+'"><img src="/assets/covers/'+esc(b.e.id)+'.webp" alt="" loading="lazy" width="104" height="156"><b>'+esc(b.w.title)+'</b>'+esc(b.rel)+'</a>'}).join('')+'</div></section>';
    if((s.related||[]).length)h+='<section><h2>Related saints</h2><div class="v2-rel">'+s.related.map(function(r){var o=D.byId[r.id];return o?'<a href="'+href(o)+'">'+esc(o.name)+'<small>'+esc(r.label)+'</small></a>':''}).join('')+'</div></section>';
    var cd=(p.days||[])[0]||(((s.feasts||{}).vatican_news||[])[0]||{}).date;if(cd)h+='<p class="v2-feast">'+(s.note?esc(s.note)+' ':'')+'Keep the feast: <a href="'+dayHref(D,cd)+'">'+esc(fmtDate(cd))+' in the saints calendar</a></p>';
    h+=v2Glance(s);
    var el=[];if(s.catholic_encyclopedia)el.push('<a href="'+esc(s.catholic_encyclopedia.url)+'" target="_blank" rel="noopener">Catholic Encyclopedia (New Advent)</a>');
    var vn0=((s.feasts||{}).vatican_news||[])[0];if(vn0)el.push('<a href="'+esc(vn0.source_url)+'" target="_blank" rel="noopener">Vatican News</a>');
    if(s.wikipedia)el.push('<a href="'+esc(s.wikipedia)+'" target="_blank" rel="noopener">Wikipedia</a>');el.push('<a href="'+esc(s.wikidata)+'" target="_blank" rel="noopener">Wikidata</a>');
    if(s.catholicsaints&&s.catholicsaints.url)el.push('<a href="'+esc(s.catholicsaints.url)+'" target="_blank" rel="noopener">CatholicSaints.Info</a>');
    h+='<section class="v2-else"><h2>Elsewhere</h2><p>'+el.join(' · ')+'</p></section></div>';
    h+=(A&&A.card)?'<aside class="v2-side"><div class="v2-pcard"><span class="k">Prayer card</span><p>'+esc(A.card.prayer)+'</p><span class="by">'+esc(A.card.by)+'</span></div></aside>':'<aside class="v2-side"></aside>';
    h+='</div><details class="v2-fold"><summary>Sources and where dates differ</summary>'+(p.disagree?'<p>'+esc(p.disagree)+'</p>':'')+'<p>'+esc(VN_NOTE)+' Dates come from the saints calendar credited on the <a href="/resources/">Resources</a> page. Patronage is shown only where the Vatican or the Catholic Encyclopedia states it. Other facts are labelled with their source. <a href="#/saints/about">How the guide is built</a>.</p></details></div>';
    return h}
  /* Saint panel on a writer's author page (tier 1). Returns HTML or ''. */
  function authorPanel(aid){if(!D)return '';var s=D.byId[aid];if(!s||s.tier!==1)return '';
    return '<section class="saint-panel" aria-label="Saint"><div class="eyebrow">Saint · <a href="#/saints">Saints &amp; Hagiography</a></div>'+statusLine(s)+histBox(s)+factsBlock(s)+bioBlock(s,'h2')+wordsBlock(s)+feastBlock(s)+
      '<div class="au-key saint-links">'+(s.catholic_encyclopedia?ext(s.catholic_encyclopedia.url,'Catholic Encyclopedia (New Advent)'):'')+(((s.feasts||{}).vatican_news||[])[0]?ext(s.feasts.vatican_news[0].source_url,'Vatican News'):'')+(s.catholicsaints&&s.catholicsaints.url?ext(s.catholicsaints.url,'CatholicSaints.Info')+(s.catholicsaints.wayback_url?ext(s.catholicsaints.wayback_url,'CatholicSaints.Info (archived copy)'):''):'')+'</div>'+cardBlock(s,'h2')+sharedBlock(s)+livesBlock(s,'h2')+'</section>'}
  function todayLine(){if(!D)return '';var md=mdOf(),t=onDay(D,md),cl=calLine(D,md);if(!t.vn.length)return cl?'<p class="hodie-saints"><span class="k">Saints today</span> '+cl+'</p>':'';
    return '<p class="hodie-saints"><span class="k">On this feast day</span> '+t.vn.map(function(s){return '<a href="'+href(s)+'">'+esc(s.name)+'</a>'}).join(', ')+' <span class="small muted">(as listed by Vatican News)</span> · '+(cl||'<a href="'+dayHref(D,md)+'">Saints’ calendar</a>')+'</p>'}
  function searchRows(norm){if(!D)return [];return D.saints.map(function(s){var f=(s.feasts.vatican_news||[]).map(function(v){return fmtDate(v.date)}).join(', ');
    return {type:'Saint',t:s.name,s:statusLabel(s)+(years(s)?' · '+years(s):'')+(f?' · Vatican News: '+f:'')+(flagLabel(s)?' · '+flagLabel(s):''),h:href(s),x:norm(s.name+' '+s.aliases.join(' ')+' saint saints'),w:3.2}})}
  function view(render,p){load(function(){if(!D){render('<div class="empty"><h2>The saints guide could not load</h2><p><a href="#/">Return home</a></p></div>','saints');return}
    var a=p[0]||'';if(!a)landing(render);else if(a==='az')az(render,p[1]);else if(a==='patrons')patrons(render,p[1]);else if(a==='calendar'){if(p[1])day(render,p[1]);else calendar(render)}else if(a==='writers')writers(render);else if(a==='legend')legend(render);else if(a==='preview'&&D.byId[p[1]]){render(pageV2(D.byId[p[1]]),'saints');document.title=D.byId[p[1]].name+' · Saints · Bibliotheca Catholica'}else if(a==='preview'){location.replace('#/saints')}else if(a==='books')books(render);else if(a==='about')about(render);else profile(render,a)})}
  /* Saints a work is about or by (the static page's "Saint:" links, tools/build_static.py saints_for), minus the saint who is the work's own author. */
  function forWork(wid,authorId){if(!D)return [];var out=[],seen={};function add(x){if(x&&!seen[x.id]&&!(x.tier===1&&x.author_id&&x.author_id===authorId)){seen[x.id]=1;out.push(x)}}
    D.saints.forEach(function(x){if((x.reading_room_works||[]).indexOf(wid)>=0||(x.works_about||[]).indexOf(wid)>=0)add(x)});
    D.shelf.forEach(function(b){if(b.work_id===wid)(b.about||[]).forEach(function(id){add(D.byId[id])})});return out}
  var api={forWork:forWork,core:core,v2:{facts:v2Facts,heroYears:heroYears},load:load,view:view,authorPanel:authorPanel,todayLine:todayLine,searchRows:searchRows,lookup:function(q){return lookup(D,q)},get:function(id){return D&&D.byId[id]},href:href};
  if(typeof module!=='undefined')module.exports=api;else root.BCSaints=api;
})(typeof window!=='undefined'?window:globalThis);
