# MAG1 的 UniLLM 里有哪三个 NPU 算子？

在 MAGNE.AI MAG1 上，三个名字紧挨着排在同一张算子名称表里。我们还找到了配套的 IMG 接口。内置 Qwen 生成文本时究竟用了哪几项，仍需要逐算子的执行记录。

## 线索来自另一台展锐设备

一份以 RK3588S 为主的[部署报告](https://github.com/richie-leee/LLM-RK3588S-Android-Deployment-Report/blob/106d0100e637aa15d93cea2d6c4163a6689ca11c/README.md#L157-L169)提到，作者早期也测试过展锐 T760。作者[列出三个 NNA 算子名称](https://github.com/richie-leee/LLM-RK3588S-Android-Deployment-Report/blob/106d0100e637aa15d93cea2d6c4163a6689ca11c/README.md#L462-L480)，并记录了普通应用加载运行库时遇到的限制。我们在 MAG1 上从这三个名字查起。

测试机运行 Android 15，固件为 MAG1WW60-1，平台标识 UMS9620S。通过普通 ADB shell 读取五个系统库，在电脑内存中解析 ELF 文件。每份库都比对了手机端与电脑端的 SHA-256。只有 `libunillmai.so` 同时包含这三个完整名称。

## 三个名字怎样排在一起？

| 表内位置 | 名称 | 按名称推测的用途 |
| --- | --- | --- |
| 77 | `MUL_MAT_NNA` | 矩阵乘法 |
| 78 | `ATTN_BLOCK_NNA` | 注意力计算块 |
| 79 | `FFN_BLOCK_NNA` | 前馈网络计算块 |

三个名称在只读数据区各出现一次。更有说服力的是，库里还有三个连续的指针引用它们。沿表向前可以看到 NONE、DUP、ADD 等操作名，紧邻它们的上一项是 MUL_MAT_QUANT。表内位置从 NONE 记作 0，只用于复核此版本的排列顺序。三个名称都没有对应的同名动态导出函数。

## 接口能对上，调用还要另查

从 UniLLM 库提取的 95 个不同 IMG DNN 接口名，全部能在本机 `libimgdnn.so` 的动态符号表中找到定义，包括设备枚举、构建网络和执行网络。IMG DNN 库直接依赖 `libnnaruntime.so`。

UniLLM 的直接依赖表里没有 IMG DNN。库内同时出现了 IMG 库名和动态装载接口，符合运行时加载的特征。库里还有 a16w4 和 a16w8 两种标签，手机预装的模型文件名为 `Qwen2.5-1.5B-a16w8-feo.unillm`。这些信息给出了下一步核查方向，尚未说明运行时选择了哪个后端。

## 怎样才算验证了执行？

[上一次的 936 次计算](https://gaojie20.com/hw05-npu-freq)走的是 NNAPI，测量对象是单独取出的查询投影。即使驱动完成计数完全吻合，也不能把这些调用归到上表中任何一项。

下一步要把同一次请求的内置模型标识、输入输出、后端分配和算子执行记录对应起来。只有频率或驱动计数变化时，结论仍应停留在设备活动这一层。

[下载三项核对数据](https://gaojie20.com/assets/files/hw05-npu-ops.csv) · [返回 MAG1 研究](https://gaojie20.com/hw05)
