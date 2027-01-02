(()=>{
'use strict';
const $=(s,p=document)=>p.querySelector(s),all=(s,p=document)=>[...p.querySelectorAll(s)],en=document.documentElement.lang==='en',t=(a,b)=>en?b:a;
let timer;
async function copy(v){
 try{await navigator.clipboard.writeText(v);$('#toast').textContent=t('已复制','Copied');clearTimeout(timer);timer=setTimeout(()=>$('#toast').textContent='',1500)}
 catch{prompt(t('复制内容','Copy this text'),v)}
}
all('[data-press-copy]').forEach(el=>el.onclick=()=>copy(el.dataset.pressCopy));
if($('[data-copy]'))$('[data-copy]').onclick=()=>copy(location.href);
const press=(buttons,el)=>buttons.forEach(b=>b.setAttribute('aria-pressed',b===el));
all('[data-topic]').forEach(el=>el.onclick=()=>{
 press(all('[data-topic]'),el);const k=el.dataset.topic;
 all('[data-model]').forEach(a=>a.hidden=k!=='All'&&!a.dataset.model.includes(k))
});
if($('.contents')){
 const links=all('.contents a'),body=$('.prose');
 const toggle=$('.tocToggle');
 toggle.onclick=()=>{
  const visible=$('.contents').classList.toggle('revealed');
  toggle.setAttribute('aria-expanded',visible);
  $('span',toggle).textContent=visible?'−':'＋';
 };
 const update=()=>{
  const pos=body.getBoundingClientRect();
  $('.reading').style.width=Math.min(100,scrollY/Math.max(1,scrollY+pos.bottom-innerHeight)*100)+'%';
  const active=links.filter(a=>$(a.hash)?.getBoundingClientRect().top<180).at(-1);
  links.forEach(a=>a.classList.toggle('here',active===a))
 };
 addEventListener('scroll',update,{passive:true});update();
 const pics=all('[data-enlarge] img'),d=$('.photoViewer');let at=0;
 function zoom(i){
  at=(i+pics.length)%pics.length;
  const img=$('img',d);img.src=pics[at].src;img.alt=pics[at].alt;
  $('span',d).textContent=(at+1)+' / '+pics.length+' · '+img.alt;
  img.classList.remove('actual');
  if(!d.open)d.showModal()
 }
 pics.forEach((img,i)=>img.parentNode.onclick=()=>zoom(i));
 all('[data-step]').forEach(b=>{b.hidden=pics.length<=1;b.onclick=()=>zoom(at+Number(b.dataset.step))});
 $('img',d).onclick=e=>e.currentTarget.classList.toggle('actual');
 d.onkeydown=e=>{if(e.key==='ArrowLeft'||e.key==='ArrowRight')zoom(at+(e.key==='ArrowLeft'?-1:1))}
}
all('[data-color]').forEach(b=>b.onclick=()=>copy(b.dataset.color));
function pager(target,list,render){
 let page=0;const size=12,prev=$('[data-prev]'),next=$('[data-next]');
 function draw(delta=0){
  const a=list(),max=Math.max(1,Math.ceil(a.length/size));page=delta?Math.max(0,Math.min(max-1,page+delta)):0;
  render(a.slice(page*size,(page+1)*size),a);
  $('.pager span').textContent=(page+1)+' / '+max;prev.disabled=!page;next.disabled=page+1>=max;
  if(delta)target.scrollIntoView({block:'start'})
 }
 prev.onclick=()=>draw(-1);next.onclick=()=>draw(1);draw();return ()=>draw()
}
const norm=s=>s.toLowerCase().replace(/[\s._-]/g,'');
if(!$('#charts'))return;
const data=JSON.parse($('#charts').textContent);
const fmt=(v,n=2)=>Number(v).toLocaleString('en-US',{minimumFractionDigits:n,maximumFractionDigits:n});
function graph(el){
 const name=el.dataset.plot;
 let k=0,j=9;
 const tabs=(labels,active,group='tab')=>`<div class="choices">${labels.map((label,index)=>`<button data-${group}="${index}" aria-pressed="${active===index}">${label}</button>`).join('')}</div>`;
 const bars=(pairs,unit,n=2,hot=-1)=>{
  const max=Math.max(...pairs.map(r=>Number(r[1])),0.001);
  return `<div class="plotunit">${unit}</div>`+pairs.map(([label,v,accent],idx)=>`<div class="seriesbar"><span>${label}</span><div><b class="${idx===hot||accent?'accent':''}" style="width:${100*v/max}%"></b></div><strong>${fmt(v,n)}</strong></div>`).join('')
 };
 const secs=t('秒','seconds');
 function paint(){
  let h='',body='';
  if(name==='speed'){
   h=t('五档输入 · 中位数','Five input sizes · medians');
   body=tabs(t(['解码速度','首段等待'],['Decode','First response']),k)+bars(data.base.map(v=>[v.target_input_tokens,k?v.ttft_median_sec:v.decode_median_tokens_per_sec]),k?'TTFT / s':'tok/s',2,4)
  }
  if(name==='cache'){
   h=t('等待第一个非空片段','Wait for the first nonempty chunk');
   const keys=Object.keys(data.latency);if(k===0&&el.dataset.init!=='1'){k=keys.length-1;el.dataset.init='1'}
   const labels=t(['首次提交','原样重放','末尾追加','中部修改','尾部修改','头部修改','切回项目'],['Fresh','Replay','Append','Middle edit','Tail edit','Head edit','Switch back']);
   body=tabs(keys.map(i=>i+'K'),k)+bars(data.latency[keys[k]].map((x,i)=>[labels[i],x]),'TTFT / s',3,2)
  }
  if(name==='soak'){
   const keys=['mean_decode_tok_per_s','mean_4gpu_w','max_single_gpu_mib','max_gpu_c','requests'];
   h=t('连续负载 · 每十分钟','Continuous load · ten-minute intervals');
   body=tabs(t(['解码','功耗','显存','温度','请求'],['Decode','Power','VRAM','Temp','Requests']),k)+bars(data.soak.map(x=>[x.start_min+'–'+x.end_min_nominal,x[keys[k]]]),['tok/s','W','MiB','°C',t('完成请求','completed')][k],[2,1,0,0,0][k],5)
  }
  if(name==='compute'){
   h=t('四张卡的 GEMM 次数','GEMM counts by GPU');
   body=tabs(['5 min','30 min'],k)+bars(data.tables[10].slice(1).map(r=>[r[0],r[k+3].replaceAll(',','')]),'GEMM',0,2)
  }
  if(name==='qwen'){
   h=t('跨日期 · 两批中位数','Two dates · medians');
   const rows=el.nextElementSibling.querySelectorAll('tbody tr');
   body=tabs(t(['四路写作','四路检索'],['4 writers','4 retrievals']),k)+bars((k?[7,9]:[2,5]).flatMap((row,i)=>[1,2].map(a=>[(i?'FP8 ×2':'FP16')+' · '+(a===1?'11/15':'12/31'),rows[row].cells[a].textContent,a===2])),k?secs:'tok/s',3)
  }
  if(name==='first'){
   h=t('每轮四个请求的首段时间','First response of each request');
   body=tabs(['11/15 · 40','11/15 · 41','12/31 · 40','12/31 · 41'],k)+bars([...el.nextElementSibling.querySelectorAll('tbody tr')[k].cells].slice(1).map((c,i)=>[i===4?t('整轮','Batch'):'#'+(i+1),c.textContent]),secs,2,3)
  }
  if(name==='flow'){
   h=t('两次指定路径与自动组','Forced routes and Auto');
   body=tabs(t(['首段','预填充','整链','CPU 专家'],['First text','Prefill','Full chain','CPU experts']),k)+bars(data.flow.map(r=>[r.run+' / '+r.route,r[['ttft_s','prefill_s','chain_s','cpu_lane_pct'][k]],r.route==='flow']),k===3?'%':secs,k===3?1:3)
  }
  if(name==='compare'){
   h=t('并发写作 · 3 轮中位数','Concurrent writing · three-run medians');
   body=tabs(t(['吞吐','最晚首段','整轮耗时'],['Throughput','Last first text','Batch time']),k)+tabs([1,2,4].map(n=>n+t(' 路',' stream'+(n>1?'s':''))),j===9?2:j,'batch')+bars(data.compare[k][j===9?2:j].map((v,i)=>[['Qwen3.8 ×2','Q4 DFlash2','Q4 MTP 3'][i],v]),k?secs:'tok/s',k?3:2,2)
  }
  if(name==='threshold'){
   h=t('新读长度与首段等待','New tokens vs first response');
   const rows=data.scan,fields=[['F_mean_s','W_mean_s'],['F1_first_s','W1_first_s'],['F2_first_s','W2_first_s']][k];
   const x=i=>(rows[i].n-32)/611*100, y=v=>96-v/20*92;
   const lines=fields.map((f,i)=>`<polyline fill="none" stroke="${i?'#525e5f':'#f55318'}" stroke-width="2.3" vector-effect="non-scaling-stroke" points="${rows.map((r,q)=>x(q)+','+y(r[f])).join(' ')}"/>`).join('');
   body=tabs(t(['均值','首轮','反向'],['Mean','First','Reverse']),k)+`<div class="readout"></div><svg class="scan" viewBox="0 0 100 100" preserveAspectRatio="none" aria-hidden="true">${[4,27,50,73,96].map(v=>`<line x1="0" x2="100" y1="${v}" y2="${v}" stroke="#c2c5bc" vector-effect="non-scaling-stroke"/>`).join('')}${lines}<line class="pin" y1="0" y2="100" stroke="#151819" stroke-dasharray="3 3" vector-effect="non-scaling-stroke"/></svg><div class="axis"><span>32</span><span>643 tokens</span></div><input type="range" aria-label="${t('新读 token 档位','New token count')}" min="0" max="25" value="${j}"><div class="choices">${[32,96,128,160,256,512,642].map(v=>`<button data-n="${v}">${v}</button>`).join('')}</div>`;
   el.innerHTML='<h4>'+h+'</h4>'+body;
   const slider=$('input',el),svg=$('.scan',el);
   slider.oninput=()=>{
    j=+slider.value;
    const r=rows[j];
    $('.readout',el).innerHTML=`<b>${r.n} tokens</b><strong>Flow ${fmt(r[fields[0]],3)} s</strong><span>Windows ${fmt(r[fields[1]],3)} s</span>`;
    slider.setAttribute('aria-valuetext',$('.readout',el).innerText);
    for(const a of ['x1','x2'])$('.pin',el).setAttribute(a,x(j));
    all('[data-n]',el).forEach(b=>b.setAttribute('aria-pressed',b.dataset.n===r.n))
   };
   slider.oninput();
   all('[data-n]',el).forEach(b=>b.onclick=()=>{slider.value=rows.findIndex(r=>r.n===b.dataset.n);slider.oninput()});
   svg.onpointermove=svg.onclick=e=>{
    if(e.type==='pointermove'&&e.pointerType==='touch')return;
    const rect=svg.getBoundingClientRect(),pos=(e.clientX-rect.left)/rect.width*100;
    slider.value=rows.reduce((best,r,i)=>Math.abs(x(i)-pos)<Math.abs(x(best)-pos)?i:best,0);slider.oninput()
   }
  }
  if(name==='estimate'){
   h=t('事后重算 · 22 题总用时','Retrospective estimate · 22 questions');
   const rows=data.scan.filter(r=>r.n<=512);
   body=`<div class="readout"></div><input type="range" min="32" max="512" value="128" aria-label="${t('假设阈值','Assumed threshold')}"><div class="axis"><span>32</span><span>512</span></div>`;
   el.innerHTML='<h4>'+h+'</h4>'+body;
   const slider=$('input',el);
   const totalAt=n=>rows.reduce((a,r)=>a+Number(r[+r.n>=n?'F_mean_s':'W_mean_s']),0);
   const best=Math.min(...rows.map(r=>totalAt(+r.n)));
   slider.oninput=()=>{
    const sum=totalAt(+slider.value);
    $('.readout',el).innerHTML='<b>'+slider.value+' tokens</b><strong>'+fmt(sum,3)+' s</strong><span>Δ '+fmt((sum-best)*1000/rows.length,1)+' ms / '+t('题','query')+'</span>';
    slider.setAttribute('aria-valuetext',$('.readout',el).innerText)
   };slider.oninput()
  }
  if(name==='calibration'){
   h=t('七个独立进程','Seven independent processes');
   body=tabs(t(['总时间','建链','26 档扫描'],['Total','Setup','26-length scan']),k)+bars(data.cal.map(r=>[r.arm==='Z'?t('去历史','No history'):r.arm,r[['all_requests_s','setup_s','scan_s'][k]],['A1','Z'].includes(r.arm)]),secs,3)
  }
  if(!['threshold','estimate'].includes(name))el.innerHTML='<h4>'+h+'</h4>'+body;
  all('[data-tab]',el).forEach(b=>b.onclick=()=>{k=+b.dataset.tab;paint();$('[data-tab="'+k+'"]',el).focus({preventScroll:true})});
  all('[data-batch]',el).forEach(b=>b.onclick=()=>{j=+b.dataset.batch;paint();$('[data-batch="'+j+'"]',el).focus({preventScroll:true})});
 }
 paint()
}
all('[data-plot]').forEach(graph);

if($('#records')){
 const [header,...rows]=data.records.map(l=>l.split(','));
 const labels={Q38:'Qwen3.8',Q35:'Qwen3.5',DS1C:'DeepSeek 1C',DS1D:'DeepSeek 1D',DecFP16:'Qwen3.8 FP16',DecFP8:'Qwen3.8 FP8','Q4-MTP':'Qwen4 MTP','Q4-DF':'Qwen4 DFlash2'};
 const pretty=k=>labels[k]||'Qwen3.8';
 const series=$('#series'),conc=$('#conc'),filter=$('#filter');
 for(const k of new Set(rows.map(r=>r[0])))series.add(new Option(pretty(k)+' / '+k,k));
 for(const k of [...new Set(rows.map(r=>r[4]).filter(Boolean))].sort((a,b)=>a-b))conc.add(new Option(k+t(' 路','×'),k));
 const list=()=>rows.filter(r=>(!series.value||series.value===r[0])&&(!conc.value||conc.value===r[4])&&norm(r.slice(0,4).join(' ')+pretty(r[0])).includes(norm(filter.value)));
 const refresh=pager($('#records'),list,(page,filtered)=>{
  $('#hits').textContent=filtered.length.toLocaleString('en-US')+' / 1,712';
  $('#export').disabled=!filtered.length;
  const tbody=$('#rows');tbody.replaceChildren();
  page.forEach(r=>{
   const tr=tbody.insertRow();
   for(const i of [0,2,3,4,6,7,8,9,10,11,12,13,18]){
    const cell=tr.insertCell(),v=r[i];
    if(i===0){const button=document.createElement('button');button.textContent=v+' ↗';cell.append(button)}
    else cell.textContent=!v?'—':([9,10,11,12,13].includes(i)&&isFinite(+v)?fmt(v,i<12?3:2):v)
   }
   tr.onclick=()=>{
    const dl=$('#record dl');dl.replaceChildren();
    header.forEach((key,i)=>{const name=document.createElement('dt'),v=document.createElement('dd');name.textContent=key;v.textContent=r[i]||'—';dl.append(name,v)});
    $('#record').showModal()
   }
  })
 });
 series.onchange=conc.onchange=filter.oninput=refresh;
 $('#export').onclick=()=>{
  const filtered=list(),a=document.createElement('a');
  a.href=URL.createObjectURL(new Blob([[header,...filtered].map(r=>r.join(',')).join('\r\n')+'\r\n'],{type:'text/csv;charset=utf-8'}));
  a.download='hw03-'+(series.value||'all')+'-'+filtered.length+'.csv';a.click();setTimeout(()=>URL.revokeObjectURL(a.href),1500)
 }
}
})();
