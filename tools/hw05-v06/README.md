# HW-05 · M03-A v0.6

[中文专题](https://gaojie20.com/hw05-m03a-v06) · [English](https://gaojie20.com/hw05-m03a-v06-en) · [四路逐题对照](../../site/public/assets/files/hw05-m03a-v06.csv) · [原始记录](../../site/public/assets/files/hw05-m03a-v06.jsonl) · [实机原图和架构图](../../site/public/assets/hw05-m03a-v06)

## 来源与口径

研发归档快照 8de797a561ad337a35044c6ff57496c9889a5fb8。题库预注册 3237e1d、程序冻结 f87febe、新配对登记 8596124、匿名盲评 c14a5ab、敏感性名单 8d4e726、专项及回归评审 c6171ba、实机原始记录 fb5ab6c。网页只发布已复核的实验数据和应用界面，开发代码和实验 APK 继续保留在原研发仓库中。

[逐句署名和匿名评语](../../site/public/assets/files/hw05-m03a-v06-blind.json) 包含 Tatoeba / ManyThings 64 组句对的署名与许可。64 道新盲题、16 道可见专项、16 道旧题的分组独立计算。四路均实机推理，同题同文共用一个判定。主分数使用完整盲题集。[争议题分析](../../site/public/assets/files/hw05-m03a-v06-sensitivity.json) 另列，不能替换本轮成绩。

[策略复放](../../site/public/assets/files/hw05-m03a-v06-effect.csv) 对同一份实机原答依次应用 raw、sem5、joint、sem6。joint 是 Spacing 和 Duration 两候选合并后的电脑中间步骤。FIH 不参加本地规则复放。[711 组正误配对](../../site/public/assets/files/hw05-m03a-v06-pairs.json) 包含 207 组旧反例、384 组格式变体、96 组新专项和 24 组边界题。用 id 与 form 联合定位，good 与 bad 各跑三套策略，共 4,266 条判定。[两个后续候选](../../site/public/assets/files/hw05-m03a-v06-candidate.json) 未进入本轮手机包。

## 构建与核验

使用 Python 3、Chrome、Python Playwright 和站点现有 Node 依赖。在网站仓库根目录执行以下命令。已提交的静态数据可以直接构建。仅重新导出时，给 export.py 传入授权研发归档 hw05/mag1/m03-a/v06 的完整路径。

~~~sh
python -B tools/hw05-v06/diagram.py
cd site
npm run build
cd ..
python -B tools/hw05-v06/check.py /path/to/preview
python -B tools/hw05-v06/online.py
~~~

check.py 对比构建后的逐题内容、CSV 和截图摘要，在两种语言和四种屏宽下检查筛选、翻页、深链接、图片放大和键盘交互。online.py 从正式域名核对专题、研究总览、上篇和数据页，并逐字节比对 385 张截图、2 张矢量图及 10 个数据文件。
