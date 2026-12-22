// Прототип: лише локальна поведінка, без сторонніх скриптів і без надсилання даних.
(function(){
  var menu=document.getElementById('mmenu');
  document.querySelectorAll('[data-menu-open]').forEach(function(b){b.addEventListener('click',function(){menu.classList.add('open');document.body.style.overflow='hidden';});});
  document.querySelectorAll('[data-menu-close]').forEach(function(b){b.addEventListener('click',function(){menu.classList.remove('open');document.body.style.overflow='';});});
  var posValue='';
  try{
    posValue=(new URLSearchParams(location.search).get('pos')||'')
      .replace(/[\u0000-\u001F\u007F]+/g,' ')
      .replace(/\s+/g,' ')
      .trim()
      .slice(0,160);
  }catch(err){posValue='';}
  var posNote=document.getElementById('form-pos');
  var posName=document.getElementById('form-pos-name');
  if(posValue&&posNote&&posName){posName.textContent=posValue;posNote.hidden=false;}
  var f=document.getElementById('szch-form');
  if(f){f.addEventListener('submit',function(e){e.preventDefault();
    if(!f.reportValidity())return;
    var mode=(e.submitter&&e.submitter.getAttribute('data-send'))||'wa';
    var via=f.querySelector('input[name=via]:checked');
    var labels={call:'Дзвінок',wa:'WhatsApp',tg:'Telegram',signal:'Signal'};
    var head=posValue?('Заявка на посаду в «Арес»\nПосада: '+posValue):'Анонімна заявка (повернення з СЗЧ)';
    var subject=posValue?'Заявка на посаду — «Арес»':'Анонімна заявка — повернення з СЗЧ';
    var txt=head+'\nІм’я/позивний: '+f.name.value+'\nКонтакт: '+f.contact.value+'\nЗручніше: '+(via?labels[via.value]:'—');
    if(mode==='mail'){location.href='mailto:info@1mb160ombr.army?subject='+encodeURIComponent(subject)+'&body='+encodeURIComponent(txt);}
    else{window.open('https://wa.me/380990641565?text='+encodeURIComponent(txt),'_blank','noopener');}
    f.classList.add('sent');});}
})();
