# HW-05 M03-A · v0.2.1

[中文专题](https://gaojie20.com/hw05-m03a-v021) · [English](https://gaojie20.com/hw05-m03a-v021-en) · [逐题数据](../../site/public/assets/files/hw05-m03a-v021.csv) · [实机图片](../../site/public/assets/hw05-m03a-v021)

## 复核公开结果

仓库已包含构建用数据。使用网站现有 Node 环境、Python 3、Playwright 的 Python 包和本机 Chrome，在仓库根目录运行以下命令。

~~~sh
python tools/hw05-v021/diagram.py
cd site
npm run build
cd ..
python tools/hw05-v021/check.py ./preview-v021
~~~

最后一条命令只在本机启动临时 HTTP 服务，保存中英文预览，检查四种视口、逐题筛选、对照内容、图片解码、文件摘要和下载。保留 Python 默认的断言检查。预览目录无需提交。

## 数据说明

- 主测试按 case、route 关联。JSONL 保留提交顺序，CSV 依题目编排。cpu 和 guard 各自推理，ref 是 FIH 对照。只对最终输出判分。
- JSON 补充试题目标、环境、评分、重复记录、早期中断记录和公开 PNG 的 SHA-256。4 张原图含通知，仅存摘要。对应 CSV 的 image 指向复跑照片，screenshot 仍记原名。原测计时保留。
- extra.csv 单列 4 个追加输入和 8 个回答，不进入主测试。开发阶段可见的 22 题无法估计开放场景准确率。
- 页面在 site/src/GuardStudy.astro 和 GuardCases.astro 中生成。图由 diagram.py 生成，点击图片即可分组浏览。

如有获准使用的完整研究归档，可用 python tools/hw05-v021/export.py /path/to/hw05/mag1/m03-a/v02 重新导出这一批数据。该工具依赖归档中的相对目录与固定批次，运行前需完成新图片的隐私审查。公开站点的构建和复核无需访问手机、模型、应用安装包或内部归档。
