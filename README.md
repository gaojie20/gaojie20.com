# gaojie20 Lab

本地 AI 推理与硬件实测。记录工作站上的等待时间、生成速度、资源占用，以及代码任务里遇到的问题。

[网站首页](https://gaojie20.com/) · [测试平台](https://gaojie20.com/#rigs) · [105 篇硬件旧文](https://gaojie20.com/#archive)

## 视觉识别

[Media Kit](https://gaojie20.com/#media-kit) · [下载完整 VI（ZIP，25.9 MB）](https://raw.githubusercontent.com/gaojie20/gaojie20.com/main/downloads/gaojie20-Lab-VI-02.zip)

[刻度二十](brand/) 收录标志、色板、字体与许可、模板和动态片头。可直接查看 [12 页 VI 手册](brand/gaojie20-Lab-VI-02.pdf)。

网站共用样式在 [tools/vi20.css](tools/vi20.css)。更新标志、样式或页面内容后，用 Python 3.10 及以上版本安装 `fonttools[woff]`，运行 `python tools/sync_vi20.py`。脚本将字体子集和标志嵌入各页，将 Media Kit 的标志预览和片头嵌入首页，并同步首页内嵌的实测库正文及四篇独立文章。实测库的脚本、基础样式和 CSV 仍由原有流程维护。

## 平台档案

**[HW-03 ｜ 四张 2080 Ti，每张 22 GB，晒晒我的 X299 四卡水冷工作站](HW03.md)**

从十五张装机实拍看四卡间距、五个冷头、四块冷排和双泵布局，再对照 NVLink 拓扑与一小时推理温度曲线。

[图文网页版](https://gaojie20.com/hw03/) · [原版五页 PDF](HW03.pdf) · [每分钟温度 CSV](hw03-thermal.csv) · [离线网页](hw03.html)

## 文章目录

| 编号 | 独立文章 | 交互版 | 汇总数据 |
|:---|:---|:---|:---|
| 005 | [DeepSeek 只读几十个 token，还该让显卡接手吗？](LAB-NOTE-005.md) | [交互图表](https://gaojie20.com/hw03-threshold/) · [离线版](hw03-threshold.html) | [26 档数据](hw03-threshold.csv) · [校准对照](hw03-calibration.csv) |
| 004 | [同样多读 642 个 token，DeepSeek 怎么就差了 11 秒？](LAB-NOTE-004.md) | [Flow 与窗口对照](https://gaojie20.com/hw03-flow/) · [离线版](hw03-flow.html) | [五次追加 CSV](hw03-flow.csv) |
| 003 | [四张 2080 Ti，开核值不值？拿 Qwen 跑 52 轮看看](LAB-NOTE-003.md) | [图文版](https://gaojie20.com/hw03-unlock/) · [原版 PDF](LAB-NOTE-003.pdf) | [逐卡验证](hw03-unlock-cards.csv) · [52 轮对比](hw03-unlock-waves.csv) · [16 条首段记录](hw03-unlock-first.csv) |
| 002 | [四张 2080 Ti 跑 DeepSeek 一小时，倒有 37 分钟在等它开口](LAB-NOTE-002.md) | [长稳与缓存](https://gaojie20.com/#note-002) | [缓存 CSV](hw03-phase1d-cache.csv) · [长稳 CSV](hw03-phase1d-soak.csv) |
| 001 | [四张 2080 Ti 跑 DeepSeek V4.1 Flash，等了 45 秒，就回了 10 个 token](LAB-NOTE-001.md) | [推理基线](https://gaojie20.com/#bench) | [基线 CSV](hw03-phase1c-baseline.csv) |

001 和 002 均于 2027-01-01 在 HW-03 上完成测试，采用四张改装至 22 GB 的 RTX 2080 Ti。

- **第一次了解这套配置**，从 [001](LAB-NOTE-001.md) 开始，看看输入从 512 增至 29,000 个 token 时，等待和生成速度怎样变化。
- **关心日常编程体验**，直接看 [002](LAB-NOTE-002.md)，比较同一份代码原样重发、追加需求和中途修改后的等待时间。

## 数据与源码

文章内列出了实验条件、样本数和测试局限。CSV 提供分组汇总，原始日志、设备标识及私有配置未公开。

下载 [index.html](index.html) 后可在浏览器离线查看图表和检索旧文索引。访问外部文章原文需要联网。
