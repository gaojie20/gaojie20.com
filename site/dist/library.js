(()=>{
'use strict';
const $=(s,p=document)=>p.querySelector(s),all=(s,p=document)=>Array.from(p.querySelectorAll(s)),en=document.documentElement.lang==='en';
if($('#old')){
 const rows=all('.listPosts a'),buttons=all('[data-cat]'),term=$('#term'),year=$('#year'),sort=$('#order'),prev=$('[data-prev]'),next=$('[data-next]'),size=12;
 const normalized=s=>s.toLowerCase().replace(/[\s._-]/g,'');
 const index=rows.map((a,i)=>({a,i,text:normalized(a.querySelector('strong').textContent+a.dataset.other+$('time',a).textContent),year:$('time',a).textContent.slice(0,4),tags:a.dataset.tags.split(' '),stats:all('.stat',a).map(v=>Number(v.dataset.num))}));
 const query=new URLSearchParams(location.search);
 let cat=buttons.find(b=>b.dataset.cat===query.get('category'))?.dataset.cat||'all',page=Math.max(1,parseInt(query.get('page'),10)||1);
 term.value=query.get('q')||'';
 for(const [key,el] of [['year',year],['order',sort]])if(query.has(key)&&Array.from(el.options).some(o=>o.value===query.get(key)))el.value=query.get(key);
 function draw(){
  const needle=normalized(term.value),metric=['likes','saves','comments'].indexOf(sort.value);
  const list=index.filter(r=>(cat==='all'||r.tags.includes(cat))&&(!year.value||r.year===year.value)&&r.text.includes(needle));
  list.sort((a,b)=>metric===-1?(sort.value==='old'?b.i-a.i:a.i-b.i):b.stats[metric]-a.stats[metric]||a.i-b.i);
  const max=Math.max(1,Math.ceil(list.length/size));page=Math.max(1,Math.min(max,page));
  rows.forEach(a=>a.hidden=true);
  list.slice((page-1)*size,page*size).forEach(({a})=>{a.hidden=false;$('.listPosts').append(a)});
  buttons.forEach(b=>b.setAttribute('aria-pressed',b.dataset.cat===cat));
  $('#totalOld').textContent=list.length+(en?' posts':' 篇文章');
  $('.noMatches').hidden=!!list.length;
  $('.pager').hidden=max===1;
  $('.pager span').textContent=page+' / '+max;prev.disabled=page===1;next.disabled=page===max;
  if(location.protocol!=='file:'){
   const u=new URL(location.href);
   for(const [k,v] of Object.entries({category:cat==='all'?'':cat,order:sort.value==='new'?'':sort.value,year:year.value,q:term.value,page:page===1?'':page}))v?u.searchParams.set(k,v):u.searchParams.delete(k);
   history.replaceState(null,'',u)
  }
 }
 const refresh=()=>{page=1;draw()};
 buttons.forEach(b=>b.onclick=()=>{cat=b.dataset.cat;refresh()});
 term.oninput=year.onchange=sort.onchange=refresh;
 $('.noMatches button').onclick=()=>{cat='all';term.value=year.value='';sort.value='new';refresh();term.focus()};
 [prev,next].forEach((b,i)=>b.onclick=()=>{page+=i?1:-1;draw();$('#old').scrollIntoView()});
 draw()
}
const modal=$('#lightbox');
if(!modal)return;
const img=$('.inspect img'),link=$('a[download]',modal),tools=$('#options'),paging=$('.bookPages'),total=+modal.dataset.pages;
let manual=false,page=1;
function showPage(n){
 page=Math.max(1,Math.min(total,n));img.src='./assets/files/vi-'+page+'.jpg';
 img.alt=(en?'Brand manual page ':'手册第 ')+page+(en?'':' 页');
 $('span',paging).textContent=page+' / '+total;
 const [prev,next]=all('button',paging);prev.disabled=page===1;next.disabled=page===total
}
function selectFile(name,ext){
 const file=name+'.'+ext;
 $('#assetName').textContent=file;
 img.src=link.href='./assets/files/'+file;
 $('span',link).textContent=ext.toUpperCase();
 all('button',tools).forEach(b=>b.setAttribute('aria-pressed',b.dataset.ext===ext))
}
all('[data-preview]').forEach(trigger=>trigger.onclick=()=>{
 const name=trigger.dataset.preview;
 manual=name==='manual';
 tools.replaceChildren();tools.hidden=manual;paging.hidden=!manual;
 $('.inspect').classList.toggle('manualView',manual);
 $('.inspect').classList.toggle('dark',!manual&&!!trigger.closest('article')?.querySelector('.dark'));
 if(manual){
  $('#assetName').textContent=modal.dataset.pdf;
  link.href='./assets/files/'+modal.dataset.pdf;$('span',link).textContent='PDF';showPage(1)
 }else{
  const article=trigger.closest('article'),formats=all('[data-ext]',article).map(el=>el.dataset.ext);
  img.alt=$('.proof img',article).alt;
  for(const ext of formats){
   const b=document.createElement('button');b.dataset.ext=ext;b.textContent=ext.toUpperCase();
   b.onclick=()=>selectFile(name,ext);tools.append(b)
  }
  selectFile(name,trigger.dataset.ext||formats[0])
 }
 modal.showModal()
});
all('[data-page-step]').forEach(b=>b.onclick=()=>showPage(page+Number(b.dataset.pageStep)));
modal.onkeydown=e=>{if(manual&&['ArrowRight','ArrowLeft'].includes(e.key)){e.preventDefault();showPage(page+(e.key==='ArrowRight'?1:-1))}};
})();
