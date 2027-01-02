# HW05-M03-A 实机专题

[中文专题](https://gaojie20.com/hw05-m03a) · [English](https://gaojie20.com/hw05-m03a-en)

公开快照保存在 `site/public/assets/`。其中 `hw05-m03a/` 包含 49 张测试应用原图和两幅中英双语 SVG，`files/hw05-m03a*` 包含 CSV 与 JSON。无需手机、厂商 SDK 或模型权重就能复核页面。

## 本地复核

使用网站的 Node 环境，另备 Python 3.10+、Playwright Python 和 Chrome。从仓库根目录执行以下命令。将最后一个参数换成仓库外的临时目录。

```sh
cd site
npm ci
npm run build
cd ..
python tools/hw05-m03a/check.py ../m03a-review
```

脚本按 SHA-256 核对图片，检查 40 条记录、12 组配对、6 次同包测量及常驻均值，再启动本地静态服务器。浏览器检查覆盖中文和英文、320 至 1360 像素的四档宽度、答案原文、原图浏览和站内入口。生成的网页预览图与实机原图区分保存。

## 更新材料

- `python tools/hw05-m03a/diagrams.py` 生成两幅架构图的中英文版本。
- 仅在重新整理获授权的原始资料时使用 `python tools/hw05-m03a/export.py <m03-a研究目录>`。目录中应有 `live/2027-01-02-USB/` 和 `research/`。脚本先运行该批次的原始审计，再导出数据和截图。原图按字节复制，更新公开快照前须逐张复核隐私。
- 更新材料后重新构建、运行检查，并将源文件与 `site/dist` 一起提交。

A 为 FIH EDGE_ONLY，B 为自研应用的 CPU 路径。两者的 12 题配对与 Vulkan 实验版的 6 次同包测量分开分析。首字和完成分别使用 `ui_first_set_ms` 和 `ui_final_set_ms`。释放模型时界面保留旧答案，该行不计为新生成。

## 下午交叉复测

交叉对照与首轮分开。新增的原图位于 `site/public/assets/hw05-m03a-cross/`，答卷及摘要位于 `site/public/assets/files/hw05-m03a-cross.*`。使用已提交的快照运行构建与检查即可。需要从已审核的研究档案重新生成时，使用 `python tools/hw05-m03a/cross.py <m03-a研究目录>`。脚本读取两场 48 次、12 次首次与预热、4 次损坏导入与恢复。原始记录及打分依据在研究仓库中单独存档。
