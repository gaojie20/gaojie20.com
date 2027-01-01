# gaojie20 Lab · 刻度二十

第二套 VI 方案，独立于第一套水冷 G。请先解压完整目录。

打开 preview.png 快速浏览，打开 index.html 或 gaojie20-Lab-VI-02.pdf 阅读 12 页手册。

## 选文件

- 01-logo　horizontal 是横向主标，stacked 是竖向组合，mark 是独立图标。standard 用于浅底，reverse 用于深底。black 和 white 用于单色印刷。SVG 已转路径，PNG 有透明背景。
- 02-digital　avatar 是头像，favicon 是网页图标。bench-meter.png 为 AI 生成的复古仪表概念图，刻度与部件仅作视觉示意，不能作为检测依据或硬件实拍。
- 03-templates　article 为文章封面，benchmark 为数据图，social 为分享卡，sticker 为贴纸，HW-03 与 HW-04 为设备铭牌。可直接用 PNG，或复制 HTML 后用文本编辑器修改标题、数值和色彩，保留文件夹相对位置。图表条宽以每秒 8 像素计算。印刷前请按供应商要求另加出血和校色。
- 04-system　SVG 刻度组件、CSS 变量与 JSON 色值。颜色为 sRGB。
- 05-motion　4 秒无声 MP4 可直接用于片头，intro.html 是可编辑的矢量动效，单击重播。静态标志的指针固定为水平向右上方 20°。
- fonts　模板配套字体与 OFL 许可。字体从本地读取，无须联网。

## 测试数据

图表依据 hw03-phase1c-baseline.csv 中的 ttft_median_sec 列制作。5 档首段等待中位数依次为 3.26、9.28、24.36、28.21 和 45.44 秒。前三档各测 3 次，后两档各测 1 次。官网原文见 https://gaojie20.com/#bench 。
