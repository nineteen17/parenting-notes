// Start with the chapter list closed on phones.
if(matchMedia('(max-width:860px)').matches)document.querySelector('.side details').open=false;
// Remember ticked checklist items in this browser only.
document.querySelectorAll('li.task input').forEach((box,i)=>{
  const key=location.pathname+'#task'+i;
  try{box.checked=localStorage.getItem(key)==='1'}catch{}
  box.addEventListener('change',()=>{try{localStorage.setItem(key,box.checked?'1':'0')}catch{}});
});
