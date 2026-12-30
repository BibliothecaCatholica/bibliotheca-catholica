/* Jump box for the Summa Theologiae (/summa/ and /summa/<part>/): choose a Part, Question, and optional Article. */
(function(){
  'use strict';
  function init(){
    var f=document.getElementById('summa-jump');
    if(!f)return;
    var part=document.getElementById('sj-part'),qIn=document.getElementById('sj-q'),aIn=document.getElementById('sj-a'),msg=document.getElementById('sj-msg');
    if(!part||!qIn||!aIn)return;
    function counts(){
      var opt=part.options[part.selectedIndex];
      var raw=opt&&opt.getAttribute('data-counts');
      return raw?raw.split(',').map(Number):[];
    }
    function partName(){
      var opt=part.options[part.selectedIndex];
      return opt?(opt.getAttribute('data-name')||opt.textContent):'This part';
    }
    function syncBounds(){
      var cs=counts(),nq=cs.length;
      if(nq){qIn.max=String(nq);qIn.placeholder='1 to '+nq}
      var q=parseInt(qIn.value,10);
      if(q>=1&&q<=nq){aIn.max=String(cs[q-1]);aIn.placeholder='1 to '+cs[q-1]+' (optional)'}
      else{aIn.removeAttribute('max');aIn.placeholder='Optional'}
      if(msg)msg.textContent='';
    }
    part.addEventListener('change',syncBounds);
    qIn.addEventListener('input',syncBounds);
    syncBounds();
    f.addEventListener('submit',function(e){
      e.preventDefault();
      var slug=part.value,cs=counts(),nq=cs.length;
      var qRaw=String(qIn.value||'').trim(),aRaw=String(aIn.value||'').trim();
      if(!qRaw&&!aRaw){location.href='/summa/'+slug+'/';return}
      var q=Number(qRaw);
      if(!Number.isInteger(q)||q<1||q>nq){
        if(msg)msg.textContent=partName()+' has '+nq+' questions (enter 1 to '+nq+').';
        qIn.focus();return;
      }
      if(!aRaw){location.href='/summa/'+slug+'/q'+q+'/';return}
      var a=Number(aRaw),na=cs[q-1];
      if(!Number.isInteger(a)||a<1||a>na){
        if(msg)msg.textContent=partName()+', question '+q+' has '+na+(na===1?' article':' articles')+' (enter 1 to '+na+').';
        aIn.focus();return;
      }
      location.href='/summa/'+slug+'/q'+q+'/a'+a+'/';
    });
  }
  if(typeof document!=='undefined'){
    if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',init);
    else init();
  }
})();
