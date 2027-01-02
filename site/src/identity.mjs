// Shared public wording for the profile, brand assets and page metadata.
export const brand = 'gaojie20 Lab';
export const mail = 'gaojie20@gmail.com';
export const site = 'https://gaojie20.com';
export function identity(en){
 const t=(cn,eng)=>en?eng:cn;
 const position=t('独立 AI 系统与硬件研究实验室','Independent AI Systems & Hardware Research Lab');
 const short=t('gaojie20 Lab 是由 gaojie20 创立的独立 AI 系统与硬件研究实验室，研究多卡工作站和移动设备上的大模型推理与异构计算。',
 'gaojie20 Lab is an independent AI systems and hardware research lab founded by gaojie20. It studies language model inference and heterogeneous computing on multi-GPU workstations and mobile devices.');
 const body=t('研究从实际任务出发，考察显存容量、数据传输、算子调度和缓存复用如何影响响应时间、输出质量与持续运行表现。实验室通过实机对照与重复测量验证优化效果，发布阶段报告、测试方法和可供复核的原始数据，并记录未达到预期的结果。','The lab measures how memory limits, data transfers, operator scheduling and cache reuse affect response time, output quality and sustained performance. It tests optimizations in repeated, controlled experiments on physical hardware and publishes research reports, methods and raw measurements, including results that fall short of expectations.');
 const descriptions={
  about:t('gaojie20 Lab 是独立 AI 系统与硬件研究实验室，研究多卡推理、异构计算与端侧 AI。了解研究方向、测试平台、实验方法和创立者 gaojie20。','Explore gaojie20 Lab, an independent AI systems and hardware research lab studying multi-GPU inference, heterogeneous computing and on-device AI.'),
  media:t('获取 gaojie20 Lab 的中英文品牌简介、刻度二十视觉识别手册、标志和应用模板。可预览并逐项下载 SVG、PNG 和 PDF。','Get the gaojie20 Lab profile in English and Chinese. Preview and download Scale 20 logos, templates and brand guidelines in SVG, PNG and PDF.'),
  index:t('gaojie20 Lab 研究 AI 系统与硬件。当前在四张 RTX 2080 Ti 上研究 DeepSeek V4.1 Flash 的显存分层、缓存复用与响应延迟，公开实验记录和数据。','Independent AI systems and hardware research at gaojie20 Lab. Explore DeepSeek V4.1 Flash memory tiering, cache reuse and latency on four RTX 2080 Ti GPUs.'),
  methods:t('了解 gaojie20 Lab 如何记录硬件配置、首段延迟、解码速度、缓存复用与持续负载，以及如何比较多轮测试结果。','How gaojie20 Lab documents configurations, measures latency, decoding, cache reuse and sustained load, and compares repeated trials.'),
  rigs:t('查看 gaojie20 Lab 的四卡 RTX 2080 Ti、双卡 RTX 4090 Founders Edition 工作站与 MAGNE.AI MAG1 移动测试平台。','Explore the four-GPU RTX 2080 Ti and dual RTX 4090 Founders Edition workstations and the MAGNE.AI MAG1 mobile platform at gaojie20 Lab.')
 };
 const titles={
  index:t('gaojie20 Lab · AI 系统与硬件研究','gaojie20 Lab · AI Systems & Hardware Research'),
  about:t('关于实验室 · gaojie20 Lab | AI 系统与硬件研究','About gaojie20 Lab | AI Systems & Hardware Research'),
  media:t('Media Kit · gaojie20 Lab 品牌简介与视觉资源','Media Kit · gaojie20 Lab | Profile & Brand Assets')
 };
 return {position,short,body,descriptions,titles};
}
