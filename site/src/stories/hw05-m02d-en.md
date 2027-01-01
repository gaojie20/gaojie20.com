# Why does the MAG1 NPU count jobs in multiples of 84?

We kept the answer fixed at 42. Going from 64 to 65 new input tokens raised the driver count from 252 to 336. At 129 tokens it rose to 420. Each extra decoded token also added 84 jobs.

## One formula fits 45 requests

**N = 84 × (⌈(P − C) / 64⌉ + D)**

N is the change in the VHA completion counter. FIH’s llmsdk log supplies the prefill length P including the template, the cached prefix length C and the decoded token count D. Subtract C from P, divide by 64 and round up. Each input block and each decoded token accounts for 84 completions.

We ran the built-in Qwen2.5 1.5B A16W8 model in EDGE_ONLY mode on a MAGNE.AI MAG1 running Android 15 build MAG1WW60-1. Five sessions produced 77 input blocks and 166 decoded tokens, totaling 20,412 jobs. Every prediction matched. Idle counts stayed flat.

## One token reveals the boundary

The first 21 trials were consistent with block sizes of 64, 65, 66 or 67. After adding cases on either side of the boundaries, only 64 fit among integer sizes from 1 through 1,024 in this formula.

| New tokens | Blocks | Reply | Jobs |
|---|---:|---:|---:|
| 63, 64 | 1 | 42 | 252 |
| 65 | 2 | 42 | 336 |
| 127, 128 | 2 | 42 | 336 |
| 129 | 3 | 42 | 420 |
| 256 | 4 | 42 | 504 |
| 544 | 9 | 42 | 924 |

The cached prefix was always 12 tokens. The data cannot distinguish subtracting the observed cache length from a fixed offset of 12. We tested 15–544 new tokens and 1–12 decoded tokens. Other firmware, caching policies and longer contexts remain open.

## Inside each set of 84

For the last eight requests we sampled individual jobs using privileged read-only access on this userdebug build. We kept a duration only if counts stayed stable during the read, IDs were consecutive and the cumulative time change matched the last job time. Of 5,040 jobs, 4,269 passed. Missing samples remain blank. Frequent polling can affect throughput.

**The third job took longest in all 1,421 complete triples.** Each column gives the median of all valid readings at that position, in microseconds.

| Stage | A | B | C |
|---|---:|---:|---:|
| Prefill | 1,438 | 1,066 | 8,622 |
| Decode | 328 | 240 | 3,513 |

In the final six requests, every available reading above 2,000 microseconds fell on the third beat and every observed third beat passed that threshold. We split third-job times at 6,000 microseconds and searched all triple boundaries for the transition with the fewest errors. All six estimates matched the predicted end of prefill. This retrospective check included three outliers.

[Qwen’s public configuration](https://huggingface.co/Qwen/Qwen2.5-1.5B-Instruct/blob/main/config.json) lists 28 layers. Each set of 84 jobs holds 28 triples, consistent with three submissions per layer. The driver supplied no layer IDs and the logs contained no MUL_MAT_NNA, ATTN_BLOCK_NNA or FFN_BLOCK_NNA events. The order of names in a library cannot identify A, B and C.
