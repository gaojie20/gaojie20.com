# Three NPU operator names in the MAG1’s UniLLM library

Three names occupy consecutive entries in a single operator table on the MAGNE.AI MAG1. We also matched the companion IMG interfaces. Determining which operations the built-in Qwen model actually runs requires a trace of a generation request.

## A clue from another UNISOC device

An [RK3588S deployment report](https://github.com/richie-leee/LLM-RK3588S-Android-Deployment-Report/blob/106d0100e637aa15d93cea2d6c4163a6689ca11c/README.md#L157-L169) describes earlier tests on the UNISOC T760. The author [lists three NNA operators](https://github.com/richie-leee/LLM-RK3588S-Android-Deployment-Report/blob/106d0100e637aa15d93cea2d6c4163a6689ca11c/README.md#L462-L480) and describes restrictions on loading vendor libraries from an ordinary app. We looked for the same names on the MAG1.

Our handset ran Android 15 build MAG1WW60-1 on UMS9620S. We read five system libraries through an ordinary ADB shell and parsed the ELF files in host memory. SHA-256 digests matched on both sides. Only `libunillmai.so` contained all three exact names.

## Three consecutive entries

| Index | Name | Likely role |
| --- | --- | --- |
| 77 | `MUL_MAT_NNA` | Matrix multiplication |
| 78 | `ATTN_BLOCK_NNA` | Attention block |
| 79 | `FFN_BLOCK_NNA` | Feed-forward block |

Each name occurs once in read-only data. Three adjacent pointers reference them. Earlier entries include NONE, DUP and ADD. MUL_MAT_QUANT immediately precedes the three NNA entries. Indices count from NONE at zero and describe this build only. None of the three names appears as a dynamic function export.

## Matching interfaces

All 95 distinct IMG DNN interface names extracted from UniLLM have definitions in the dynamic symbol table of this phone’s `libimgdnn.so`. These include device discovery, network creation and execution. The IMG library directly depends on `libnnaruntime.so`.

UniLLM does not list IMG DNN as a direct dependency. The IMG library name and dynamic loader imports are consistent with runtime loading. UniLLM also contains the labels a16w4 and a16w8. The installed model is named `Qwen2.5-1.5B-a16w8-feo.unillm`. The selected backend remains unverified.

## What would prove execution?

The [936 calls in our frequency study](https://gaojie20.com/hw05-npu-freq-en) used NNAPI to run an isolated query projection. Matching driver counts cannot attribute those calls to any of the three operators.

The next test needs to correlate model identity, input, output, backend selection and operator execution within a single request. A change in frequency or driver counters alone establishes device activity.

[Download the three records](https://gaojie20.com/assets/files/hw05-npu-ops.csv) · [MAG1 studies](https://gaojie20.com/hw05-en)
