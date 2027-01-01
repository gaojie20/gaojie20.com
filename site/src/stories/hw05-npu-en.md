# Why does the MAG1 NPU have two ratings, 8 and 10 TOPS?

Dividing 10 by 8 gives a tidy 25% gain. To claim that this MAG1 actually runs a quarter faster, we would need two more records. What clock did the NPU reach, and how long did it take to finish the same work?

**[Part 2 · Did the MAG1 NPU reach 1.2 GHz?](https://gaojie20.com/hw05-npu-freq-en)** The highest kernel state across 936 calls was 1 GHz.

## Where the ratings come from

[UNISOC lists the T9100 NPU](https://www.unisoc.com/en/product/SmartPhone/T9100) at **8.0 TOPS**. Its product page gives no corresponding NPU clock. The 2.7 GHz figure on that page belongs to the CPU.

[MAGNE.AI identifies the accelerator](https://www.magne.ai/en/ai.html) as an **IMG PowerVR AX3596** and lists INT8, 1.2 GHz and 10 TOPS in its ADB device profile. The link between those last two numbers appears in the NNA row of [Imagination’s Open Access table](https://www.imaginationtech.com/products/open-access/). The AX3596 performs up to 4,096 multiply-accumulates per cycle. Imagination gives the same reference rating of 10 TOPS at 1.2 GHz.

## Reconstructing the 10 TOPS figure

Count one multiplication and one addition as two operations. If the accelerator completes all 4,096 multiply-accumulates every cycle, this formula gives the theoretical peak in trillions of operations per second.

**Peak TOPS = 4,096 × 2 × clock (MHz) ÷ 1,000,000**

| Assumed clock | Theoretical peak | Rounded |
| ---: | ---: | ---: |
| 800 MHz | 6.5536 TOPS | 7 TOPS |
| 1,000 MHz | 8.1920 TOPS | 8 TOPS |
| 1,200 MHz | 9.8304 TOPS | 10 TOPS |

From 1,000 to 1,200 MHz, clock speed and theoretical throughput both rise by **20%**. Round each result first and the apparent gain becomes **25%**. The 1,000 MHz row is a worked example. The 8 TOPS rating alone cannot tell us which clock UNISOC used.

## Following the UniAI trail on GitHub

On our MAG1, [the device record](https://gaojie20.com/assets/files/hw05-device.json) shows version 1.0.48 from `uniai_testbench`. A search for UniAI turns up [uniai-lab](https://github.com/orgs/uniai-lab/repositories). Look at [line 97 of Other.ts](https://github.com/uniai-lab/uniai/blob/8e7f9559c67f98ebaad1554ae1ce6480628f5f0c/src/providers/Other.ts#L97) and you’ll see a chat request going to `/v1/chat/completions`. That library provides a common interface to model services. For inference on the phone, MAGNE.AI points to FIH AI Services and UNISOC UniAI.

[An Android deployment report by richie-leee](https://github.com/richie-leee/LLM-RK3588S-Android-Deployment-Report/blob/106d0100e637aa15d93cea2d6c4163a6689ca11c/README.md#L460-L478) mentions `libunillmai.so` and three NPU operator names on a UNISOC T760. A library with the same name appears on the MAG1. It would take a trace on this handset to tell which Qwen operations reach the NPU during translation.

## One line from the handset

A read-only listing on the MAG1 shows `/sys/class/devfreq/27100000.npu`. Search the [public device tree for the T820-based RG556 handheld](https://gist.github.com/TheGammaSqueeze/b531bdb68fea9ec9fbf85475db1cb7d4) and you’ll find `npu@27100000` and `img,ax3xxx-nna`. The addresses match. The handheld’s `sprd,npu_freq_default` describes a default on that device and tells us little about the MAG1’s maximum clock.

Our [published M02-B single-operator test](https://gaojie20.com/hw05-m02b-en#npu) gives us another calculation we can check. We requantized the first Qwen query projection to INT8 and fed it 128 rows of synthetic inputs. Counting the matrix operations alone gives 128 × 1,536 × 1,536 × 2 = 603,979,776 operations. The [11 timed calls after warm-up](https://gaojie20.com/assets/files/hw05-m02b-npu.csv) had a median synchronous execution time of 12.081308 ms, or about **0.0500 TOPS**. This effective rate includes overhead within the timed NNAPI call. It describes this matrix shape and cannot establish the maximum NPU clock.

The next check needs to separate available frequencies, the policy ceiling and time spent at each clock under load. The [Linux devfreq documentation](https://www.kernel.org/doc/Documentation/ABI/testing/sysfs-class-devfreq) flags a subtlety. If the driver cannot read back the current clock, `cur_freq` can show the target instead. Even a 1.2 GHz reading would still leave us with an INT8 workload to time, with a known operation count and verified output.

**The arithmetic explains the 10 TOPS reference rating.** The clock behind UNISOC’s 8 TOPS and the time the MAG1 can sustain a high clock remain open questions. Our [earlier Qwen test](https://gaojie20.com/hw05-m02-en) measured CPU and Vulkan GPU runs only.
