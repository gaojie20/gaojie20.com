# HW-05 M03-A · v0.3 动作与语义

[中文报告](https://gaojie20.com/hw05-m03a-v03) · [English](https://gaojie20.com/hw05-m03a-v03-en) · [实机答卷](../../site/public/assets/files/hw05-m03a-v03.csv) · [匿名候选与署名](../../site/public/assets/files/hw05-m03a-v03-blind.json) · [图片](../../site/public/assets/hw05-m03a-v03)

## 复核

从仓库根目录运行，使用现有 Astro 环境、Python 3、Chrome 与 Playwright 的 Python 包。请保留 Python 断言。预览目录放在仓库外。

~~~sh
python tools/hw05-v03/diagram.py
cd site
npm run build
cd ..
python tools/hw05-v03/check.py ../preview-hw05-v03
~~~

脚本在本机启动临时静态站点。它核对图片哈希、132 份答卷、七个下载文件、双语入口、匿名揭晓、逐题筛选、图片解码与分组切换，覆盖四种视口，同时复测 v0.2.1 的题目与看图组件。

## 数据边界

- 实机记录按 case 和 route 配对。v021 复用既有策略源码，sem3 采用动作规则，ref 由另一测试包调用 FIH。CSV 按题目排列，JSONL 保持采集顺序。
- 盲题来自 [ManyThings 整理的 Tatoeba 语料](https://www.manythings.org/anki/)，采用 [CC BY 2.0 FR](https://creativecommons.org/licenses/by/2.0/fr/)。句子作者、编号和语料包摘要见 blind.json 的 attribution。仅添加翻译指令。评分先在去重的匿名译文上完成，未进行独立人工复评。
- 18 道盲题和 26 道回归题均已完成三路实测。首批 92 份答卷加晚间补测 40 份，batch 列区分。U4 的两份空白 final 表示拦截，原文在 raw 中。历史原答复放与 170 项人为反例另存，不计入实机成绩。
- 已包含本批次的全部页面输入。若持有经审核的原始研究目录，可运行 python tools/hw05-v03/export.py /path/to/hw05/mag1/m03-a/v03 重导。脚本仅适用于两批冻结数据，环境采样只取测试相关字段。新增批次另做隐私检查。公开站点不含安装包、权重或设备序列号。
