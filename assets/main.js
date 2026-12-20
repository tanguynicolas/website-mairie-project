(function(){
  const $=(s,r=document)=>r.querySelector(s), $$=(s,r=document)=>[...r.querySelectorAll(s)];
  const norm=s=>(s||'').toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g,'');
  // directory filter
  const list=$('[data-filter-list]');
  if(list){
    let cat='';const fi=$('[data-filter-input]');
    const apply=()=>{
      const q=norm(fi.value.trim());
      let visible=0;
      $$('.card',list).forEach(c=>{
        const show=(!cat||c.dataset.cat===cat)&&norm(c.dataset.name).includes(q);
        c.hidden=!show;
        if(show) visible++;
      });
      $('[data-count]').textContent=visible ? visible+' résultat'+(visible>1?'s':'') : 'Aucun résultat. Essayez un autre nom ou une autre catégorie.';
    };
    fi.addEventListener('input',apply);
    $$('.chip[data-cat]').forEach(ch=>ch.addEventListener('click',()=>{cat=ch.dataset.cat;$$('.chip[data-cat]').forEach(c=>c.setAttribute('aria-pressed',String(c===ch)));apply()}));
  }
  // lightbox
  const photos=$$('a[data-lightbox]');
  if(photos.length){
    const lb=document.createElement('dialog');
    lb.className='lightbox';
    lb.setAttribute('aria-label','Agrandissement de la photo');
    lb.innerHTML='<button type="button" aria-label="Fermer"><span class="ms" aria-hidden="true">close</span></button><img alt="">';
    document.body.append(lb);
    photos.forEach(a=>a.addEventListener('click',e=>{
      e.preventDefault();
      const img=$('img',lb);
      img.src=a.href;
      img.alt=$('img',a).alt;
      lb.showModal();
    }));
    lb.addEventListener('click',()=>lb.close());
  }
  // contact form (prototype: mailto)
  $$('form[data-mailto]').forEach(f=>f.addEventListener('submit',e=>{e.preventDefault();const d=new FormData(f);
    location.href=`mailto:${f.dataset.mailto}?subject=${encodeURIComponent(d.get('objet'))}&body=${encodeURIComponent(d.get('message')+'\n\n'+d.get('nom')+' – '+d.get('email'))}`}));
})();
