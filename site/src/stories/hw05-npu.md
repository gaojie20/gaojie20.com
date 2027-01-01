# MAG1 的 NPU，为什么一处写 8 TOPS，另一处写 10 TOPS？

把 10 除以 8，正好多出 25%。可要说手里这台 MAG1 的 NPU 快了四分之一，还差两份记录。它跑到了多少 MHz？同一项计算又用了多长时间？

**[续篇 · MAG1 的 NPU 跑到 1.2 GHz 了吗？](https://gaojie20.com/hw05-npu-freq)** 六轮共 936 次计算，内核最高记录到 1 GHz 档。

## 先看三个数字各自说的是什么

[紫光展锐的 T9100 规格表](https://www.unisoc.com/cn/product/SmartPhone/T9100)把独立 NPU 列为 **8.0 TOPS**。这张表没有给出对应的 NPU 主频。表里的 2.7 GHz 属于 CPU，不能拿来算这笔账。

[MAGNE.AI 的端侧 AI 页面](https://www.magne.ai/ai.html)把 MAG1 的加速器列为 **IMG PowerVR AX3596**，标明 INT8、1.2 GHz、10 TOPS，并注明依据 ADB 实机资料。能把后两个数字连起来的线索，藏在 [Imagination 的 Open Access 表格](https://www.imaginationtech.com/products/open-access/)里。找到 NNA 那一行，AX3596 对应每周期 4,096 次乘加，厂商给出的参考点恰好也是 1.2 GHz 下 10 TOPS。

## 把 10 TOPS 算一遍

一次乘加包含一次乘法和一次加法，按两次运算计。假设每个周期都能做满 4,096 次乘加，用 MHz 代入就能得到每秒万亿次运算的理论值。

**理论 TOPS = 4,096 × 2 × 频率（MHz）÷ 1,000,000**

| 假设频率 | 理论峰值 | 取整后 |
| ---: | ---: | ---: |
| 800 MHz | 6.5536 TOPS | 7 TOPS |
| 1,000 MHz | 8.1920 TOPS | 8 TOPS |
| 1,200 MHz | 9.8304 TOPS | 10 TOPS |

从 1,000 到 1,200 MHz，频率和理论吞吐都增加 **20%**。先把两端取整再相除，增幅就变成了 **25%**。这里的 1,000 MHz 只用来演算。单凭 8 TOPS，推不出展锐给 T9100 设了哪一档频率。

## 顺着 GitHub 上的 UniAI 往下找

这台手机的[设备记录](https://gaojie20.com/assets/files/hw05-device.json)里，`uniai_testbench` 返回了 1.0.48。搜这个名字，很容易找到 [uniai-lab](https://github.com/orgs/uniai-lab/repositories)。点开 [Other.ts 第 97 行](https://github.com/uniai-lab/uniai/blob/8e7f9559c67f98ebaad1554ae1ce6480628f5f0c/src/providers/Other.ts#L97)，可以看到它把聊天请求发往 `/v1/chat/completions`。这个项目适合统一调用模型服务。要查手机端的执行路径，还得回到 MAGNE.AI 列出的 FIH AI Services 和 UNISOC UniAI。

另一条线索更近些。[richie-leee 的 Android 部署报告](https://github.com/richie-leee/LLM-RK3588S-Android-Deployment-Report/blob/106d0100e637aa15d93cea2d6c4163a6689ca11c/README.md#L460-L478)在展锐 T760 上提到了 `libunillmai.so` 和三个 NPU 算子名。MAG1 的系统目录里也有同名库。即使库名相同，仍要有本机执行记录，才能知道翻译时 Qwen 的哪些计算交给了 NPU。

## 实机上找到的那一行

在这台 MAG1 上，只读列出调频设备，能看到 `/sys/class/devfreq/27100000.npu`。一份公开的 [T820 掌机 RG556 设备树](https://gist.github.com/TheGammaSqueeze/b531bdb68fea9ec9fbf85475db1cb7d4)里，也能搜到 `npu@27100000` 和 `img,ax3xxx-nna`。两台设备的地址能对上。掌机设备树里的 `sprd,npu_freq_default` 只是默认值，不能拿来填 MAG1 的最高频率。

还有一笔账可以用[已发布的 M02-B 单算子数据](https://gaojie20.com/hw05-m02b#npu)来算。取 Qwen 第一层的查询投影，权重重新量化为 INT8，送入 128 行合成数据。只计矩阵乘加，共有 128 × 1,536 × 1,536 × 2 = 603,979,776 次运算。剔除预热后，[11 次同步执行](https://gaojie20.com/assets/files/hw05-m02b-npu.csv)的中位数为 12.081308 毫秒，折合约 **0.0500 TOPS**。这个数包含了这一次 NNAPI 调用计时范围内的开销，只描述这个形状的有效吞吐，无法由此反推 NPU 的最高频率。

下一步要分开核对可选频率、策略上限和负载期间各档位停留的时间。[Linux devfreq 接口说明](https://www.kernel.org/doc/Documentation/ABI/testing/sysfs-class-devfreq)还有一条容易忽略的细节。如果驱动没有实现当前频率回读，`cur_freq` 可能显示目标频率。即使某次读到了 1.2 GHz，也还要用运算量已知、输出校验通过的 INT8 任务单独计时。

**目前能复算的是 10 TOPS 的理论来源。** 展锐列出的 8 TOPS 对应什么频率，MAG1 能在高频停留多久，仍待验证。[此前的 Qwen 测试](https://gaojie20.com/hw05-m02)比较的是 CPU 和 Vulkan GPU，不能用它来填 NPU 的成绩。
