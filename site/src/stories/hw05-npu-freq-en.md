# Did the MAG1 NPU reach 1.2 GHz?

After 240 calls in the first run, the highest frequency in the samples was 307.2 MHz. Yet the kernel had added 32 milliseconds to its 1 GHz counter. The samples alone would have missed that brief jump.

[Part one](https://gaojie20.com/hw05-npu-en) worked backwards from the 8 and 10 TOPS ratings. Six runs on the same MAG1 now give us a firmer answer. **The highest operating point was 1 GHz. All three large-batch runs reached it. Neither the available states nor the measurements showed 1.2 GHz.** A discrepancy between two clock readings still limits what we can say about the physical clock.

## Two ways to catch a frequency change

We sampled the current frequency at intervals. We also read the kernel’s cumulative time in each state before and after each run. A sample captures an instant. The change in the counter can reveal excursions between samples.

| Rows | Run | Calls | Sampled max | At 1 GHz |
| ---: | ---: | ---: | ---: | ---: |
| 128 | 1 | 240 | 307.2 MHz | 32 ms |
| 128 | 2 | 240 | 768 MHz | 0 ms |
| 128 | 3 | 240 | 307.2 MHz | 0 ms |
| 1,024 | 1 | 72 | 1,000 MHz | 888 ms |
| 1,024 | 2 | 72 | 1,000 MHz | 632 ms |
| 1,024 | 3 | 72 | 1,000 MHz | 1,220 ms |

Add the first 32 milliseconds to the 2,740 milliseconds in the last three runs and you get **2,772 milliseconds** at the 1 GHz state. That total covers multiple visits. It tells us little about the longest uninterrupted stretch at that setting. The observation windows also include scheduling and idle time.

## Eight times the work per call

We reused the [M02-B query projection](https://gaojie20.com/hw05-m02b-en#npu) from the first attention block of Qwen2.5-1.5B. We requantized the 1,536 × 1,536 weight matrix to INT8 and selected only `unisoc-npu` through Android NNAPI for a single fully connected operation. The row counts refer to synthetic inputs. This test generates no tokens.

Each call in the first three runs took 128 rows. To keep the device busy for longer per call, we stacked eight copies of the input to make 1,024 rows and set the NNAPI preference to sustained speed. Since two conditions changed together, we cannot attribute the longer time at high frequencies to batch size alone.

The driver’s completion counter rose from 721 to 1,657 across **936 calls**. The increase matched the call count in every run. All output elements were within one quantization step of the reference. Neither idle control recorded a new completion.

## One reading reached 1 GHz. Another stayed at 307.2 MHz.

The handset ran firmware MAG1WW60-1 and reported UMS9620S. The frequency list for `27100000.npu` and the kernel operating point table agreed on six states at **307.2, 384, 500, 614.4, 768 and 1,000 MHz**. Automatic frequency scaling remained enabled. The policy ceiling varied and peaked at 1,000 MHz.

In the 1,024-row runs, 216 samples had an active runtime and a clock gate enable count of one. Of those, 49 showed 1 GHz in `cur_freq`. The target and vendor frequency fields agreed in 47 of those samples. We read the fields in sequence, so a transition could occur between reads.

Across all 408 active samples from both workloads, the common clock tree’s `powervr/clk_rate` stayed at 307.2 MHz. In the last snapshot, the NPU was suspended while the frequency interface still showed 500 MHz. [Linux documents a fallback](https://www.kernel.org/doc/Documentation/ABI/testing/sysfs-class-devfreq) to the target value when a driver lacks current-frequency readback. We could not establish which path this handset uses.

## Back to 8 and 10 TOPS

[Imagination lists 4,096 multiply-accumulates per cycle for the AX3596](https://www.imaginationtech.com/products/open-access/). Counting each as two operations, the 1 GHz state gives a theoretical **8.192 TOPS**, consistent with [UNISOC’s 8 TOPS rating for the T9100](https://www.unisoc.com/en/product/SmartPhone/T9100). At the [1.2 GHz listed by MAGNE.AI](https://www.magne.ai/en/ai.html), the same calculation gives 9.8304 TOPS, or about 10 TOPS.

The kernel recorded the 1 GHz state on this handset and firmware. Verifying the physical clock would take an independent hardware counter. We did not measure peak TOPS, and the result does not establish a limit for other builds or devices.

## Check the six runs

[Six-run summary](https://gaojie20.com/assets/files/hw05-npu-freq.csv) · [36 state counters](https://gaojie20.com/assets/files/hw05-npu-freq-states.csv) · [936 calls](https://gaojie20.com/assets/files/hw05-npu-freq-calls.csv) · [1,133 samples](https://gaojie20.com/assets/files/hw05-npu-freq-samples.csv)

Match rows by input size and run. Subtract `before_ms` from `after_ms` and sum by frequency. For sampled maxima, filter to `runtime=active` and `gate=1` before comparing `cur_hz`. Each run starts at zero elapsed time. Blank vendor frequency values indicate that the field was collected only for 1,024 rows. Frequency scaling and thermal controls remained automatic throughout. We neither locked the clock nor reset any counters.
