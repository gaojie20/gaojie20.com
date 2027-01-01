export const agenda=(q,en)=>{
const t=(zh,eng)=>en?eng:zh;
return q?[
 ['01','3.5',t('计时归档','Timing archive'),t('提取 93 组引擎计时，标记缺失的任务条件。','Identify missing task conditions in 93 engine timings.')],
 ['02','3.8',t('部署基线','Serving baseline'),t('建立 FP16 参照，比较双卡实例与四卡单实例。','Establish FP16 control and compare two GPU pairs with a single four-GPU instance.')],
 ['03','4',t('解码对照','Decoder comparison'),t('分别评估单路、并发、检索与代码通过率，保留排队时间。','Separate writing, concurrency, retrieval and code accuracy. Include queue time.')],
 ['04','3A',t('独立留出集','Held-out tasks'),t('待 DeepSeek 长稳复核后，按相同任务比较四种部署的首次通过率、返工次数和完成时间。','After DeepSeek stability review, compare four deployments on first-pass success, retries and completion time.',),16],
]:[
 ['P0','2A-2',t('指定路径对照','Forced prefill routes'),t('固定新读 642 token，比较两条指定路径与自动组。专家布局有差异。','Compare both forced routes with Auto at 642 new tokens. Placement varied.'),17],
 ['P1','2A-2',t('阈值与历史校准','Threshold and calibration'),t('26 档扫描已复核。加入 513 token 后，最低区间未变。下一步在相同布局和预热条件下实测 128 与自动组。','The 26-length sweep was reviewed. Adding 513 tokens left the minimum range unchanged. Next, compare 128 with Auto under matched placement and warm-up.'),30],
 ['P2','2A-3',t('缓存恢复与正确性','Cache restoration'),t('选路基线确定后复测 8K、16K 追加，检查改写、取消和跨会话污染。','Once routing is fixed, retest appends at 8K and 16K, edits, cancellation and session isolation.'),18],
 ['P2','2B',t('专家缓存与分层','Expert placement'),t('以 14 线程为基线，对照 10、12、16、18 线程。分开调整专家缓存和显存分配，每档至少三次。','Compare 10, 12, 16 and 18 threads against 14. Vary cache and VRAM allocation separately, with at least three trials each.'),19],
 ['P2','2C',t('推测解码','Speculative decoding'),t('冻结分层配置，比较 DSpark 关闭、自动和启用。核查接受率、显存、有效输出与答案一致性。','Freeze placement. Compare DSpark off, automatic and enabled on acceptance, memory, useful output and consistency.'),20],
 ['P2','2E',t('长上下文检索','Long-context retrieval'),t('先维持 TP1，逐档增加材料长度，核对检索正确率和首段延迟。','Keep TP1 initially. Increase prompt length and check retrieval accuracy and latency.'),23],
 ['P2','2D',t('双桥并行','Dual-bridge parallelism'),t('链路风险可控时评估 TP2 和非均匀分配，否则保留 TP1。','Evaluate TP2 and uneven partitioning only if link risk is acceptable. Otherwise retain TP1.'),21],
 ['P2','2F',t('能效与连续负载','Energy and endurance'),t('在选定配置上从 2 小时延长至 12 小时，条件允许再测 24 小时。按成功任务核算能耗。','Extend load from 2 to 12 hours, then optionally to 24 hours. Measure energy per successful task.'),24],
 ['P3','3A',t('跨模型对照','Model selection'),t('长稳复核后再决定是否以相同任务比较四套部署。','Reconsider four deployments on matched tasks after endurance review.'),16],
 ['P3','3B',t('开发工具验证','Development tools'),t('对入选配置测量真实客户端工具调用、错误恢复与任务完成时间。','Test tool calls, error recovery and completion time in real clients.'),22],
 ['P3','4',t('互斥切换','Service switching'),t('通过质量和稳定性验收后，验证 DeepSeek 与 Qwen 互斥切换并核对回退。','Verify mutually exclusive service switching and rollback after quality and stability checks.'),25],
 ['P3','5',t('试运行与恢复','Trial and recovery'),t('完成切换验证后另行安排试运行、故障恢复和最终验收。','Schedule a separate trial, failure recovery and final acceptance after switching is validated.'),26]
]};
