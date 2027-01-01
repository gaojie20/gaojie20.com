'use strict';
const $=id=>document.getElementById(id);
const series={'Q4-MTP':'Qwen4 · MTP 3','Q4-DF':'Qwen4 · DFlash2',Q38:'Qwen3.8 · 12/31 主测',Q38c:'Qwen3.8 · 代码补测',Q38x:'Qwen3.8 · 长文补测',Q38soak:'Qwen3.8 · 30 分钟',Nov15C:'Qwen3.8 · 11/15 并发',Nov15L:'Qwen3.8 · 11/15 长文与长稳',DecFP16:'Qwen3.8 · 12/31 FP16',DecFP8:'Qwen3.8 · 12/31 FP8',DS1C:'DeepSeek · 1C 基线',DS1D:'DeepSeek · 1D 综合',Q35:'Qwen3.5 · 历史计时'};
const compare=[
[[64.23,160.82,142.59],[123.86,181.42,189.65],[197.43,178.73,306.62]],
[[.151,.161,.190],[.190,.357,.386],[.348,6.741,.397]],
[[7.971,3.184,3.591],[8.267,5.644,5.400],[10.373,11.458,6.679]]];
const latency={2:[9.138,.058,10.089,12.708,12.484,9.807,.466],8:[23.624,.055,24.652,28.783,23.087,23.329,.764],16:[31.08,.062,30.441,45.058,46.92,29.724,.231],24:[39.769,.067,41.558,63.069,45.515,39.746,.331],28:[46.079,.067,47.227,71.913,51.846,45.873,.307]};
function bar(v,max,n,label,hot=false){
 return '<div class="row'+(hot?' hot':'')+'"><span class="sr">'+label+'</span><div class="track"><b style="width:'+v/max*100+'%"></b></div>'+v.toFixed(n)+'</div>';
}
function select(key,target){
 document.querySelectorAll('[data-'+key+']').forEach(b=>b.setAttribute('aria-pressed',String(+b.dataset[key]===target)));
}
function show(m){
 select('m',m);
 $('metric').textContent=['整轮输出吞吐 · tok/s','最晚可见首段 · 秒','整轮完成时间 · 秒'][m];
 $('explain').textContent=['每轮总输出 ÷ 整轮墙钟时间。柱越长，吞吐越高。','每轮最后一个请求出现正文的等待时间，越短越好。','从同时发出到本轮全部结束，越短越好。'][m];
 $('bars').innerHTML=compare[m].map((group,i)=>'<div class="group"><strong>'+[1,2,4][i]+' 路</strong><div>'+group.map((v,j)=>bar(v,[320,7,12][m],m?3:2,['Qwen3.8','DFlash2','MTP 3'][j])).join('')+'</div></div>').join('');
}
function cache(k){
 select('k',k);
 $('latency').innerHTML=latency[k].map((v,i)=>'<div class="single">'+['首次提交','原样重放','末尾追加','中部修改','尾部修改','头部修改','切回项目'][i]+bar(v,75,3,k+'K',i===2)+'</div>').join('');
}
document.querySelectorAll('[data-m]').forEach(b=>b.onclick=()=>show(+b.dataset.m));
document.querySelectorAll('[data-k]').forEach(b=>b.onclick=()=>cache(+b.dataset.k));
show(0);cache(28);
function nav(){
 const links=[...document.querySelectorAll('.tabs a')];
 let current=links.filter(a=>$(a.hash.slice(1)).getBoundingClientRect().top<120).pop()||links[0];
 if(window.innerHeight+scrollY>=document.body.scrollHeight-2)current=links.at(-1);
 links.forEach(a=>a===current?a.setAttribute('aria-current','location'):a.removeAttribute('aria-current'));
}
addEventListener('scroll',nav,{passive:true});nav();
for(const [id,name] of Object.entries(series))$('series').add(new Option(name,id));
let raw=[],filtered=[],page=0,header;
const size=12;
function refresh(){
 const term=$('search').value.trim().toLowerCase();
 filtered=raw.filter(r=>(!$('series').value||r[0]===$('series').value)&&[...r.slice(0,4),series[r[0]]].join(' ').toLowerCase().includes(term));
 page=0;render();
}
function render(){
 let tbody=$('grid').tBodies[0];tbody.replaceChildren();
 const n=filtered.length,pages=Math.ceil(n/size);
 $('count').textContent=n?'共 '+n.toLocaleString('zh-CN')+' 条':'没有匹配记录，请更换批次或关键词';
 $('num').textContent=(n?page+1:0)+' / '+pages;
 $('prev').disabled=page===0;$('next').disabled=page+1>=pages;$('export').disabled=!n;
 for(const row of filtered.slice(page*size,page*size+size)){
  const tr=tbody.insertRow();
  for(const k of [0,2,3,4,6,7,8,9,10,11,12,13,18]){
   const td=tr.insertCell();let v=row[k];
   if(k===0)td.title=series[v];
   if(k===18&&v)v=v==='True'?'通过':'未通过';
   if(k>=9&&k<=13&&v)v=(+v).toFixed(3);
   td.textContent=v||'—';
  }
 }
}
$('prev').onclick=()=>{page--;render()};$('next').onclick=()=>{page++;render()};
$('export').onclick=()=>{
 const a=document.createElement('a');
 const body=[header,...filtered.map(r=>r.join(','))].join('\r\n')+'\r\n';
 a.href=URL.createObjectURL(new Blob([body],{type:'text/csv;charset=utf-8'}));
 a.download='hw03-'+($('series').value||'all')+'-'+filtered.length+'.csv';
 document.body.append(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(a.href),1500);
};
async function getData(){
 const res=await fetch('requests.csv');if(!res.ok)throw Error();
 const lines=(await res.text()).trim().split(/\r?\n/);
 header=lines.shift();
 // Published CSV is validated at build time and contains no quoted fields.
 if(!header.startsWith('series,variant,')||lines.length!==1712)throw Error();
 raw=lines.map(line=>line.split(','));
 if(raw.some(r=>r.length!==21||!series[r[0]]))throw Error();
 $('search').oninput=refresh;$('series').onchange=refresh;refresh();
}
getData().catch(()=>{$('count').textContent='明细读取失败，请刷新或下载完整 CSV。'});
