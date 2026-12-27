// On phones the menu is a bar fixed to the top: closed at first, and closed again after use.
const menu=document.querySelector('.menu');
const phone=matchMedia('(max-width:860px)');
const setMenu=()=>{menu.open=!phone.matches};
setMenu();
phone.addEventListener('change',setMenu);
document.addEventListener('click',e=>{
  if(phone.matches&&(e.target.closest('.side a')||!e.target.closest('.side')))menu.open=false;
});
document.addEventListener('keydown',e=>{if(phone.matches&&e.key==='Escape')menu.open=false});
// One tap on a chapter expands it; two quick taps open it.
// Timed by hand because phones don't reliably send a double-click event.
let lastTap={};
document.querySelectorAll('.chap>summary').forEach(title=>title.addEventListener('click',e=>{
  if(!e.detail)return; // keyboard use only expands
  if(lastTap.title===title&&e.timeStamp-lastTap.time<400){
    e.preventDefault();
    lastTap={};
    title.parentElement.open=true;
    title.parentElement.querySelector('a').click();
  }else lastTap={title,time:e.timeStamp};
}));
// Remember ticked checklist items in this browser only.
document.querySelectorAll('li.task input').forEach((box,i)=>{
  const key=location.pathname+'#task'+i;
  try{box.checked=localStorage.getItem(key)==='1'}catch{}
  box.addEventListener('change',()=>{try{localStorage.setItem(key,box.checked?'1':'0')}catch{}});
});
