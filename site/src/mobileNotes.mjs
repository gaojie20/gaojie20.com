import {mobileReviews} from './studies.mjs';
import {dest,datasets} from './mobileResearch.mjs';

// The notes have publication dates but no time stamps. Keep the original
// publication sequence within that date and preserve exact review times.
const notes=[
 ['m02b','M02-B','2027-01-02',
 ['首字后切换至高频单核能否缩短生成时间？','比较三大核持续推理与首字后换核，两档输入各重复三轮。另测 Vulkan 分层卸载。','换核后，后续 64 个 token 在六组配对中均耗时更长。两档部分卸载的生成速度也都低于全卸载。该结果限于当前输入长度与设备状态。','在同一工作负载下分离调度开销与持续生成速率。'],
 ['Does switching to the prime core after the first token save time?','Compare three big cores throughout with a switch after the first token over three rounds at two input lengths. Test partial Vulkan offload separately.','The next 64 tokens took longer after the switch in all six pairs. Both partial offloads decoded more slowly than full offload under the tested conditions.','Separate scheduling overhead from sustained generation rate on matched workloads.']],
 ['npu','NPU · TOPS','2027-01-02',
 ['8 TOPS 与 10 TOPS 能否直接用于性能比较？','按频率换算理论峰值，以 M02-B 的单算子耗时作为实测对照。','假设频率从 1,000 MHz 提高到 1,200 MHz，理论吞吐增长 20%。两端取整后得到的 25% 无法代表实机收益。','对照系统可选频率、采样值与各档驻留时间。'],
 ['Can 8 and 10 TOPS ratings predict a performance gain?','Scale theoretical peaks with clock speed and compare with the single-operator timing in M02-B.','A hypothetical increase from 1,000 to 1,200 MHz implies 20% higher throughput. Rounding the endpoints gives 25%, which does not establish a device gain.','Compare available states, sampled frequencies and time in each state.']],
 ['npu-freq','NPU · DVFS','2027-01-02',
 ['采样频率能否反映 AX3596 的最高运行档位？','对六轮共 936 次运算，同时读取离散采样与内核驻留计时。','首轮采样最高为 307.2 MHz，1 GHz 档却累计驻留 32 ms。系统记录未出现 1.2 GHz。驻留档位仍不能独立验证物理时钟。','校对厂商频率字段与内核计时口径。'],
 ['Do frequency samples capture the highest AX3596 state?','Compare discrete readings with kernel residency counters over 936 calls in six rounds.','Samples peaked at 307.2 MHz in round one, yet the kernel recorded 32 ms at 1 GHz. There was no 1.2 GHz state in the records. Residency alone cannot verify the physical clock.','Reconcile vendor frequency fields with kernel timing.']],
 ['npu-ops','NPU · UniLLM','2027-01-02',
 ['UniLLM 中有哪些 NPU 算子线索？','在 MAG1 上对照 UniLLM 算子名称表与 IMG 接口。','查到三个 NNA 算子名及相关接口。静态名称无法证明内置模型运行时调用了哪些算子。','在真实请求期间交叉检查驱动活动与服务进程。'],
 ['What evidence of NPU operators is present in UniLLM?','Inspect the UniLLM operator name table and IMG interfaces on the MAG1.','Three NNA operator names and related interfaces were identified. Static inspection cannot establish which operators execute during inference.','Correlate service activity with driver counters during requests.']],
 ['uniai','UniAI','2027-01-02',
 ['MAG1 上的文档问答如何保留页码证据？','梳理 uniai-lab 的 14 个仓库，并对接口和分页做六项本地检查。','建议由工作站连接模型服务、保留 PDF 页序，手机负责提问和原文回查。该方案依赖网络，尚未验证端到端检索准确率。','用已知答案页的文档核对引用能否准确回到原页。'],
 ['How can document answers on MAG1 retain page citations?','Review 14 uniai-lab repositories and run six local interface and pagination checks.','The proposed workstation preserves PDF page order and connects to the model service. The phone displays answers and source pages. This requires connectivity and retrieval accuracy remains untested.','Validate citation links against documents with known answer pages.']],
 ['m02c','M02-C','2027-01-02',
 ['内置 Qwen2.5 1.5B A16W8 生成文本时，AX3596 是否参与计算？','通过 EDGE_ONLY 发起两轮共十次请求。核对服务进程映射、设备句柄与驱动计数，在文字回调之间取样，并比较请求前后的空闲时段。','写作请求的 4.52 秒采样窗口内，NPU 完成计数增加 1,465，空闲对照增量均为零。这支持 AX3596 参与文本生成。计数覆盖整台设备，无法据此划分各层的计算量。','分别控制输入和输出长度，结合逐算子执行记录，检验完成计数以 84 为公约数的原因。'],
 ['Does the AX3596 participate in text generation with Qwen2.5 1.5B A16W8?','Run ten EDGE_ONLY requests in two sessions. Inspect service mappings and device handles. Compare driver counts between text callbacks with idle intervals around each request.','The NPU completed 1,465 jobs in a 4.52 s window during the writing task. Idle counts were unchanged. This supports AX3596 participation during generation. Device-wide counters cannot attribute work to individual layers.','Vary input and output lengths independently and inspect operator traces to explain the common divisor of 84 across job counts.' ]],
 ['m02d','M02-D','2027-01-02',
 ['驱动任务为何总是 84 的倍数？','独立改变输入和解码长度，以 SDK 日志核对 45 次请求，并在分块边界复测。','新增输入每 64 个 token 分一块。每个输入块和每个解码 token 各对应 84 次任务。五轮累计 20,412 次，45 次预测都与实测一致。','核对每组三项任务与 NNA 算子的关系。'],
 ['Why do driver counts come in multiples of 84?','Vary input and decode lengths and check 45 requests against SDK logs, including block boundaries.','Each 64-token input block and each decoded token accounted for 84 jobs. All 45 predictions matched the 20,412 completions across five sessions.','Check how timing triples relate to named NNA operators.' ]],
 ['m02e','M02-E','2027-01-02',
 ['三项任务对应哪些 NPU 算子？','核对实际加载的 UniLLM 库，按调用栈和驱动计数独立复核。','952 组三项依次对应注意力块、矩阵乘法和前馈网络块。快速采样中 1,079 个区间相符，11 个未决，2 个不一致。','分开测量前馈网络的计算、权重流量与主机等待。'],
 ['Which NPU operators run in each triple?','Check the loaded UniLLM library and compare stack samples with driver counts.','All 952 triples followed attention, matrix multiplication and feed-forward order. Of 1,092 intervals, 1,079 agreed, 11 were undecided and two differed.','Separate feed-forward compute, weight traffic and host waits.']],
 ['npu-app','NPU · APK','2027-01-02',
 ['MAG1 能脱离 FIH 服务运行自训模型吗？','对比普通应用调用内置语音与翻译服务和独立应用经 NNAPI 提交两层量化分类网络的过程。','独立应用向 unisoc-npu 提交 372 次计算，VHA 中断增加 372 次，三个仅枚举设备的对照窗口均为零。另一应用通过 FIH 完成了语音识别和翻译。','在同一 APK 中切换两套自有权重，比较 CPU 与 NPU 的延迟及能耗。'],
 ['Can MAG1 run a custom model without FIH services?','Compare a client of the built-in speech and text services with a standalone two-layer NNAPI classifier.','372 calls to unisoc-npu matched 372 VHA interrupts. Three enumeration controls recorded zero. A separate app used FIH to transcribe and translate speech.','Switch between two weight files in one APK and benchmark latency and energy against CPU.']],
 ['m03a','M03-A','2027-01-02',
 ['MAG1 不调用 FIH，能独立运行 Qwen 吗？','用普通应用加载 Qwen2.5 1.5B，与 FIH 逐题比较，再在同一应用切换 CPU 与 Vulkan。','独立应用完成本机生成和进程重启。首轮两边各答对 4 道客观题，均未通过两道严格 JSON 题。同一短句常驻推理，CPU 平均 2.85 秒，Vulkan 平均 12.21 秒。','拔线断网后复测，约束 JSON 输出，并索取匹配的展锐模型部署工具。'],
 ['Running Qwen on MAG1 without FIH','Compare a local Qwen2.5 1.5B app with FIH on 12 tasks, then switch between CPU and Vulkan in one app.','Local generation survived an app restart. In the pilot both engines passed four objective tasks and failed two strict JSON tasks. The same warm prompt averaged 2.85 s on CPU and 12.21 s on Vulkan.','Retest offline without USB, constrain JSON and obtain matching UNISOC deployment tools.']],
 ['m03a-v021','M03-A · v0.2.1','2027-01-02',
 ['同一个模型，校验输出能纠正哪些错误？','在 MA1 上让独立 CPU 原版、增强版和 FIH 各答 22 题。另用构建后生成的 4 个输入测试歧义和数字。','两次 CPU 推理的模型原文逐题一致。校验后通过数由 14/22 提高到 21/22，FIH 为 7/22。追加测试发现领取被误译成购买。','加入动作与主体核对，用独立题库和断网实测复核。'],
 ['Which errors can output checks fix?','Run baseline CPU, guarded CPU and FIH on 22 prompts, then test four post-build prompts on both CPU paths.','Raw CPU answers matched on all 22 prompts. Checks raised passes from 14 to 21. FIH passed 7. A new prompt exposed a change from collecting tickets to buying them.','Check actions and actors, use independent prompts and verify offline operation.']],
 ['m03a-v03','M03-A · v0.3','2027-01-02',
 ['修正了动作，盲测多答对了几题？','在 MA1 上独立运行两版 CPU 和 FIH。对外部语料的译文隐藏来源再判分，旧题另计。','两版自研盲题均通过 15/18，FIH 通过 13/18。26 道回归题分别通过 24、26 和 10 题。','已补齐 40 次，下一轮核对人物关系、否定范围和单位。'],
 ['Did action checks improve blind translations?','Run both CPU versions and FIH on MA1, mask the source of translations and score regression prompts separately.','Both CPU versions passed 15/18 blind prompts and FIH passed 13. Regression passes were 24, 26 and 10 of 26, respectively.','All 40 follow-up runs are complete. Next, test roles, negation and units.']],
 ['m03a-v04','M03-A · v0.4','2027-01-02',
 ['自研引擎 v0.4 多过 4 题，盲测为何少过 1 题？','52 道题分别运行 v0.3、v0.4 与 FIH。隐藏来源评阅 32 道新盲题，另查 95 组正误样本。','v0.4 修复了三道旧错题和两道人物关系题，却误拦了“兩個小時”的正确译文。独立盲测中 v0.3 通过 28 题，v0.4 与 FIH 各通过 27 题。','换新题验证数词、否定范围与条件关系，加入第二位评阅者。'],
 ['Why did v0.4 gain four passes but lose one on blind prompts?','Compare v0.3, v0.4 and FIH on 52 prompts. Grade 32 fresh prompts with sources hidden and test 95 paired examples separately.','Version 0.4 fixed three past errors and two ownership prompts but held a correct translation of “two hours”. On blind prompts v0.3 passed 28, v0.4 and FIH each passed 27.','Test number words, negation and conditions on new prompts with a second reviewer.']],
 ['m03a-v05','M03-A · v0.5','2027-01-02',
 ['自研引擎 v0.5 多过 11 题，盲测为何持平？','用同一台 MAG1 比较 v0.4、v0.5 与 FIH 的 76 道答卷。另测 207 组正误配对和 384 组格式变化。','v0.5 在 16 道定向题和 12 道旧题上全部通过。48 道独立盲题中，两版自研都通过 33 题，FIH 通过 29 题。新版误拦了 4 份正确译文。','用新盲题验证时间方向和空格容错，同时记录原答、误拦与错放。'],
 ['Why did v0.5 gain 11 passes but tie on blind prompts?','Compare 76 prompts across v0.4, v0.5 and FIH on MAG1, plus 207 contrast pairs and 384 format variants.','Version 0.5 passed all 16 targeted and 12 regression prompts. On 48 blind prompts, both local engines passed 33 and FIH passed 29. Four correct translations were withheld by v0.5.','Test time direction and spacing on fresh prompts. Track raw grades, false holds and errors released.']],
 ['m03a-v06','M03-A · v0.6','2027-01-02',
 ['自研引擎 v0.6 为何在盲测中输给裸模型？','在 MAG1 上独立运行裸模型、v0.5、v0.6 和 FIH。另用 711 组正误配对检查误拦和错放。','v0.6 共通过 78/96，比上版多答对 16 道。独立盲测中裸模型通过 53 道，两版自研均通过 50 道，FIH 通过 41 道。三条正确译文被规则拦下。','用新语料和独立复评验证两个离线候选，检查误拦、错放和转对。'],
 ['Why did the raw model beat v0.6 on blind prompts?','Run the raw baseline, v0.5, v0.6 and FIH on MAG1. Test another 711 contrast pairs offline.','Version 0.6 gained 16 passes to reach 78/96 overall. On 64 blind prompts the raw model passed 53, both policies 50 and FIH 41. Rules withheld three correct translations.','Use fresh data and a second reviewer to test both proposals, false holds and wrong releases.']]
];

export function timeline(en,url,t){
 const files=datasets(t);
 const articles=notes.map(([key,phase,date,zh,english])=>{
  const data=files.find(([k])=>k===(key==='npu'?'m02b':key))[3].filter(([k])=>key!=='npu'||k==='m02b-npu');
  const sources={article:['gaojie20 Lab',phase+' · '+t('研究原文','Study note')+' [EB/OL]',dest(url,key)]};
  for(const [id,label] of data) sources[id]=['gaojie20 Lab',label+' [DS/OL] · hw05-'+id+'.csv','./assets/files/hw05-'+id+'.csv'];
  return {id:'note-'+key,href:dest(url,key),date,phase,zh,english,method:['article'],result:data.map(([id])=>id),sources,topic:'mobile'};
 });
 const reviewed=mobileReviews.map(s=>({...s,href:url(s.id)}));
 // Only the two original reviews predate the manually published series.
 const early=s=>['study-hw05-m01-38','study-hw05-m02-40'].includes(s.id);
 return [...reviewed.filter(early),...articles,...reviewed.filter(s=>!early(s))]
  .sort((a,b)=>a.date.slice(0,10).localeCompare(b.date.slice(0,10))).reverse();
}
