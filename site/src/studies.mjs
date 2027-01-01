// Test chronology is distinct from the publication dates of the original notes.
// Entries with day precision follow the documented order within their batch.
export const control='https://github.com/gaojie20/lab-control/';
export const source=(en,url)=>{
 const t=(a,b)=>en?b:a,repo='https://github.com/',maya=repo+'mw00/MayaEngine',data='./assets/files/';
 const csv=(name,zh,eng)=>['gaojie20 Lab',t(zh,eng)+' [DS/OL]. 2027-01-01. CSV',data+name+'.csv'];
 const note=(id,title)=>['gaojie20 Lab','LAB NOTE '+id+'. '+title+' [EB/OL]. 2027-01-01',url(id)];
 return {
  ...Object.fromEntries(reviews.filter(e=>e.measurements).map(e=>['evidence-'+e.key,
    ['gaojie20 Lab',t('复核数据摘要','Review evidence')+' [DS/OL]. '+e.date+', '+e.key,
     'https://github.com/gaojie20/gaojie20.com/blob/main/site/src/hw03-progress.json']])),
  ...Object.fromEntries(mobileReviews.flatMap(({review:e})=>[
    [e.key+'-source',['gaojie20 Lab',e.phase+' · '+t('测试记录','Test protocol')+' [EB/OL]',url(e.file==='hw05-m02.csv'?'hw05-m02':'hw05')+(e.file==='hw05-m01.csv'?'#m01':e.file?'':'#reports')]],
    [e.key+'-data',['gaojie20 Lab',e.phase+' · '+t('复核数据','Review data')+' [DS/OL]. '+e.date.slice(0,10)+(e.file?' · CSV':''),e.file?data+e.file:'https://github.com/gaojie20/gaojie20.com/blob/main/site/src/hw05-progress.json']]
  ])),
  maya:['mw00','MayaEngine [CP/OL]. v1.2.48',maya],
  code:['mw00','MayaEngine. ds4_model.cu, L30366–30513 [CP/OL]. 580ba5b',maya+'/blob/580ba5b5aeb9c1d21c952ab5e4ce896f2374d0a8/src/ds4/ds4_model.cu#L30366-L30513'],
  ds:['DeepSeek','DeepSeek AI [EB/OL]. GitHub',repo+'deepseek-ai'],
  weight:['AtomicChat','DeepSeek-V4.1-Flash-1214-Uncensored-GSQ-RCO-GGUF [DS/OL]. IQ2_XXS Mixed','https://huggingface.co/AtomicChat/DeepSeek-V4.1-Flash-1214-Uncensored-GSQ-RCO-GGUF'],
  qwen:['Qwen Team','Qwen [EB/OL]. GitHub',repo+'QwenLM'],
  vllm:['vLLM Project','vLLM [CP/OL]. GitHub',repo+'vllm-project/vllm'],
  llama:['ggml-org','llama.cpp [CP/OL]. GitHub',repo+'ggml-org/llama.cpp'],
  unlock:['physicsdolphin','nv-uefi-unlocker [CP/OL]. v2.3.0-rc7',repo+'physicsdolphin/nv-uefi-unlocker/releases/tag/v2.3.0-rc7'],
  plan:['gaojie20 Lab',t('HW-03 优化计划与验收条件','HW-03 protocol and acceptance criteria')+' [EB/OL]. 2027-01-01',url('index')+'#plan'],
  phase:['gaojie20 Lab',t('DeepSeek 分阶段验收','DeepSeek phase results')+' [DS/OL]. 2027-01-01',url('lab')+'#deepseek'],
  qdata:['gaojie20 Lab',t('Qwen 多版本部署与计时','Qwen deployments and timings')+' [DS/OL]. 2026-03 – 2026-12',url('lab')+'#qwen'],
  qrun:csv('waves','并发整轮记录','Concurrent runs'),
  first:note('001',t('四卡推理基线','Inference baseline')),
  cache:note('002',t('缓存与连续负载','Caching and sustained load')),
  hardware:note('003',t('逐卡验证及跨日期比较','Per-card checks and cross-date comparison')),
  forced:note('004',t('固定追加量下的路径对照','Controlled path comparison')),
  sweep:note('005',t('预填充阈值与校准隔离','Prefill threshold and calibration history')),
  base:csv('hw03-phase1c-baseline','五档输入基线','Five input lengths'),
  soak:csv('hw03-phase1d-soak','连续负载分段统计','Continuous load by interval'),
  reuse:csv('hw03-phase1d-cache','重放与追加','Replay and append'),
  pair:csv('study-pairs','A0 与 A2 初筛','A0 and A2 pilot'),
  l1:csv('study-l1','单种子追加路径','Single-seed append routes'),
  flow:csv('hw03-flow','固定路径对照','Forced paths'),
  threshold:csv('hw03-threshold','新读长度扫描','New-token sweep'),
  direct:['gaojie20 Lab',t('五组直接选路汇总','Five routing policies')+' [DS/OL]. 2027-01-02. CSV',data+'direct.csv'],
  paired:['gaojie20 Lab',t('两轮逐题首段与预填充计时','Paired first-response and prefill times')+' [DS/OL]. 2027-01-02. CSV',data+'paired.csv'],
  marks:['mw00','MayaEngine. ds4_marks.hpp, L98–130 [CP/OL]. 580ba5b',maya+'/blob/580ba5b5aeb9c1d21c952ab5e4ce896f2374d0a8/src/ds4/ds4_marks.hpp#L98-L130'],
  ring:['mw00','MayaEngine. ds4_model.cu, L8494–8542 [CP/OL]. 580ba5b',maya+'/blob/580ba5b5aeb9c1d21c952ab5e4ce896f2374d0a8/src/ds4/ds4_model.cu#L8494-L8542'],
  cal:csv('hw03-calibration','校准历史对照','Calibration history')
 }
};
const D=(id,phase,date,method,result,zh,english,topic='ds')=>({id:'study-'+id,phase,date,method,result,zh,english,topic});
export const studies=[
 D('build','1A','2026-12-31 20:41–21:02',['maya'],['phase'],[
 'Maya 在 Turing 架构上的构建验证',
 '采用 CUDA 12.8 构建 Maya 1.2.48，检查编译产物是否包含计算能力 7.5 的设备代码。',
 '编译与链接耗时 13 分 18 秒，识别到 13 个 SM75 设备 ELF。此结果只验证了构建目标，未检验实际推理。',
 '核对量化权重、分片完整性与主机可用内存。'],[
 'Building Maya for Turing GPUs',
 'Maya 1.2.48 was built with CUDA 12.8. The binaries were inspected for compute capability 7.5.',
 'Compilation and linking took 13 min 18 s. Thirteen SM75 device ELF objects were identified. This verifies the build target only.',
 'Check quantization, shard integrity and available memory.']),
 D('weights','1B','2026-12-31 21:38 – 01-01 02:26',['weight','maya'],['phase'],[
 '分层推理的权重容量与静态校验',
 '核对 AtomicChat GGUF 分片及张量类型，记录主体混合量化 IQ2_XXS 和 Engram 的 IQ4_NL 设置。',
 '7 个分片均已核对，总量 231.891 GiB，超过四卡显存容量。原服务连续性记录不完整，本阶段仅部分通过。',
 '采用 GPU、主存与存储分层加载，测量启动开销与首段延迟。'],[
 'Weight capacity and integrity checks for tiered inference',
 'The AtomicChat GGUF shards and tensor types were checked for mixed IQ2_XXS weights and IQ4_NL Engram tensors.',
 'All seven shards were verified. Their combined size of 231.891 GiB exceeds total VRAM. Gaps in service continuity records limit acceptance.',
 'Measure startup and first response with GPU, host memory and storage tiers.']),
 D('baseline','1C','2027-01-01',['maya','first'],['base'],[
 '输入长度与首段延迟的关系',
 '在 TP1、14 个 CPU 线程和 32,768 上下文上限下，设置 512 至 29,000 token 五档输入，共 11 次新请求。',
 '512 与 8,192 token 档的首段延迟中位数为 3.26 和 24.36 秒。29,000 档仅 1 次，等待 45.44 秒，输出 10 token，不能据此估计持续解码能力。',
 '对固定材料分别执行重放、追加与局部改写。'],[
 'Input length and time to first response',
 'Eleven fresh requests covered five lengths from 512 to 29,000 tokens with TP1, 14 CPU threads and a 32,768-token context limit.',
 'Median first response was 3.26 s at 512 tokens and 24.36 s at 8,192. The single 29,000-token run returned ten tokens after 45.44 s, too few to estimate sustained decoding.',
 'Compare replay, appending and partial edits on fixed inputs.']),
 D('cache','1D','2027-01-01',['cache'],['reuse','soak'],[
 '前缀缓存与连续负载下的有效输出',
 '以 2K 至 28K 材料比较首次提交、原样重放与末尾追加，各取三次中位数。另连续运行 3,615.19 秒。',
 '28K 档重放与追加首段分别为 0.067 和 47.227 秒。连续负载完成 175 次请求，输出 38,038 token，按总时长折算为 10.52 tok/s。身份核对通过 62/65，传输完成率不能代表答案正确率。',
 '逐次核对追加请求的复用边界及缓存保存时机。'],[
 'Prefix reuse and output rate under sustained load',
 'Fresh, replayed and appended prompts from 2K to 28K were compared by three-run medians. A separate load test ran for 3,615.19 s.',
 'At 28K, replay and append took 0.067 and 47.227 s to first response. The 175 completed requests returned 38,038 tokens, or 10.52 tok/s including waits. Identity checks passed in 62 of 65 cases.',
 'Inspect reusable prefix boundaries and the timing of cache writes.']),
 D('audit','2A-0','2027-01-01',['cache','maya'],['reuse'],[
 '追加请求中缓存复用失效的回顾性分析',
 '对 1D 阶段的 15 次同消息追加与 15 次原样重放进行日志复核，不增加独立样本。',
 '追加仅 2 次复用，13 次在本轮预填充时才保存共同起点。原样重放均只需新读末位。保存时机可能影响复用，尚缺少反事实对照。',
 '在 8K 和 16K 输入下配对比较默认策略 A0 与候选策略 A2。'],[
 'A retrospective analysis of prefix reuse failures',
 'Logs from 15 same-message appends and 15 exact replays in phase 1D were reviewed. These are reused observations.',
 'Only two appends reused the prefix. Thirteen saved a shared checkpoint during the current prefill. Exact replay required one new token in all cases. Checkpoint timing remains a hypothesis.',
 'Pair default A0 and candidate A2 at 8K and 16K.']),
 D('pairs','2A-1','2027-01-01 16:39–16:57',['plan'],['pair'],[
 '尾部缓存策略的配对初筛',
 '在 8K、16K 各按两个种子配对，比较首次请求与追加请求的合计耗时。A2 首次启动失败后补测。',
 'A0 至 A2 的整链耗时中位数在 8K 从 25.17 增至 30.35 秒，在 16K 从 52.39 降至 46.08 秒。选路不一致且补测前缓存状态未知，保留 A0。',
 '控制新读长度并记录实际预填充路径，暂缓扩大样本。'],[
 'Paired pilot of tail-cache policies',
 'Two seeds at each of 8K and 16K paired initial and appended requests. A2 was rerun after a startup failure.',
 'Median chain time rose from 25.17 to 30.35 s at 8K and fell from 52.39 to 46.08 s at 16K. Routes differed and prior cache state was unknown on rerun. A0 was retained.',
 'Fix the new-token count and record the actual prefill route before expanding the sample.']),
 D('l1','2A-2 · L1','2027-01-01 20:57–21:14',['maya'],['l1'],[
 '固定新读量下的路径分化',
 '在默认策略下使用一个 8K 种子构造四条请求链，改变首次长度与重放条件。每次追加均新读 642 token。',
 '22 次短答均符合预期。Flow 首段为 4.121 秒，Windows 两次有效值为 14.879、14.775 秒。L02 的墙钟计时异常，不纳入比较。单种子观察不能确定因果。',
 '固定输入与历史状态，显式指定两条路径并保留自动对照。'],[
 'Route divergence at a fixed new-token count',
 'Four request chains varied initial length and replay with one 8K seed under A0. Each append processed 642 new tokens.',
 'All 22 short answers matched expectations. Flow took 4.121 s. Two valid Windows measurements took 14.879 and 14.775 s. L02 was excluded for a clock anomaly. A single seed cannot establish causality.',
 'Force both paths under matched inputs and retain an automatic control.']),
 D('flow','2A-2 · P0','2027-01-01 21:58–22:17',['forced','code'],['flow'],[
 '642 token 追加任务的预填充路径对照',
 '固定复用 7,693 token、新读 642 token，按 Flow、Windows、自动、Windows、Flow 的顺序执行五条链。仅汇总两次指定路径的均值。',
 'Flow 和 Windows 的平均首段延迟分别为 4.170 与 15.264 秒，整链耗时为 25.689 与 36.302 秒。自动组选择 Windows。部分运行的专家布局不同，结论限于本次输入。',
 '扩大新读长度范围，分离路径选择与历史校准的影响。'],[
 'Prefill routes for a 642-token append',
 'Five runs reused 7,693 tokens and processed 642 new tokens in Flow, Windows, Auto, Windows, Flow order. Means include only the two forced trials per route.',
 'Mean first response was 4.170 s for Flow and 15.264 s for Windows. Total chain times were 25.689 and 36.302 s. Auto chose Windows. Expert placement varied across runs, limiting generalization.',
 'Sweep input lengths and isolate the effect of calibration history.']),
 D('scan','2A-2 · P1','2027-01-01 22:30–23:04',['code','sweep'],['threshold','cal'],[
 '新读长度对预填充路径选择的影响',
 '在 32–643 token 之间设置 26 档，运行七组独立进程。两条指定路径各正反序测试一次，另比较保留与移除历史校准的自动组。',
 '198 次短答均正确。32 token 时 Windows 首段平均用时 0.606 秒，Flow 为 1.597 秒。仅对 32–512 范围内的 22 题等权重算，阈值 113–127 并列最短，合计 54.401 秒。该区间未逐点实测，W1 初始专家布局也不同。',
 '保留 A0 和历史校准。完成链路风险复核后，固定专家布局，优先比较 128 与自动选路，加入 96 和 160 作为邻近对照。'],[
 'Effect of new-token count on prefill routing',
 'Seven independent processes covered 26 lengths from 32 to 643 tokens. Forced routes were tested in opposing orders. Auto was tested with and without calibration history.',
 'All 198 short answers were correct. At 32 tokens, Windows averaged 0.606 s to first response and Flow 1.597 s. Equal-weight replay of 22 cases up to 512 tokens yielded a tied minimum of 54.401 s for thresholds 113–127. These cutoffs were not tested individually. W1 started with different expert placement.',
 'Retain A0 and calibration history. After link review, compare 128 against Auto under matched placement, with 96 and 160 as adjacent controls.']),
 D('direct','2A-2 · P1','2027-01-02 00:13–00:49',['sweep','code','ring','marks'],['direct','paired'],[
 "DeepSeek 固定在 128 token 切换，会比自动选路快吗？",
 "同一台四卡 HW-03 依次运行 160、自动、128、512、96。每组独立启动，模型、初始专家布局、历史校准副本和三道预热题一致。固定阈值按引擎分段生效。计划每组用相同的 7693-token 前缀做两轮各 26 道短题，第二轮换题并反序。最后重放一次 8K 原文和末尾追加。",
 "共完成 281 次请求，280 次答对。96 组在第二轮新读 112 token 时答错，按计划停止，末两题逐层记录不全。五组共有 45 题，含错题的平均首段以自动组最短（2.198 秒），只看逐层记录完整的 43 题排名不变。四个完整组中，自动组在 52 题中有 50 题比 128 快，平均首段为 2.136 秒，128 为 2.697 秒。两组有 41 题的路由、Flow 分段和窗口计数相同，仍全部由自动组领先。计入建链和追加后，两组全程分别为 217.235 和 217.082 秒。原文追加都新读 642 token，自动组拆为 130＋512，128 组整段读完。每组只启动一个有效进程，无法分离缓存、测速和顺序的影响。首次装载因监控超时中止，没有产生请求，恢复服务并复验监控后从头测量。",
 "保留自动选路和历史校准。下一次对调启动顺序，控制建链路径和尾部恢复点，核对相同选路下的专家驻留差异。"],[
 "Does a fixed 128-token cutoff beat automatic routing?",
 "HW-03 ran 160, Auto, 128, 512 and 96 in separate processes. All used the same model, initial expert placement, calibration snapshot and three warm-up prompts. Cutoffs apply to individual prefill segments. The protocol specified two passes of 26 prompts sharing 7,693 tokens, with new questions in reverse order on pass two. An 8K document and one append followed.",
 "Of 281 requests, 280 were correct. Policy 96 stopped on an incorrect 112-token case in pass two. Its last two traces were incomplete. Auto led on 45 common prompts including the error (2.198 s), with rankings unchanged on 43 fully traced prompts. Auto beat 128 on 50 of 52 prompts, averaging 2.136 s to first response against 2.697 s. Auto also won all 41 pairs with matching routes, Flow segments and window counts. With setup and append included, elapsed times were 217.235 and 217.082 s respectively. Both read 642 tokens on the append. Auto split them into 130 and 512, while 128 read one segment. One completed process per policy leaves cache state, startup measurements and run order confounded. A monitoring timeout interrupted the first load before any request. We restored service and rechecked monitoring before restarting the comparison.",
 "Keep automatic routing and calibration history. Reverse the launch order and control the setup path and tail restore point to compare expert residency on matched routes."]),
 D('q35','Qwen3.5 · 35B-A3B','2026-03',['llama','qwen'],['qdata'],[
 'Qwen3.5 的历史推理计时',
 '复核 llama.cpp 的 93 组引擎计时。权重采用 Q4_K Medium，上下文上限为 32,768。',
 '预填充和解码中位数分别为 855.89 和 64.60 tok/s。提示材料、客户端首段时间与答案评分不完整，不纳入跨版本排名。',
 '固定任务材料，同时记录客户端延迟、吞吐量和答案正确性。'],[
 'Historical inference timings for Qwen3.5',
 'The analysis covers 93 llama.cpp engine timings with Q4_K Medium weights and a 32,768-token context limit.',
 'Median prefill and decoding rates were 855.89 and 64.60 tok/s. Prompts, client latency and accuracy were not consistently recorded. The series is excluded from cross-version rankings.',
 'Use common prompts with client latency, throughput and answer checks.'],'q'),
 D('q38','Qwen3.8 · 27B','2026-11-03',['qwen','vllm'],['qdata'],[
 '四卡 FP16 推理服务的部署基线',
 '以 vLLM 加载 BF16 权重并转为 FP16。采用 TP2 × PP2、单并发和 Eager 执行，关闭推测解码。',
 '四卡服务通过基础生成验证。该记录用于确定后续对照配置，未完成长稳验收。',
 '在独立批次下比较四卡单实例与两组双卡实例。'],[
 'A four-GPU FP16 deployment baseline',
 'vLLM converted BF16 weights to FP16 at load time. A single stream ran on TP2 × PP2 in eager mode without speculative decoding.',
 'Basic generation succeeded on all four GPUs. The run established a configuration baseline. Sustained stability was not evaluated.',
 'Compare one four-GPU instance with two independent GPU pairs.'],'q'),
 D('pairs-q','Qwen3.8 · FP8','2026-11-15',['vllm','hardware'],['qdata','qrun'],[
 '双实例部署对并发写作的影响',
 '比较四卡 FP16 单实例与两组双卡 FP8 权重、FP16 计算及 MTP 4 的部署。按相同并发数比较整轮吞吐量。',
 '四路写作合计吞吐由 99.952 增至 213.728 tok/s，单路由 61.805 降至 55.781 tok/s。实例数、精度和解码配置同时变化，不能独立估计量化收益。',
 '复测并发写作与长文检索，同时核查每个请求的首段延迟。'],[
 'Concurrent writing with two independent instances',
 'One FP16 instance was compared with two GPU pairs using FP8 weights, FP16 arithmetic and MTP 4. Batch throughput was compared at matched concurrency.',
 'Four-stream throughput rose from 99.952 to 213.728 tok/s. Single-stream throughput fell from 61.805 to 55.781 tok/s. Precision, instance count and decoding changed together.',
 'Repeat concurrent writing and long retrieval with per-request first response measurements.'],'q'),
 D('qcheck','Qwen3.8 · 27B','2026-12-31',['hardware','unlock'],['qdata'],[
 'GPU 计算单元变更前后的跨日期复测',
 '配对 11 月 15 日和 12 月 31 日两批同类 vLLM 任务，复核四卡计算单元和逐请求首段时间。',
 'FP16 四路检索整轮中位耗时由 55.215 降至 48.942 秒，双实例四路写作吞吐由 213.728 降至 206.968 tok/s。两批相隔 46 天，不能归因于计算单元变更。',
 '在相同软件、频率与缓存条件下设计基线、变更与回退三组复验。'],[
 'Cross-date replication after a GPU configuration change',
 'Comparable vLLM tasks on 15 November and 31 December were matched. Per-device compute units and first response times were checked.',
 'Median FP16 four-way retrieval time fell from 55.215 to 48.942 s. Dual-instance concurrent writing fell from 213.728 to 206.968 tok/s. The 46-day interval precludes attribution to the hardware change.',
 'Repeat baseline, intervention and reversal under matched software, clocks and cache state.'],'q'),
 D('q4','Qwen4 · 35B-A3B','2026-12-31',['vllm','qwen'],['qdata','qrun'],[
 'Qwen4 两种解码配置与 Qwen3.8 的并发对照',
 '中文写作设置单、双、四路请求，每档三轮，取合计吞吐中位数。代码另按 155 个用例评分。',
 '单路 DFlash2 为 160.82 tok/s，四路 MTP 3 为 306.62 tok/s。MTP 3、Qwen3.8 双实例和 DFlash2 分别通过 125、124、94 个用例。DFlash2 同时运行两路，四路数据包含排队。',
 '先保留 Qwen3.8 日常服务。待 DeepSeek 稳定性复核完成后，使用独立留出任务比较首次通过率与完成耗时。'],[
 'Qwen4 decoding configurations compared with Qwen3.8',
 'One, two and four Chinese writing requests were tested in three rounds per setting. Aggregate throughput is the median. Code was evaluated against 155 cases.',
 'DFlash2 reached 160.82 tok/s for one stream. MTP 3 reached 306.62 tok/s across four. MTP 3, dual Qwen3.8 and DFlash2 passed 125, 124 and 94 cases. DFlash2 served two at once, so four-request results include queue time.',
 'Retain Qwen3.8 for routine use. After DeepSeek stability review, compare first-pass success and time to completion on held-out tasks.'],'q'),
];

// HW03 AI reviews
import progress from './hw03-progress.json' with {type:'json'};
const reviews=Object.values(progress).filter(e=>e.state).sort((a,b)=>a.date.localeCompare(b.date));
for(const e of reviews){
 const row=D(e.key,e.phase,e.date,e.methodRefs,e.resultRefs,e.zh.slice(0,4),e.en.slice(0,4),e.topic);
 studies.push({...row,review:e});
}
studies.sort((a,b)=>a.topic.localeCompare(b.topic)||a.date.slice(0,16).localeCompare(b.date.slice(0,16)));

// HW05 mobile studies
import mobileProgress from './hw05-progress.json' with {type:'json'};
export const mobileReviews=Object.values(mobileProgress.reports)
 .sort((a,b)=>a.date.localeCompare(b.date)||a.key.localeCompare(b.key))
 .map(e=>({...D(e.key,e.stage,e.date,[e.key+'-source'],[e.key+'-data'],e.zh.slice(0,4),e.en.slice(0,4),'mobile'),review:e}));
studies.push(...mobileReviews);
