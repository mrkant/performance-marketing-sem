/* shashikant.jp shared menu behaviour . The menu works without this file;
   this only adds: one panel open at a time, close on Escape / outside click, mobile drawer toggle. */
(function(){
  var d=document; d.documentElement.classList.add('sk-js');
  function ready(f){d.readyState!=='loading'?f():d.addEventListener('DOMContentLoaded',f)}
  ready(function(){
    var header=d.querySelector('.sk-header'); if(!header) return;
    var menus=[].slice.call(header.querySelectorAll('details'));
    menus.forEach(function(m){m.addEventListener('toggle',function(){ if(m.open) menus.forEach(function(o){ if(o!==m && !o.contains(m)) o.open=false; }); });});
    d.addEventListener('click',function(e){ if(!header.contains(e.target)) menus.forEach(function(m){m.open=false}); });
    d.addEventListener('keydown',function(e){ if(e.key==='Escape'){ var o=menus.filter(function(m){return m.open}); o.forEach(function(m){m.open=false}); if(o[0]) o[0].querySelector('summary').focus(); }});
    var burger=header.querySelector('.sk-burger');
    if(burger) burger.addEventListener('click',function(){ var open=header.classList.toggle('is-open'); burger.setAttribute('aria-expanded',open?'true':'false'); burger.querySelector('span').textContent=open?'Close':'Menu'; });
  });
})();
