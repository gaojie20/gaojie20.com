// Destination order is shared by the platform navigation and the phone menu.
export const tracks = [
 ['hw05','研究总览','Overview'],
 ['hw05-m02','CPU / GPU','CPU / GPU'],
 ['hw05-m02c','NPU','NPU'],
 ['hw05-uniai','UniAI','UniAI']
];
export const topics = [
 ['m01',1,'M01','绑核','CPU affinity'],
 ['m02',1,'M02','推理基线','Baseline'],
 ['m02b',1,'M02-B','分段推理','Split inference'],
 ['m03a',1,'M03-A','独立应用','Local app'],
 ['m03a-v021',1,'v0.2.1','输出校验','Output checks'],
 ['m03a-v03',1,'v0.3','动作盲测','Action tests'],
 ['m03a-v04',1,'v0.4','语义冲突','Role checks'],
 ['m03a-v05',1,'v0.5','条件逻辑','Conditions'],
 ['m03a-v06',1,'v0.6','泛化能力','Generalization'],
 ['m02c',2,'M02-C','A16W8','A16W8'],
 ['m02d',2,'M02-D','84 次任务','84 jobs'],
 ['m02e',2,'M02-E','归因','Attribution'],
 ['npu-app',2,'APK','自训模型','Custom model'],
 ['npu-freq',2,'','频率','Clocks'],
 ['npu-ops',2,'','算子','Operators'],
 ['npu',2,'','规格','Specs'],
 ['uniai',3,'UniAI','应用评估','Applications']
];
export const dest=(url,key)=>key==='m01'?url('hw05')+'#m01':url('hw05-'+key);
export const phases=topics.filter(([,group,phase])=>phase.startsWith('M'));

export function datasets(t){
 return [
 ['m03a-v06',t('自研引擎 v0.6','Local engine v0.6'),t('96 题 · 384 次实测 · 711 组正误配对','96 prompts · 384 runs · 711 contrast pairs'),[['m03a-v06',t('四路对比','Trials')],['m03a-v06-effect',t('同原答复放','Replay')],['m03a-v06-pairs',t('正误配对','Pairs')]]],
 ['m03a-v05',t('自研引擎 v0.5','Local engine v0.5'),t('76 题 · 228 次实测 · 207 组反例 · 384 组变体','76 prompts · 228 trials · 207 pairs · 384 variants'),[['m03a-v05',t('实测','Trials')],['m03a-v05-effect',t('原答判分','Raw grades')],['m03a-v05-pairs',t('正误配对','Pairs')],['m03a-v05-variants',t('格式变化','Variants')]]],
 ['m03a-v04',t('自研引擎 v0.4','Semantic checks v0.4'),t('52 题 · 156 次实测 · 95 组反例','52 prompts · 156 trials · 95 pairs'),[['m03a-v04',t('实测','Trials')],['m03a-v04-pairs',t('正误配对','Pairs')]]],
 ['m03a-v03',t('自研引擎 v0.3','Action checks v0.3'),t('44 题 · 132 次推理 · 133 张实机图','44 prompts · 132 runs · 133 screenshots'),[['m03a-v03',t('实测','Trials')],['m03a-v03-followup',t('补测','Follow-up')],['m03a-v03-history',t('旧题复放','Replay')]]],
 ['m03a-v021',t('自研引擎 v0.2.1','Guard v0.2.1'),t('22 题三路对照 · 4 题追加 · 79 张原图','22 prompts · 4 extra prompts · 79 screenshots'),[['m03a-v021',t('逐题','Trials')],['m03a-v021-extra',t('追加','Extra')]]],
 ['m03a',t('独立引擎与 FIH 逐题对照','Local Qwen versus FIH'),t('12 道同题 · 48 次交叉复测 · 同包 CPU 与 Vulkan','12 prompts · 48 crossover trials · CPU and Vulkan'),[['m03a',t('记录','Log')],['m03a-fixed',t('同题','Pairs')],['m03a-vulkan','Vulkan'],['m03a-cross',t('复测','Repeat')]]],
 ['m01',t('CPU 绑核与 INT8 点积','CPU affinity and INT8 dot products'),'GMAC/s · 8 KiB / 64 MiB',[['m01',t('逐轮','Trials')]]],
 ['m02',t('Qwen2.5 1.5B 推理基线','Qwen2.5 1.5B baseline'),t('首字延迟 · 解码速率 · 总耗时','TTFT · Decode rate · Total time'),[['m02',t('请求','Requests')]]],
 ['m02b',t('换核与 GPU 分层卸载','Core switching and GPU offload'),t('分段耗时 · Vulkan · NPU 投影','Stage times · Vulkan · NPU projection'),[['m02b','CPU / GPU'],['m02b-npu','NPU']]],
 ['m02c',t('A16W8 生成时段','A16W8 text generation'),t('首次文字回调 · NPU 完成计数','First text callback · NPU job count'),[['m02c',t('请求','Requests')],['m02c-trace',t('采样','Trace')]]],
 ['m02d',t('84 次任务的计数公式','The 84-job formula'),t('45 次请求 · 三项周期','45 requests · Timing triples'),[['m02d',t('请求','Requests')],['m02d-jobs',t('逐项','Timings')]]],
 ['m02e',t('三项任务的算子归因','Mapping jobs to operators'),t('952 组三项 · 1,092 个区间','952 triples · 1,092 intervals'),[['m02e',t('请求','Requests')],['m02e-jobs',t('计时','Timings')],['m02e-vote',t('区间','Intervals')]]],
 ['npu-app',t('自训模型与 FIH 服务','Custom model and FIH services'),t('9 个窗口 · 12 轮推理 · 4 次翻译','9 windows · 12 rounds · 4 translations'),[['npu-app',t('窗口','Windows')],['npu-app-rounds',t('逐轮','Rounds')],['npu-app-fih','FIH']]],
 ['npu-freq',t('AX3596 频率与驻留时间','AX3596 frequency and residency'),t('六轮 · 936 次运算','Six rounds · 936 calls'),[['npu-freq',t('汇总','Summary')],['npu-freq-calls',t('调用','Calls')],['npu-freq-samples',t('采样','Samples')],['npu-freq-states',t('驻留','States')]]],
 ['npu-ops',t('UniLLM 算子核对','UniLLM operator inspection'),t('三个 NNA 算子名','Three NNA operator names'),[['npu-ops',t('算子','Operators')]]],
 ['uniai',t('UniAI 应用评估','UniAI application review'),t('14 个仓库 · 六项本地检查','14 repositories · Six local checks'),[['uniai-checks',t('检查','Checks')]]]
 ];
}

export function protocol(t){
 return [
 [t('CPU 绑核','CPU affinity'),t('小核能否提高点积吞吐？','Do little cores improve dot-product throughput?'),t('七组绑核分别重复读取 8 KiB 或分段扫描 64 MiB。','Compare seven core sets with 8 KiB reuse and a split 64 MiB scan.'),t('分工作集报告七轮中位数和逐轮胜次，核对线程与计算结果。','Check affinity and arithmetic, then report medians and paired wins over seven rounds by working set.')],
 [t('模型推理','Model inference'),t('首字更早，整段回答也会更快吗？','Does earlier first output shorten the entire response?'),t('比较 Qwen2.5 1.5B 的 CPU、Vulkan 和换核方案，另查内置 A16W8 的 NPU 活动。','Compare CPU, Vulkan and split inference with Qwen2.5 1.5B. Check NPU activity separately for A16W8.'),t('同输入长度下核对输出与总耗时。厂商回调和 GGUF 分词结果分开报告。','Check output and total time at matched input lengths. Keep vendor callbacks separate from GGUF token metrics.')],
 [t('异构后端','Compute backends'),t('哪些计算实际进入 NPU？','Which operations reach the NPU?'),t('对齐算子执行、设备计数和文本回调，设置空闲对照。','Align operator traces with device counters and text callbacks against idle controls.'),t('只有可定位到算子的执行记录才能用于分层归因。','Require execution records tied to operators before attributing layers.')],
 [t('并发与争用','Concurrency'),t('并发是否抵消单请求收益？','Does contention erase single-request gains?'),t('固定请求集，改变并发度，分别计入排队与执行时间。','Vary concurrency for a fixed request set and measure queue and execution times separately.'),t('以相同正确性要求对照完成率、延迟分布与吞吐。','Compare completion, latency distributions and throughput under the same accuracy criterion.')],
 [t('持续负载','Sustained load'),t('短时收益能维持多久？','How long do short-run gains persist?'),t('循环相同任务，同步记录温度、频率与响应时间。','Repeat the workload while logging temperature, clocks and response times.'),t('按时间窗口比较初始和稳态表现，注明温控条件。','Compare initial and steady-state windows with thermal conditions documented.')],
 [t('能效','Energy efficiency'),t('哪种路径完成同一任务耗能更少？','Which path uses less energy for the same task?'),t('固定输入与输出要求，记录整机能耗和空闲基线。','Hold inputs and output criteria fixed. Record device energy and an idle baseline.'),t('按有效完成的任务归一化能耗，说明测量范围与误差。','Normalize by successfully completed tasks and report measurement scope and uncertainty.')]
 ];
}
