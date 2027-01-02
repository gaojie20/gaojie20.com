# HW-05 · M03-A v0.5

[中文专题](https://gaojie20.com/hw05-m03a-v05) · [English](https://gaojie20.com/hw05-m03a-v05-en) · [实测判分](../../site/public/assets/files/hw05-m03a-v05.csv) · [原始记录](../../site/public/assets/files/hw05-m03a-v05.jsonl) · [原图和架构图](../../site/public/assets/hw05-m03a-v05)

## 数据与范围

研究仓库快照 8cf3d6398d3cd249125ad7ebf0e643fe7f9e6e4f。预注册 86c7483、冻结 d51bef3、配对允许集合 7cdbdc6、盲评 6447815 和 2e0698e、实测归档 b4e509a。公开数据只保留实验材料、必要的环境摘要、判据、答卷和测试界面。安装包、模型、原始设备日志和研发代码沿用研发仓库的访问范围。

[题源与匿名评语](../../site/public/assets/files/hw05-m03a-v05-blind.json) 保留 ManyThings 整理的 Tatoeba 双语语料逐句署名及许可。V01–V48 为新盲题，后有 16 道定向题和 12 道回归题。相同题答共用一票，82 份和 65 份含原答，自动判定的 J13、U4 单列。评分由同一助手隐藏来源后完成。实机 76×3 次，另存导入截图一张。

[207 组反例](../../site/public/assets/files/hw05-m03a-v05-pairs.json) 和 [384 组变体](../../site/public/assets/files/hw05-m03a-v05-variants.json) 使用电脑注入译文。每组正反两种输入，sem4、patch、sem5 分别表示 v0.4、仅加 QuantityPatch、完整 v0.5。accepted 用于字面匹配，allowed 含提前登记的同义写法。变体为 P001–P096 各四种输入，与原样本相关。两个新候选只在电脑复放，未装入实测 APK。

## 复核

在网站仓库根目录使用 Python 3、Chrome、Playwright 和网站现有 Node.js 依赖。请启用 Python 断言。已有公开数据可直接构建。只有更新来源时才需通过 export.py 指定完整研究归档的 hw05/mag1/m03-a/v05 目录。

~~~sh
python -B tools/hw05-v05/diagram.py
cd site
npm run build
cd ..
python -B tools/hw05-v05/check.py /path/to/preview
python -B tools/hw05-v05/online.py
~~~

check.py 将构建结果与 CSV 对照，检查图片摘要、两个语言版本、四种屏宽、筛选导航和放大交互。online.py 用于发布后对比线上专题、入口和静态资源。