# gaojie20 Lab

本地 AI 推理与硬件实测。记录工作站上的等待时间、生成速度、资源占用，以及代码任务里遇到的问题。

[简体中文](https://gaojie20.com/) · [English](https://gaojie20.com/en) · [实验笔记](https://gaojie20.com/notes) · [实测数据](https://gaojie20.com/lab) · [测试平台](https://gaojie20.com/rigs) · [105 篇硬件旧文](https://gaojie20.com/archive)

[DeepSeek 五组选路实测](https://gaojie20.com/study-direct) · [English](https://gaojie20.com/study-direct-en) · [五组汇总](site/public/assets/files/direct.csv) · [配对题用时与对错](site/public/assets/files/paired.csv)

## 网站维护

新版中英文网站的 [Astro 源码](site/src/) 和 [构建与测试说明](site/README.md) 均在 `site/`。首页展示 [DeepSeek 研究](https://gaojie20.com/)，[Qwen 专题](https://gaojie20.com/qwen) 另列。两个项目共收录 16 篇阶段报告。

在 `site/` 安装依赖并运行 `npm run build`，将源码与 `site/dist/` 同步提交。Cloudflare Pages 根据 [wrangler.toml](wrangler.toml) 发布主分支的 `site/dist/`。根目录的单文件页面与 `tools/sync_vi20.py` 仅用于旧版离线资料。

## 视觉识别

[Media Kit](https://gaojie20.com/media) · [下载完整 VI（ZIP，25.9 MB）](https://raw.githubusercontent.com/gaojie20/gaojie20.com/main/downloads/gaojie20-Lab-VI-02.zip)

[刻度二十](brand/) 收录标志、色板、字体与许可、模板和动态片头。可直接查看 [12 页 VI 手册](brand/gaojie20-Lab-VI-02.pdf)。

网站共用样式和静态资源在 [site/public](site/public/)。更新 VI 后，在 `site/` 运行 `python media_assets.py`、`python prepare.py` 并重新构建。

## 平台档案

**[HW-05 ｜ MAGNE.AI MAG1 移动异构计算](https://gaojie20.com/hw05)** · [English](https://gaojie20.com/hw05-en) · [M01 逐次数据](site/public/assets/files/hw05-m01.csv)

[M02 ｜ MAGNE.AI MAG1 上跑 Qwen2.5 1.5B，CPU 和 GPU 谁先出字？](https://gaojie20.com/hw05-m02) · [English](https://gaojie20.com/hw05-m02-en) · [36 条逐次数据](site/public/assets/files/hw05-m02.csv)

[HW-05 M02-B ｜ MAGNE.AI MAG1 分阶段绑核、GPU 卸载与 NPU 查询投影](https://gaojie20.com/hw05-m02b) · [English](https://gaojie20.com/hw05-m02b-en) · [36 条整模型记录](site/public/assets/files/hw05-m02b.csv) · [NPU 单算子](site/public/assets/files/hw05-m02b-npu.csv)

[MAG1 的 NPU，为什么一处写 8 TOPS，另一处写 10 TOPS？](site/src/stories/hw05-npu.md) · [English](site/src/stories/hw05-npu-en.md) · [交互换算](https://gaojie20.com/hw05-npu) · [Interactive calculator](https://gaojie20.com/hw05-npu-en)

[续篇 ｜ MAG1 的 NPU 跑到 1.2 GHz 了吗？](site/src/stories/hw05-npu-freq.md) · [English](site/src/stories/hw05-npu-freq-en.md) · [六档交互图](https://gaojie20.com/hw05-npu-freq) · [Interactive chart](https://gaojie20.com/hw05-npu-freq-en)

[六轮汇总](site/public/assets/files/hw05-npu-freq.csv) · [36 组驻留计数](site/public/assets/files/hw05-npu-freq-states.csv) · [936 次计算](site/public/assets/files/hw05-npu-freq-calls.csv) · [1,133 条频率采样](site/public/assets/files/hw05-npu-freq-samples.csv)

[uniai-lab 的 14 个仓库，哪些能用在 MAG1 上？](site/src/stories/hw05-uniai.md) · [English](site/src/stories/hw05-uniai-en.md) · [中文网页](https://gaojie20.com/hw05-uniai) · [Web report](https://gaojie20.com/hw05-uniai-en) · [本地检查脚本](tools/hw05-uniai/) · [六项结果](site/public/assets/files/hw05-uniai-checks.csv)

M01 在同一台 MAGNE.AI MAG1 上轮换七组绑核方案。四颗大核加上四颗小核，反复读取每核 8 KiB 时吞吐中位数提高 6.9%，分段扫描 64 MiB 时未见稳定收益。共 98 次 INT8 点积测试。

**[HW-04 ｜ 双张 NVIDIA GeForce RTX 4090 Founders Edition](https://gaojie20.com/hw04)** · [English](https://gaojie20.com/hw04-en)

**[HW-03 ｜ 四张 2080 Ti，每张 22 GB，晒晒我的 X299 四卡水冷工作站](HW03.md)**

从十五张装机实拍看四卡间距、五个冷头、四块冷排和双泵布局，再对照 NVLink 拓扑与一小时推理温度曲线。

[图文网页版](https://gaojie20.com/hw03) · [原版五页 PDF](HW03.pdf) · [每分钟温度 CSV](hw03-thermal.csv) · [离线网页](hw03.html)

## 文章目录

| 编号 | 独立文章 | 交互版 | 汇总数据 |
|:---|:---|:---|:---|
| 005 | [DeepSeek 只读几十个 token，还该让显卡接手吗？](LAB-NOTE-005.md) | [交互图表](https://gaojie20.com/005) · [离线版](hw03-threshold.html) | [26 档数据](hw03-threshold.csv) · [校准对照](hw03-calibration.csv) |
| 004 | [同样多读 642 个 token，DeepSeek 怎么就差了 11 秒？](LAB-NOTE-004.md) | [Flow 与窗口对照](https://gaojie20.com/004) · [离线版](hw03-flow.html) | [五次追加 CSV](hw03-flow.csv) |
| 003 | [四张 2080 Ti，开核值不值？拿 Qwen 跑 52 轮看看](LAB-NOTE-003.md) | [图文版](https://gaojie20.com/003) · [原版 PDF](LAB-NOTE-003.pdf) | [逐卡验证](hw03-unlock-cards.csv) · [52 轮对比](hw03-unlock-waves.csv) · [16 条首段记录](hw03-unlock-first.csv) |
| 002 | [四张 2080 Ti 跑 DeepSeek 一小时，倒有 37 分钟在等它开口](LAB-NOTE-002.md) | [长稳与缓存](https://gaojie20.com/002) | [缓存 CSV](hw03-phase1d-cache.csv) · [长稳 CSV](hw03-phase1d-soak.csv) |
| 001 | [四张 2080 Ti 跑 DeepSeek V4.1 Flash，等了 45 秒，就回了 10 个 token](LAB-NOTE-001.md) | [推理基线](https://gaojie20.com/001) | [基线 CSV](hw03-phase1c-baseline.csv) |

001 和 002 均于 2027-01-01 在 HW-03 上完成测试，采用四张改装至 22 GB 的 RTX 2080 Ti。

- **第一次了解这套配置**，从 [001](LAB-NOTE-001.md) 开始，看看输入从 512 增至 29,000 个 token 时，等待和生成速度怎样变化。
- **关心日常编程体验**，直接看 [002](LAB-NOTE-002.md)，比较同一份代码原样重发、追加需求和中途修改后的等待时间。

## 数据与源码

文章内列出了实验条件、样本数和测试局限。CSV 提供分组汇总，原始日志、设备标识及私有配置未公开。

下载完整 [site/dist](site/dist/) 目录后，可离线打开中文 `index.html` 或英文 `en.html`。访问外部文章原文需要联网。

[HW-05 · MAG1 的三个 NPU 算子名](site/src/stories/hw05-npu-ops.md) · [English](site/src/stories/hw05-npu-ops-en.md) · [网页](https://gaojie20.com/hw05-npu-ops) · [三项核对数据](site/public/assets/files/hw05-npu-ops.csv)

HW-05 M02-C · [MAG1 内置 Qwen 与 AX3596](https://gaojie20.com/hw05-m02c) · [English](https://gaojie20.com/hw05-m02c-en) · [逐请求 CSV](site/public/assets/files/hw05-m02c.csv) · [第二轮采样](site/public/assets/files/hw05-m02c-trace.csv)

HW-05 M02-D · [MAG1 的 84 次任务](https://gaojie20.com/hw05-m02d) · [English](https://gaojie20.com/hw05-m02d-en) · [45 次请求](site/public/assets/files/hw05-m02d.csv) · [三项计时](site/public/assets/files/hw05-m02d-jobs.csv)

HW-05 M02-E · [MAG1 算子归因](https://gaojie20.com/hw05-m02e) · [English](https://gaojie20.com/hw05-m02e-en) · [区间复核](site/public/assets/files/hw05-m02e-vote.csv)
