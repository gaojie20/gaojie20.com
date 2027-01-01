# uniai-lab 的 14 个仓库，哪些能用在 MAG1 上？

拿 MAG1 打开一份设备手册，问一句“这台设备支持哪些频率？”如果答案能直接跳回原文那一页，就可以当场核对单位和脚注。看完 [uniai-lab 的 14 个公开仓库](https://github.com/orgs/uniai-lab/repositories)，我会先做这个功能。

**我会让 MAG1 负责提问、显示答案和回看原文，用工作站上的 `uniai` 连接模型服务，用 `pdf2md` 保留页序。** 先从 `uniai-maas` 借鉴检索方法，等能稳定找对页码，再决定是否部署整套服务。这个方案需要手机能连上工作站。离线翻译另走手机厂商的接口。

## 两个 UniAI，分别管哪一段？

前几篇追的是 MAG1 的 NPU。[设备记录](https://gaojie20.com/assets/files/hw05-device.json)里有 UniAI 1.0.48，[六轮测试](https://gaojie20.com/hw05-npu-freq)也确认这台样机的内核调度到过 1 GHz 档。沿着 UniAI 这个名字搜到 GitHub，很容易以为找到了控制 NPU 的开发包。

点开 [uniai 的 Other 适配器](https://github.com/uniai-lab/uniai/blob/a45e28d7301473f7cb08653c7c9ab57e0eca0761/src/providers/Other.ts#L45-L105)，能看到它向 HTTP 服务发送聊天和向量请求。再看 [MAGNE.AI 公布的调用路径](https://www.magne.ai/ai.html)，业务应用经 FIH SDK 或 AAR 请求 FIH AI Services，底层运行时再分配算力。厂商把本地 Qwen2.5 1.5B 的用途列为翻译，接口开放范围取决于集成安排。

[固件核查](https://gaojie20.com/hw05-npu-ops)在 UniLLM 库里找到了三个 NNA 算子名。库里有这些名字，和应用能否调用是两个问题。我没有找到这两个同名 UniAI 项目之间的直接依赖。即使手机能收到 GitHub 这套客户端转发的回答，也无法由此证明手机调用了内置 Qwen，更无法判断哪个算子跑在 AX3596 上。

## 一个多写的 /v1，能让请求走错路

在 Windows 电脑上，用 Node.js 24.20.0 加载 npm 发布的 [uniai 1.20.1](https://www.npmjs.com/package/uniai/v/1.20.1) 和 [pdf2md-ts 1.1.1](https://github.com/uniai-lab/pdf2md/blob/50ae90177c79bec31ac9e7940aa8db1fd06a031c/package.json)。前五项让客户端向本机模拟服务发请求，最后一项在内存里生成两页 PDF。没有连接手机、加载模型或向云端发送文档。

| 检查 | 实际观察 |
| --- | --- |
| 普通对话 | 客户端从固定回复中取回 MAG1。 |
| 流式对话 | 模拟服务先发 MAG，再发 1。按顺序拼回 MAG1。 |
| 两段文本向量化 | 请求默认指定 1,024 维，收到两条模拟向量。 |
| 只指定提供方 | 发出的模型名为空，维度仍是 1,024。 |
| 地址末尾已含 /v1 | 客户端再拼一次版本号，模拟服务按预设返回 404。 |
| 双页文本 PDF | 第一页 Amber 307，第二页 Teal 768。页序和内容对应。 |

最容易复现的是第五项。给 `Other.api` 填入服务根地址，实际路径是 `/v1/chat/completions`。把地址写到 `/v1`，路径就变成 `/v1/v1/chat/completions`。接自建服务时，先核对服务端收到的路径，再查模型有没有加载。这个结果只针对所测版本和这套模拟路由。

还要看第四项。[MaaS 的向量辅助函数](https://github.com/uniai-lab/uniai-maas/blob/1d69894478240de999c75c40eb6703d0b4d7ff45/app/service/UniAI.ts#L294-L296)只传提供方。照这个写法调用所测客户端，模型名就留空了。对端若要求显式模型名，需要补上配置。我们只复现了这个调用方式，未部署 MaaS。

[下载六项结果](https://gaojie20.com/assets/files/hw05-uniai-checks.csv) · [复现脚本与依赖锁定文件](https://github.com/gaojie20/gaojie20.com/tree/main/tools/hw05-uniai)

## 为什么先做能翻回原页的问答？

在 [MaaS 的文件处理代码](https://github.com/uniai-lab/uniai-maas/blob/1d69894478240de999c75c40eb6703d0b4d7ff45/app/service/Util.ts#L120-L124)里，每一页文本都有从 1 开始的位置标记。[检索结果](https://github.com/uniai-lab/uniai-maas/blob/1d69894478240de999c75c40eb6703d0b4d7ff45/app/service/UniAI.ts#L137-L147)又保留了文档编号、页码和正文。把这三个字段交给手机，点答案下面的页码，就有机会打开正确的文件和页面。若封面没印页码，界面应标明 PDF 页序，避免和书页编号混淆。

真正接入前有三件事要核对。第一，建索引和查问题用同一个向量模型及版本。第二，[这个本地向量表](https://github.com/uniai-lab/uniai-maas/blob/1d69894478240de999c75c40eb6703d0b4d7ff45/app/model/Embedding2.ts#L24-L56)固定为 1,024 维，换模型时要核对维度，必要时重建索引。第三，抽查跨页表格、双栏和扫描页。两页纯文本样本通过，只能说明这份样本的顺序保住了。

## 14 个仓库逐个看

以下按在 MAG1 项目中建议承担的工作归类。只有前两个仓库对应的 npm 包在本次实际运行过，其余判断来自公开说明、依赖或源码。项目间有些功能重叠，不需要全部安装。

| 仓库 | 建议位置 | 取舍 |
| --- | --- | --- |
| [uniai](https://github.com/uniai-lab/uniai) | 优先试用 | 在工作站统一发出对话和向量请求，实测了 Other 接口。 |
| [pdf2md](https://github.com/uniai-lab/pdf2md) | 优先试用 | 在工作站按页提取文本，保留页序。用两页样本做了验证。 |
| [lechat-pro](https://github.com/uniai-lab/lechat-pro) | 手机界面 | 借鉴 Vue 文档问答界面，针对小屏重排答案与原文。 |
| [lechat-miniapp-v1](https://github.com/uniai-lab/lechat-miniapp-v1) | 手机界面 | 已有 uni-app 微信小程序范例。选择微信入口时再评估。 |
| [lechat-vue](https://github.com/uniai-lab/lechat-vue) | 手机界面 | 旧版聊天交互可参考，接口配置需重新核对。 |
| [uniai-maas](https://github.com/uniai-lab/uniai-maas) | 工作站 | 参考文件上传、按页检索和请求编排。先拆出检索段。 |
| [GLM-API](https://github.com/uniai-lab/GLM-API) | 工作站 | FastAPI 封装模型服务的例子，可对照流式返回格式。 |
| [pgvector-typescript](https://github.com/uniai-lab/pgvector-typescript) | 工作站 | 需要持久检索时评估 PostgreSQL 向量查询。 |
| [egg-minio](https://github.com/uniai-lab/egg-minio) | 工作站 | 需要存放原文时再引入 MinIO 文件存储。 |
| [egg-sequelize](https://github.com/uniai-lab/egg-sequelize) | 工作站 | Egg 数据库接入范例，供维护服务端时查阅。 |
| [egg-sequelize-typescript](https://github.com/uniai-lab/egg-sequelize-typescript) | 工作站 | 与上一项对照，按服务端代码和依赖版本择一。 |
| [text2image](https://github.com/uniai-lab/text2image) | 暂缓 | Python 文生图服务，与查原文页码无关。 |
| [stable-diffusion-simple](https://github.com/uniai-lab/stable-diffusion-simple) | 暂缓 | 简化图像生成界面，留给独立图像实验。 |
| [midjourney-proxy](https://github.com/uniai-lab/midjourney-proxy) | 暂缓 | 依赖外部绘图服务，本轮文档任务用不到。 |

## 下一次拿 MAG1 怎么测？

**先做局域网原型。** 用一份公开的双语设备手册，在工作站上提取文本并保留 PDF 页序。MAG1 浏览器只提交问题和文档编号。工作站检索相关页面，让模型依据这些页面作答，返回答案、短引文和可点击的来源页。模型服务放在哪里，要在界面上明确标出。工作站转调云服务时，相关文本还会离开局域网。

**再拿 20 个问题验收。** 预先标出 10 个单页问题、5 个跨页问题和 5 个手册没有答案的问题。分别统计前 15 题中证据页找全多少题、后 5 题中能明确说“资料里没有”多少题。另记从手机提交到首段文字出现的时间，以及用户点开引文后能否看到原句。先和手册自带的关键词搜索做同题对照。这是后续试验设计，尚无手机端成绩。

**最后断网再试。** 断开工作站后，已缓存的原文能否打开、问答能否明示服务不可用，都可以单独验证。若获得 FIH 提供的集成接口，再把选中的短段落交给本地翻译，验证断网后能否完成。即便翻译成功，确认 NPU 参与仍需要独立的执行记录。

对 MAG1 来说，第一版最有价值的结果很具体。点一下答案里的“第 7 页”，手机就翻到那一行。
