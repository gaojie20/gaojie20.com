# Does the MAG1 use its NPU while generating text?

We asked the MAGNE.AI MAG1 to describe moonlight on a lake using its built-in Qwen2.5 1.5B A16W8 model. Between the first and last pieces of text, the NPU completed **1,465 more driver jobs** in a 4.52-second window.

## From a model file to a device handle

Our previous audit found three NNA operator names in UniLLM. We wanted to know whether the IMG PowerVR AX3596 participates when the phone answers a question.

On Android 15 build MAG1WW60-1, we sent synthetic prompts over USB to the existing MAG1 AI Probe in `EDGE_ONLY` mode. The client bound to FIH’s LlmService. The same service process mapped the factory `Qwen2.5-1.5B-a16w8-feo.unillm` file and opened `/dev/vha0`. We installed no software or weights. The network remained available.

We used privileged read-only access on this userdebug build to inspect the process and the driver’s `cnn_kicks_completed` counter. Across ten requests in two sessions, it rose from 1,657 to 9,049. Idle intervals showed zero change. The driver reported no failures, aborts or cancellations.

## Four identical questions, 252 completions each

| Task | Runs | Jobs per run |
|---|---:|---:|
| 17 + 25 | 4 | 252 |
| 29 + 34 | 1 | 252 |
| Echo a random code | 3 | 840, 840, 1,008 |
| List 1 through 25 | 1 | 1,512 |
| Describe the lake | 1 | 1,932 |

All ten requests returned text. The model copied all three codes exactly and answered all five sums correctly. It used an ellipsis in the list, skipping most of the numbers.

## Did the activity stop after loading?

The lake description produced its first text at 760 ms and its last at 6,002 ms. We bounded the request using phone uptime snapshots, narrowed that interval using the callback timings and trimmed another 100 ms from each side. Across the highlighted 52 samples, completions rose from 6,216 to 7,681.

The counter covers the whole device. Taken together, the device handle, idle intervals and sustained activity during streaming support **AX3596 participation in generation**. The split of work between CPU and NPU remains unknown.

## Why 84?

The greatest common divisor of the ten increments is 84. Two code echoes took the same number of jobs but produced eight and nine callback chunks. The API provided no token count. We need to vary input and output lengths independently and look for operator traces before interpreting this pattern.

The first request included startup and loading. Its first text took 22.602 seconds. The next nine ranged from 745 to 1,822 ms with a median of 822 ms. This client-side callback latency cannot be ranked directly against the GGUF measurements in M02-B.
