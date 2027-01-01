# What are the three NPU jobs on the MAG1?

The built-in Qwen2.5 1.5B A16W8 model adds 84 driver completions per decoded token. We called the three recurring positions A, B and C. Three profiling sessions now point to the same order. **A runs an attention block, B a matrix multiplication and C a feed-forward block.**

## Which library did the phone load?

MAGNE.AI MAG1 build MAG1WW60-1 ships two UniLLM libraries with the same name. Our earlier audit examined the 2,648,416-byte vendor copy. Matching executable segments to the FIH service’s process mappings identified the 1,991,784-byte copy in AiVoiceAssistant as the active library.

Both contain the three names. Reading them in table order would swap the first two assignments. We matched stack samples to the operator dispatch paths in the loaded version.

| Position | Runtime path | Index |
|---|---|---:|
| A | ATTN_BLOCK_NNA | 78 |
| B | MUL_MAT_NNA | 77 |
| C | FFN_BLOCK_NNA | 79 |

## Nine requests and 952 triples

We sent EDGE_ONLY requests and used Android Simpleperf to sample context switches in the LLM service process. Merging consecutive samples from the same path turned 13,857 matching samples into 2,856 runs. Counts matched the driver on each request. All 952 triples followed A, B, C. Merging can hide consecutive calls of the same type, so we checked the driver intervals independently.

Reading timings and counts together delayed timestamps. Only 541 of 924 intervals contained a corresponding sample. We reduced overhead by recording time as soon as the count changed. In this faster run we took the most frequent operator in each interval and left ties and empty intervals undecided.

| Position | Match | Open | Other |
|---|---:|---:|---:|
| A | 364 | 0 | 0 |
| B | 361 | 2 | 1 |
| C | 354 | 9 | 1 |

In all, 1,079 of 1,092 intervals agreed. In intervals 249 and 602 a neighboring operator won by one sample. Agreement was 98.81% in this run. Counter reads may lag and samples can cross interval boundaries.

## How long does the third job take?

Six separate requests ran without Simpleperf. We used 64, 256, 640, 640, 256 and 64 new input tokens and kept the answer fixed at 42. All 3,528 individual durations matched the cumulative time changes. Each column shows the median in microseconds.

| Stage | A | B | C |
|---|---:|---:|---:|
| Prefill | 1,442 | 1,070 | 8,621 |
| Decode | 331 | 244 | 3,513.5 |

C took longest in all 1,176 triples. Driver timings alone cannot locate the end-to-end bottleneck. Compute, weight traffic and host waits need separate tests. We lack joint layer and submission IDs, and the specific matrix behind B remains unknown.
