# HW-05 M03-A · v0.4

[中文专题](https://gaojie20.com/hw05-m03a-v04) · [English](https://gaojie20.com/hw05-m03a-v04-en) · [156 次实测](../../site/public/assets/files/hw05-m03a-v04.csv) · [380 条配对决策](../../site/public/assets/files/hw05-m03a-v04-pairs.csv) · [截图与架构图](../../site/public/assets/hw05-m03a-v04)

## 证据范围

研究仓库冻结快照 7b0246898beb1643cc3506aeaab1bf0ef1ae1d70。抽样预案 faf7bf2、引擎与测试包 b9d1487、盲评分 1e43e97、其余译文评分 d304deb。H01–H32 为外部语料盲题，之后 12 道为开发可见定向题，最后 8 道为回归。后处理程序与底模分开，sem3、sem4 使用同一 GGUF。ref 为 FIH。空答计失败，要求拦截的 U4 除外。

盲题取自 ManyThings 整理的 Tatoeba 中英句对。[原句、参考、署名、作者与许可](../../site/public/assets/files/hw05-m03a-v04-blind.json) 随数据保留。匿名候选对同题同答去重，不显示出现次数。由同一助手判分，未增加第三方复审。95 组正误配对为人工注入。候选是揭盲后的电脑复放，实测 APK 未使用候选代码。

## 公开复核

从网站仓库根目录执行。使用站点现有 Astro 依赖、Python 3、Playwright 与 Chrome，不要禁用断言。最后一个参数为仓库外的临时预览目录。

~~~sh
python -B tools/hw05-v04/diagram.py
cd site
npm run build
cd ..
python -B tools/hw05-v04/check.py /path/to/preview
~~~

检查脚本核对 157 张图片摘要、156 行判分、95 组配对的 380 个结果，以及中英文页面四种宽度的题目跳转、筛选、截图切换和下载文件。另检查 v0.3 的历史入口。

如可访问研发仓库，使用 python -B tools/hw05-v04/export.py /path/to/hw05/mag1/m03-a/v04 重新生成公开数据，然后执行上述构建。导出器比对记录和截图摘要，只发布实验题面、答卷、判据、摘要与对应屏幕原图。模型文件、安装包、设备日志和研发源码保留原有访问范围。