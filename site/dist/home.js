(()=>{
'use strict';
const $=s=>document.querySelector(s), all=s=>[...document.querySelectorAll(s)];
const en=document.documentElement.lang==='en', t=(zh,eng)=>en?eng:zh;
// Markdown notes also live on GitHub. Keep their internal links on the current site in previews.
all('.npuNote article a[href^="https://gaojie20.com/"]').forEach(a=>{
 const {pathname,hash}=new URL(a.href);
 if(/^\/hw05[-a-z0-9]*$/.test(pathname))a.href='.'+pathname+'.html'+hash;
 if(pathname.startsWith('/assets/files/hw05-'))a.href='.'+pathname;
});
const {items,data,lab}=JSON.parse($('#payload').textContent);
items.push({title:t('MAGNE.AI MAG1 · 移动端异构推理研究','MAGNE.AI MAG1 · Mobile heterogeneous inference'),type:lab,date:'2027-01-02',url:en?'./hw05-en.html':'./hw05.html',extra:'HW-05 CPU GPU NPU UniAI'});
items.unshift({title:t('MAGNE.AI MAG1 八核实测 · 小核能帮上忙吗？','MAGNE.AI MAG1 CPU test · Do the four little cores help?'),type:t('测试平台','Hardware'),date:'2027-01-02',url:en?'./hw05-en.html#m01':'./hw05.html#m01',extra:'HW-05 M01 UNISOC T9100 CPU INT8 A55 A76'});
items.splice(1,0,{title:t('MAGNE.AI MAG1 跑 Qwen2.5 1.5B，CPU 和 GPU 谁先出字？','Qwen2.5 1.5B on MAGNE.AI MAG1 · CPU or GPU for the first token?'),type:t('阶段报告','Study reports'),date:'2027-01-02',url:en?'./hw05-m02-en.html':'./hw05-m02.html',extra:'HW-05 M02 UNISOC T9100 CPU GPU Vulkan Mali-G57'});
items.splice(2,0,{title:t('MAGNE.AI MAG1 · Qwen 换核、GPU 卸载与 NPU 实测','MAGNE.AI MAG1 · Qwen core switching, GPU offload and NPU tests'),type:t('阶段报告','Study reports'),date:'2027-01-02',url:en?'./hw05-m02b-en.html':'./hw05-m02b.html',extra:'HW-05 M02-B Qwen2.5 1.5B UniAI 1.0.48 AX3596 NNAPI Vulkan Mali-G57'});
items.splice(3,0,{title:t('MAG1 的 NPU，为什么一处写 8 TOPS，另一处写 10 TOPS？','Why does the MAG1 NPU have two ratings, 8 and 10 TOPS?'),type:lab,date:'2027-01-02',url:en?'./hw05-npu-en.html':'./hw05-npu.html',extra:'HW-05 MAGNE.AI UNISOC T9100 T820 AX3596 UniAI GitHub devfreq 8TOPS 10TOPS 展锐 算力'});
items.splice(4,0,{title:t('MAG1 的 NPU 跑到 1.2 GHz 了吗？','Did the MAG1 NPU reach 1.2 GHz?'),type:lab,date:'2027-01-02',url:en?'./hw05-npu-freq-en.html':'./hw05-npu-freq.html',extra:'HW-05 MAGNE.AI UNISOC T9100 AX3596 1.2GHz 1GHz 1000 MHz DVFS devfreq OPP 936 频率 驻留 clock residency'});
items.splice(5,0,{title:t('MAG1 的 UniLLM 里有哪三个 NPU 算子？','Three NPU operator names in the MAG1’s UniLLM library'),type:lab,date:'2027-01-02',url:en?'./hw05-npu-ops-en.html':'./hw05-npu-ops.html',extra:'HW-05 MAGNE.AI T9100 AX3596 UniAI T760 MUL_MAT_NNA ATTN_BLOCK_NNA FFN_BLOCK_NNA'});
items.splice(6,0,{title:t('MAG1 生成文字时，NPU 在工作吗？','Does the MAG1 use its NPU while generating text?'),type:lab,date:'2027-01-02',url:en?'./hw05-m02c-en.html':'./hw05-m02c.html',extra:'HW-05 MAGNE.AI M02-C Qwen2.5 1.5B A16W8 AX3596 FIH VHA 84 UniLLM EDGE_ONLY'});
items.splice(7,0,{title:t('MAG1 的 NPU 为什么总是多出 84 次任务？','Why does the MAG1 NPU count jobs in multiples of 84?'),type:lab,date:'2027-01-02',url:en?'./hw05-m02d-en.html':'./hw05-m02d.html',extra:'HW-05 MAGNE.AI M02-D Qwen2.5 1.5B A16W8 AX3596 FIH VHA 84 64 token UniLLM'});
items.splice(8,0,{title:t('MAG1 每组三次 NPU 任务，分别在算什么？','What are the three NPU jobs on the MAG1?'),type:lab,date:'2027-01-02',url:en?'./hw05-m02e-en.html':'./hw05-m02e.html',extra:'HW-05 MAGNE.AI M02-E A16W8 FIH AX3596 ATTN_BLOCK_NNA MUL_MAT_NNA FFN_BLOCK_NNA'});
items.splice(9,0,{title:t('uniai-lab 的 14 个仓库，哪些能用在 MAG1 上？','Which of the 14 uniai-lab projects could help the MAG1?'),type:lab,date:'2027-01-02',url:en?'./hw05-uniai-en.html':'./hw05-uniai.html',extra:'HW-05 MAGNE.AI uniai-lab uniai-maas GitHub LeChat pdf2md FIH SDK RAG embeddings 端云 文档问答 开源 页码 翻译'});
const menu=$('#menu'),toggle=$('#hamburger'),catalog=$('#catalog'),query=$('#query'),kind=$('#kind');
function setMenu(v){menu.classList.toggle('open',v);toggle.setAttribute('aria-expanded',v)}
toggle.onclick=()=>setMenu(!menu.classList.contains('open'));
document.addEventListener('click',e=>{if(!toggle.contains(e.target))setMenu(false)});
let current=0;
all('.switch').forEach(a=>a.onclick=e=>{
 e.preventDefault();
 const u=new URL(a.href);
 u.search=location.search;u.hash=location.hash;
 if(current)u.searchParams.set('chart',current);
 location.assign(u);
});
const norm=s=>s.toLowerCase().replace(/[\s._-]+/g,'');
function results(){
 const term=norm(query.value), filter=kind.value;
 const list=items.filter(x=>(!filter||(filter==='old'?x.url.includes('smzdm.com'):x.type===filter))&&norm([x.title,x.type,x.date,x.extra].join(' ')).includes(term));
 $('.total').textContent=t('共 '+list.length+' 条结果',list.length+' '+(list.length===1?'result':'results'));
 const box=$('.results');box.replaceChildren();box.scrollTop=0;
 if(!list.length) box.textContent=t('没有匹配的记录。试试 4090、Xeon 或 2023。','No matches. Try 4090, Xeon or 2023.');
 for(const x of list){
  const a=document.createElement('a'),meta=document.createElement('small');
  a.href=x.url;
  if(x.url.startsWith('.'))a.onclick=()=>catalog.close();else{a.target='_blank';a.rel='noopener'}
  meta.textContent=x.date+'  /  '+x.type+(en&&x.url.includes('smzdm')?' · ZH':'');
  a.append(meta,document.createTextNode(x.title+(x.url.startsWith('#')?' ↓':' ↗')));box.append(a)
 }
}
query.oninput=kind.onchange=results;
function browse(f=''){
 setMenu(false);query.value=''; kind.value=f;
 $('#dialogHeading').textContent=f===lab?lab:f==='old'?t('历史文章','Archive'):t('搜索实验室','Search the lab');
 results();catalog.showModal();query.focus()
}
$('#find').onclick=()=>browse();
all('[data-browse]').forEach(el=>el.onclick=()=>browse(el.dataset.browse));
if($('.zoom'))$('.zoom').onclick=()=>$('#big').showModal();
all('[data-close]').forEach(el=>el.onclick=()=>el.closest('dialog').close());
all('dialog').forEach(d=>d.onclick=e=>{if(e.target===d){const b=d.getBoundingClientRect();if(e.clientX<b.left||e.clientY<b.top||e.clientX>b.right||e.clientY>b.bottom)d.close()}});
document.addEventListener('keydown',e=>{
 if(e.key==='Escape'&&catalog.open&&!e.isComposing){e.preventDefault();catalog.close();return}
 if(e.key==='Escape'&&menu.classList.contains('open')){setMenu(false);toggle.focus()}
 if(e.key==='/'&&!e.metaKey&&!e.ctrlKey&&!e.altKey&&!$('dialog[open]')){e.preventDefault();browse()}
});
if(!data)return;
const charts=[
 [t('固定新读量下的首段延迟','First response at 642 new tokens'),t('固定新读 642 token。橙色表示指定 Flow，自动组选择 Windows。','Each run processed 642 new tokens. Orange indicates forced Flow. Auto selected Windows.'),'flow','/hw03-flow/'],
 [t('解码速率与输入长度','Decode rate by input length'),t('各档报告解码速率中位数。29,000 档仅输出 10 token，不适合估计持续速率。','Rates are medians. Only ten tokens were generated at 29,000, too few to infer a sustained rate.'),'phase1c-baseline','/#bench'],
 [t('连续负载下的逐卡温度','GPU temperature under load'),t('按采样区间计算单卡平均温度，时间单位为分钟。','Mean temperature by GPU and interval. Time is measured in minutes.'),'thermal','/hw03/#test'],
 [t('四卡板载总功率','Combined board power'),t('同步采样四卡功率并按区间取均值，不计 CPU 与散热系统。','Interval means of synchronized board power, excluding CPU and cooling.'),'thermal','/hw03/#test']
];
const visual=$('#visual');
function bars(i){
 const values=i?data.base.map(x=>[Number(x.target_input_tokens).toLocaleString('en-US'),x.decode_median_tokens_per_sec,false]):data.flow.map(x=>[x.run+' / '+(x.route==='flow'?'Flow':'Win'),Number(x.ttft_s).toFixed(3),x.route==='flow']);
 const max=Math.max(...values.map(v=>Number(v[1])));
 visual.innerHTML=`<div class="graphcap"><span>${i?t('目标输入 / token','Input / tokens'):t('轮次 / 路径','Run / route')}</span><span>${i?'token/s ↑':t('首段等待 / 秒 ↓','First response / s ↓')}</span></div>`+
 values.map(([label,num,flow],k)=>`<div class="barline ${(flow||i&&k===values.length-1)?'best':''}"><span>${label}</span><div><i style="width:${num/max*100}%"></i></div><strong>${num}</strong></div>`).join('')
}
function curves(power){
 const rows=data.therm, keys=power?['four_gpu_mean_W']:[0,1,2,3].map(i=>'gpu'+i+'_mean_C'),unit=power?' W':' °C';
 const colors=['#ff6932','#83cdbb','#f6d17c','#c4b6ee'];
 const vals=rows.flatMap(r=>keys.map(k=>Number(r[k]))),step=power?10:2;
 const min=Math.floor(Math.min(...vals)/step)*step, max=Math.ceil(Math.max(...vals)/step)*step;
 const x=i=>100*i/(rows.length-1), y=v=>96-(v-min)/(max-min)*92;
 const lines=keys.map((k,i)=>`<polyline fill="none" stroke="${colors[i]}" stroke-width="2" vector-effect="non-scaling-stroke" points="${rows.map((r,j)=>x(j)+','+y(r[k])).join(' ')}"/>`).join('');
 visual.innerHTML=`<div class="graphcap"><span>${min} – ${max}${unit}</span><span id="interval"></span></div>
 <svg viewBox="0 0 100 100" preserveAspectRatio="none" class="curves" aria-hidden="true">${[4,27,50,73,96].map(v=>`<line x1="0" x2="100" y1="${v}" y2="${v}" stroke="#484c4b" vector-effect="non-scaling-stroke"/>`).join('')}${lines}<line id="marker" y1="0" y2="100" stroke="#fff" vector-effect="non-scaling-stroke" stroke-dasharray="3 3"/></svg>
 <input class="graphRange" aria-label="${t('时间段','Interval')}" type="range" min="0" max="${rows.length-1}" value="29"/><div class="legend" aria-live="polite"></div>`;
 const range=$('.graphRange');
 range.oninput=()=>{
  const i=+range.value,r=rows[i];
  $('#interval').textContent=r.minute_start+' – '+r.minute_end+' min';
  range.setAttribute('aria-valuetext',$('#interval').textContent);
  ['x1','x2'].forEach(a=>$('#marker').setAttribute(a,x(i)));
  $('.legend').innerHTML=keys.map((k,j)=>`<span><b style="background:${colors[j]}"></b>${power?t('四卡合计','Total'):'GPU '+j} ${Number(r[k]).toFixed(1)}${unit}</span>`).join('')
 };
 range.oninput();
 $('.curves').onpointermove=$('.curves').onclick=e=>{
  if(e.type==='pointermove'&&e.pointerType==='touch')return;
  const b=e.currentTarget.getBoundingClientRect();range.value=Math.round((e.clientX-b.left)/b.width*(rows.length-1));range.oninput()
 }
}
function select(i){
 current=i;
 for(const el of all('[data-chart]'))el.setAttribute('aria-pressed',+el.dataset.chart===i);
 const [title,copy,file,url]=charts[i];$('#graphTitle').textContent=title;$('#graphCopy').textContent=copy;
 $('#download').href='./assets/hw03-'+file+'.csv';$('#source').href='./'+['004','001','hw03','hw03'][i]+(en?'-en':'')+'.html'+(i>1?'#test':'#plot');
 if(i<2)bars(i);else curves(i===3)
}
all('[data-chart]').forEach(el=>el.onclick=()=>select(+el.dataset.chart));
const initial=Number(new URL(location.href).searchParams.get('chart'));select(charts[initial]?initial:0)
})();
