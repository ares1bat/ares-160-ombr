// Фасад YouTube: без скрипта постер лишається посиланням; після кліку — iframe.
(function(){
  var ALLOW='accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture; web-share';
  document.querySelectorAll('[data-yt-facade]').forEach(function(stage){
    var link=stage.querySelector('a');
    if(!link)return;
    var id=stage.getAttribute('data-yt-id')||'';
    var title=stage.getAttribute('data-yt-title')||'';
    if(!/^[\w-]{11}$/.test(id))return;
    var btn=document.createElement('button');
    btn.type='button';
    btn.className=link.className;
    btn.setAttribute('aria-label','Відтворити відео: '+title);
    while(link.firstChild)btn.appendChild(link.firstChild);
    link.replaceWith(btn);
    btn.addEventListener('click',function(){
      var iframe=document.createElement('iframe');
      iframe.className='yt-facade__player';
      iframe.src='https://www.youtube-nocookie.com/embed/'+id+'?autoplay=1&rel=0';
      iframe.title=title;
      iframe.setAttribute('allow',ALLOW);
      iframe.setAttribute('allowfullscreen','');
      iframe.setAttribute('referrerpolicy','strict-origin-when-cross-origin');
      stage.replaceChildren(iframe);
      iframe.focus();
    });
  });
})();
