const side=document.querySelector('.side');
const menu=side.querySelector('.menu');
const phone=matchMedia('(max-width:860px)');

// The icon only shows or hides a chapter's sections. The title is an ordinary link.
side.querySelectorAll('.tog').forEach(button=>button.addEventListener('click',()=>{
  const list=document.getElementById(button.getAttribute('aria-controls'));
  list.hidden=!list.hidden;
  button.setAttribute('aria-expanded',String(!list.hidden));
}));

// Highlight the section being read, or the one just picked.
const title=side.querySelector('a[aria-current=page]');
const links=new Map([['top',title]]);
title.closest('li').querySelectorAll('ul a').forEach(a=>links.set(a.hash.slice(1),a));
const headings=[...document.querySelectorAll('main h2[id]')];
let picked=location.hash.slice(1),shown;
function reveal(){
  const box=phone.matches?menu.querySelector('ul'):side;
  const a=shown.getBoundingClientRect(),b=box.getBoundingClientRect();
  if(!a.height)return;
  if(a.top<b.top)box.scrollTop-=b.top-a.top+40;
  else if(a.bottom>b.bottom)box.scrollTop+=a.bottom-b.bottom+40;
}
function highlight(){
  let id=picked;
  if(!links.has(id)){
    id='top';
    for(const h of headings)if(h.getBoundingClientRect().top<=100)id=h.id;
  }
  const next=links.get(id)||title;
  if(next===shown)return;
  if(shown)shown.classList.remove('on');
  shown=next;
  shown.classList.add('on');
  reveal();
}
let waiting=false;
addEventListener('scroll',()=>{
  if(waiting)return;
  waiting=true;
  requestAnimationFrame(()=>{waiting=false;highlight()});
},{passive:true});
// Scrolling by hand hands the highlight back to whatever is on screen.
['wheel','touchmove','keydown','pointerdown'].forEach(type=>addEventListener(type,e=>{
  if(!(e.target.closest&&e.target.closest('.side')))picked='';
},{passive:true}));
addEventListener('hashchange',()=>{picked=location.hash.slice(1);highlight()});

// On phones the menu is a bar fixed to the top: closed at first, and closed again after use.
const setMenu=()=>{menu.open=!phone.matches};
setMenu();
phone.addEventListener('change',setMenu);
menu.addEventListener('toggle',()=>{if(menu.open)reveal()});
document.addEventListener('click',e=>{
  const link=e.target.closest('a[href*="#"]');
  if(link&&link.pathname===location.pathname){picked=link.hash.slice(1);highlight()}
  if(phone.matches&&(e.target.closest('.side a')||!e.target.closest('.side')))menu.open=false;
});
document.addEventListener('keydown',e=>{if(phone.matches&&e.key==='Escape')menu.open=false});
highlight();

// Remember ticked checklist items in this browser only.
document.querySelectorAll('li.task input').forEach((box,i)=>{
  const key=location.pathname+'#task'+i;
  try{box.checked=localStorage.getItem(key)==='1'}catch{}
  box.addEventListener('change',()=>{try{localStorage.setItem(key,box.checked?'1':'0')}catch{}});
});
