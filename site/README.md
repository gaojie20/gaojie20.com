# gaojie20 Lab 双语网站

简体中文入口为 dist/index.html，英文入口为 dist/en.html。可直接打开文件，也可从本地 HTTP 服务预览。各语言 40 页，含 DeepSeek 研究首页、Qwen 专题、18 篇阶段短报和原有实验笔记、装机、数据等页面。旧文提供 105 条双语索引，外站原文和原版 PDF 保持原语言。HW-04 为双 RTX 4090 FE。双卡主图为独立 SVG 示意图，沿用原版双卡的摆放方式。详情页下方两张产品照片来自 [NVIDIA 官方产品图库](https://www.nvidia.com/en-us/geforce/graphics-cards/40-series/rtx-4090/)，不是装机实拍。

研究方案与记录为本地快照。src/agenda.mjs 记录计划，src/studies.mjs 按测试顺序维护中英短报和参考文献，src/Research.astro 管理项目摘要与指标。参考 lab-control 的 #15 及各分项，工单需要仓库权限。没有自动同步或在线调用。study-pairs.csv 与 study-l1.csv 来自本地 HW03 复审包的 A-pairs.csv 和 phase2a-2-L1/requests.csv，仅包含测量字段。更新时复核数据、引用和来源许可。使用 py -3.11 verify_research.py 检查研究计划、报告、引用、邮箱和 FE 图片。

本地构建在 site 下执行。依赖 Node.js、Python 3.11、fonttools[woff] 和 PyMuPDF，界面验证另需 Playwright 和 Chrome。prepare.py 从 src/archive.json 读取文章索引，从仓库根目录读取 CSV、VI 字体和图片，并使用 public/assets/hw03.svg 生成英文插图。

```powershell
npm ci
py -3.11 content.py
py -3.11 media_assets.py
py -3.11 prepare.py
npm run build
py -3.11 -m http.server 4818 --bind 127.0.0.1 --directory dist
```

在另一个终端的相同目录下运行 `py -3.11 check_site.py` 检查 80 页的链接、锚点、双语路由和不同屏宽的布局，截图在 qa/site 下。`py -3.11 verify.py` 复测搜索、图表、相册、筛选和下载。

2027-01-02 的五组直接选路试验见 study-direct。public/assets/files 中的 direct.csv 和 paired.csv 分别记录五组汇总和两轮计划 52 题的匹配用时（96 组完成 45 题，其中 44 题答对，余下字段留空），由 src/Direct.astro 读取。前者以秒为单位，后者的 _s 为首段秒数、_ms 为预填充毫秒数，F、W、M 分别表示 Flow、窗口和混合。原文追加单列。更新后执行 npm run build 和 verify_research.py，核对两种语言的排序、单位和下载。

原版实验笔记对齐 5a7c4cd 的 HW-03 实测，包含第 005 篇的 26 档扫描和 7 组校准。content.py 读取中文文章、数据表和 src/stories 下的英文稿。更新源内容时需要复核英文稿、图表映射及摘要数值，再执行上述构建和检查。公共模板在 src/Home.astro，内页在 src/Interior.astro、src/Article.astro 和 src/Lab.astro，英文旧文短标题在 src/titles.txt，静态资源和交互逻辑在 public 中。

文章档案按什么值得买原文 ID 关联 src/topics.json 和 src/engagement.json。互动数据来自作者公开文章列表及每篇原文底部的点赞、收藏、评论，保留平台 K 简写。排序按近似值计算。更新数据时同时修改 asOf，文章链接和来源由 Archive.astro 生成。未公开阅读量，不将互动数换算成阅读量。

Media Kit 由 Media.astro 和 media_assets.py 生成。50 个文件包括 24 个标志文件、15 个头像和站点图标文件、9 个应用文件、1 份手册和 1 条视频。手册截图由原始 PDF 渲染。运行 `py -3.11 verify_library.py` 可核对档案排序、双语筛选、逐文件预览、下载内容和 PDF 翻页。

Cloudflare Pages 的发布目录由仓库根目录 wrangler.toml 指定为 site/dist。修改源文件后执行 npm run build，将源码和 site/dist 一并提交。站内旧地址兼容规则见 public/_redirects 和 src/Home.astro。

HW-05 MAGNE.AI MAG1 与工作站研究并行。src/Mobile.astro 在构建时读取 public/assets/files/hw05-m01.csv，按 blocks × 8192 / elapsed_ns 复算 GMAC/s。每种组合须有七轮。stream=0 为每核 8 KiB，stream=1 为合计 64 MiB。逐次数据已移除设备标识和时间戳。图表使用 public/hw05.css，入口见研究项目、实测数据、实验笔记、平台与站内搜索。复核时打开两种语言的 hw05 页面，展开明细并核对 CSV。

HW-05 产品图取自 [MAGNE.AI 官方媒体资料](https://www.magne.ai/en/media-kit.html)的[透明底白色 MAGNE.AI MAG1 六面图](https://www.magne.ai/assets/media-kit/phone-white.png)，图片归 MAGNE.AI 所有，供本次报道使用。

研究导航由 src/PlatformNav.astro 维护。先选择 HW-03 或 HW-05，再选择该平台的课题。测试平台列表按 HW-03、HW-04、HW-05 排列。

HW-05 的 Android 版本与板级字段由 src/device.mjs 读取 public/assets/files/hw05-device.json。品牌展示名使用 MAGNE.AI MAG1，设备自报字段原样保留。平台导航与设备档案的样式由 src/platform.css 和 src/device.css 按页面内联，避免旧缓存导致编号与名称连写。

HW-05 M02 在 hw05-m02 和 hw05-m02-en 展示 MAGNE.AI MAG1 的 Qwen2.5-1.5B-Instruct Q4_K_M 实测。src/Inference.astro 读取 public/assets/files/hw05-m02.csv。每组包含三个轮次、两档输入。ttft_ns 为首个 token 采样完成时的累计纳秒数，decode_ns 对应后续 16 个 token。每条请求的 total_ms 先求和再按组取中位数。thermal、skin 与 battery 读数为每个进程启动前及退出后采集，两条请求共享。运行 py -3.11 verify_m02.py 检查全站链接、双语入口、明细、六种图表视图与 CSV。该脚本会在回环地址启动临时预览。

HW-05 M02-B 在 hw05-m02b 和 hw05-m02b-en 对比三组 CPU 调度和三档 Vulkan 卸载。src/SplitInference.astro 从 hw05-m02b.csv 读取 36 次实测。to17_ns 是同一请求的中途读数。decode_ns 包括 switch_ns。hw05-m02b-npu.csv 是单算子实验，index 0 为预热。运行 `py -3.11 verify_m02b.py` 复核双语图表、逐次记录、下载、搜索和窄屏布局。

HW-05 NPU 续篇位于 hw05-npu-freq 和 hw05-npu-freq-en。NpuFrequency.astro 读取 hw05-npu-freq-states.csv 生成六档图表。构建后运行 `py -3.11 verify_npu_freq.py`，可离线核对四份 CSV 及两种语言的网页。每轮以 rows、run 联合标识。采样的 elapsed_ms 相对于本轮首条读数，源时间分辨率为 10 ms。window_ms 为本轮六档驻留增量之和。force_npu_freq_raw 只读采集，1,024 行组按 kHz 解读。工作点来自内核，通用时钟树读数保留在 clk_hz。两者的差异尚未解决。

HW-05 M02-C 在 hw05-m02c 和 hw05-m02c-en 展示原厂 A16W8 的十次请求。EdgeGeneration.astro 读取两份 CSV。first_ms 为客户端首次文字回调，completed 是请求前后驱动完成增量。采样的 elapsed_s 以本轮首次采样为零点，completed、kicks 和 proc_us 也从首个读数起算。

HW-05 M02-D · JobGroups.astro 按照 N = 84 × (⌈(P − C) / 64⌉ + D) 核对 45 条记录。P、C、D 对应 prefill、cached 和 decode。逐项计时缺测留空，组号从 1 开始。运行 py -3.11 verify_m02d.py 复核。

HW-05 M02-E · Attribution.astro 读取 hw05-m02e-vote.csv，按区间内出现次数最多的路径比对。未决与不一致记录保留。运行 py -3.11 verify_m02e.py 核对。

## 双语站点地图

运行 `npm run build` 时，`sitemap.mjs` 在 Astro 构建结束后从实际生成的页面读取规范网址和语言链接，输出 `dist/sitemap.xml`。中英文页面互相引用，默认版本为简体中文。只收录可索引的页面，跳过静态验证文件和错误页。添加页面时需同时提供两种语言，更新路由和页面头部即可。缺少对应页、规范网址不一致或重复时，构建会报错。

站点地图与网页一起提交。构建时保留 Git 中已有的修改日期，新增或修改的页面使用本次构建的 UTC 日期。缺少 Git 历史时可省略日期。可在构建后运行 `py -3.11 verify_sitemap.py` 核对 XML、页面和 robots.txt。线上入口为 [sitemap.xml](https://gaojie20.com/sitemap.xml)，由 [robots.txt](https://gaojie20.com/robots.txt) 声明。Google 在首次成功读取后会定期重读，发布流程不依赖个人电脑或 Google 登录凭据。

## Bing 与 IndexNow

网站根目录长期保留 BingSiteAuth.xml 和 indexnow-key.txt。前者用于 Bing Webmaster Tools 站点验证，后者是 IndexNow 的公开验证文件，提交时用 keyLocation 明确指定地址。两个文件同时保存在 public 和 dist。Bing 使用与 Google 相同的 [站点地图](https://gaojie20.com/sitemap.xml)。

只有官网主分支正式更新才会触发 IndexNow。任务比较推送前后的站点地图及 HTML 变动，等待线上验证文件、站点地图和变更页抽样检查通过后，向 Bing 提交新增、修改和删除的规范网址。首次启用时加上刚更新的中英文首页、关于实验室和 Media Kit。无页面变更则跳过。任务仅需仓库读取权限，运行结果见 GitHub Actions 的 Notify Bing via IndexNow。HTTP 200 表示请求已获接受，202 表示收到请求、等待验证。收录由搜索引擎决定。

在仓库根目录执行 `python tools/indexnow.py <推送前完整提交号>` 可预览变更，不发送请求。部署失败时先检查线上地址，恢复后可重跑失败任务，或用手动工作流在 main 上指定上次成功版本的提交号补发。

## 百度普通收录

百度搜索资源平台使用同一份 [站点地图](https://gaojie20.com/sitemap.xml)，可在验证站点后按平台实际配额提交。站点地图记录中英文页面及修改日期。为节约普通收录配额，`Baidu ordinary indexing` 工作流仅选择主分支推送前后站点地图中新增的规范网址，不重复提交原有网址。

开通 API 推送后，先确认平台的接口地址、站点协议及 HTTPS 证书有效，再把对应令牌存入官网仓库的 Actions Secret `BAIDU_PUSH_TOKEN`。请勿将令牌或完整调用地址写入仓库。未配置令牌时，任务仅报告新增数量并检查接口 TLS 连接，不提交网址。站点地图尚未发布、证书校验失败或者接口重定向时停止推送。百度站点配额、抓取和收录情况以后台为准。

从仓库根目录运行 `python tools/baidu.py <推送前完整提交号>` 可预览新增网址。手动触发工作流前先确认这批网址尚未提交。切勿通过关闭证书校验或把令牌写入明文链接的方式排查故障。
