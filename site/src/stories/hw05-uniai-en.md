# Which of the 14 uniai-lab projects could help the MAG1?

Open an equipment manual on a MAG1 and ask which frequencies the device supports. If a tap on the answer brings up the original page, you can check the units and footnotes immediately. After reviewing [14 public repositories from uniai-lab](https://github.com/orgs/uniai-lab/repositories), that is the feature I would build first.

**I would use the MAG1 to ask questions and read the evidence. A workstation would connect to model services with `uniai` and preserve page order with `pdf2md`.** I would borrow the retrieval logic from `uniai-maas` and test whether it finds the right pages before deploying the full platform. This design needs a connection to the workstation. Offline translation would use a separate vendor interface.

## Two projects share a name

Earlier notes followed the NPU in the MAG1. Our [device record](https://gaojie20.com/assets/files/hw05-device.json) lists UniAI 1.0.48, and [six test runs](https://gaojie20.com/hw05-npu-freq-en) showed the kernel entering the 1 GHz state. A search for UniAI on GitHub might suggest that we had found the development kit for that accelerator.

The [Other adapter in uniai](https://github.com/uniai-lab/uniai/blob/a45e28d7301473f7cb08653c7c9ab57e0eca0761/src/providers/Other.ts#L45-L105) sends HTTP requests for chat and embeddings. [MAGNE.AI describes a different path on the phone](https://www.magne.ai/en/ai.html). An app uses the FIH SDK or AAR to call FIH AI Services. The runtime assigns work to the available processors. The vendor describes local Qwen2.5 1.5B as a translation component and makes access subject to integration arrangements.

[Our firmware study](https://gaojie20.com/hw05-npu-ops-en) found three NNA operator names in UniLLM. Those names alone do not establish that an app can call them. I found no direct dependency between the two projects. Receiving a reply through the GitHub client would tell us nothing about whether the handset used its built-in Qwen model or ran any operators on the AX3596.

## An extra /v1 changes the destination

I ran the npm releases [uniai 1.20.1](https://www.npmjs.com/package/uniai/v/1.20.1) and [pdf2md-ts 1.1.1](https://github.com/uniai-lab/pdf2md/blob/50ae90177c79bec31ac9e7940aa8db1fd06a031c/package.json) on Windows with Node.js 24.20.0. Five requests went to a loopback server with fixed replies. The sixth check used a two-page PDF generated in memory. No phone, running model or cloud document service took part.

| Check | Observation |
| --- | --- |
| Chat | The client extracted MAG1 from a fixed reply. |
| Streaming chat | The server sent MAG and then 1. The two pieces joined to form MAG1. |
| Two input texts | The request defaulted to 1,024 dimensions. The mock server returned two synthetic vectors. |
| Provider only | The model field was empty. The dimension remained 1,024. |
| Base URL ending in /v1 | The client added a second version segment. The mock server returned 404 as designed. |
| Two-page text PDF | Amber 307 stayed on page one and Teal 768 on page two. |

The fifth check is easy to repeat. Set `Other.api` to the service root and the client requests `/v1/chat/completions`. Include `/v1` in the base URL and the path becomes `/v1/v1/chat/completions`. When connecting a self-hosted service, check the path arriving at the server before debugging model loading. This observation applies to the tested release and mock routes.

The fourth result also matters. [The MaaS embedding helper](https://github.com/uniai-lab/uniai-maas/blob/1d69894478240de999c75c40eb6703d0b4d7ff45/app/service/UniAI.ts#L294-L296) specifies just the provider. Repeating that call with our client release left the model name empty. A server that requires a named model will need an explicit setting. We reproduced the call pattern without deploying MaaS.

[Download the six results](https://gaojie20.com/assets/files/hw05-uniai-checks.csv) · [Reproduction script and dependency lockfile](https://github.com/gaojie20/gaojie20.com/tree/main/tools/hw05-uniai)

## How does an answer get back to the right page?

[The MaaS file processor](https://github.com/uniai-lab/uniai-maas/blob/1d69894478240de999c75c40eb6703d0b4d7ff45/app/service/Util.ts#L120-L124) labels each extracted page starting at one. [The retrieval code](https://github.com/uniai-lab/uniai-maas/blob/1d69894478240de999c75c40eb6703d0b4d7ff45/app/service/UniAI.ts#L137-L147) retains a resource ID, page number and text. With those fields, the phone can open the source file at the cited page. A cover can put the printed page numbers out of step with the PDF, so the interface should label PDF positions explicitly.

Three checks come first. Use the same embedding model and version for indexing and queries. Verify the vector dimension against [the local embedding table](https://github.com/uniai-lab/uniai-maas/blob/1d69894478240de999c75c40eb6703d0b4d7ff45/app/model/Embedding2.ts#L24-L56), which specifies 1,024 dimensions, and rebuild the index when required. Finally, check tables across pages, two-column layouts and scans. Our simple PDF establishes page order only for that fixture.

## All 14 repositories

These are proposed roles for the MAG1 project. We ran the npm packages associated with the first two repositories. The remaining assessments come from public documentation, dependencies or source code. Some components overlap.

| Repository | Suggested role | What to use |
| --- | --- | --- |
| [uniai](https://github.com/uniai-lab/uniai) | Pilot | Use the Other provider on a workstation to send chat and embedding requests. Tested locally. |
| [pdf2md](https://github.com/uniai-lab/pdf2md) | Pilot | Extract text on the workstation and retain page order. Checked with a two-page fixture. |
| [lechat-pro](https://github.com/uniai-lab/lechat-pro) | Client | Adapt the Vue document chat view for reading answers and sources on a phone. |
| [lechat-miniapp-v1](https://github.com/uniai-lab/lechat-miniapp-v1) | Client | Study this uni-app example if a WeChat mini program is needed. |
| [lechat-vue](https://github.com/uniai-lab/lechat-vue) | Client | Review the earlier chat UI and recheck its API assumptions. |
| [uniai-maas](https://github.com/uniai-lab/uniai-maas) | Host | Study file ingestion, page retrieval and orchestration. Start with retrieval. |
| [GLM-API](https://github.com/uniai-lab/GLM-API) | Host | Use the FastAPI model wrapper to compare streaming response formats. |
| [pgvector-typescript](https://github.com/uniai-lab/pgvector-typescript) | Host | Evaluate PostgreSQL vector queries for a persistent index. |
| [egg-minio](https://github.com/uniai-lab/egg-minio) | Host | Add MinIO object storage only if original files must be retained. |
| [egg-sequelize](https://github.com/uniai-lab/egg-sequelize) | Host | Consult the Egg database integration for backend maintenance. |
| [egg-sequelize-typescript](https://github.com/uniai-lab/egg-sequelize-typescript) | Host | Compare the TypeScript integration with the preceding plugin before choosing one. |
| [text2image](https://github.com/uniai-lab/text2image) | Defer | The Python image generator adds no page retrieval capability. |
| [stable-diffusion-simple](https://github.com/uniai-lab/stable-diffusion-simple) | Defer | Reserve this simplified image UI for a separate study. |
| [midjourney-proxy](https://github.com/uniai-lab/midjourney-proxy) | Defer | The external image service falls outside the document workflow. |

## What would we test on a MAG1?

**Start on the local network.** Use a public bilingual manual. The workstation extracts the text and preserves PDF positions. The MAG1 browser submits a question and document ID. The workstation retrieves pages, asks the model to answer from them and returns the answer, a short quotation and a link to the source. Show where inference runs. If the workstation forwards text to a cloud model, those excerpts leave the local network.

**Prepare 20 questions in advance.** Label ten with answers on one page, five requiring multiple pages and five with no answer in the manual. For the first 15, count questions where all necessary pages were retrieved. For the last five, count correct abstentions. Time the wait from submission to the first visible text and check whether each link opens the cited passage. Compare the same questions with keyword search in the manual. These are plans for a handset trial.

**Then disconnect.** Check whether cached pages still open and whether the app clearly reports the unavailable service. If FIH grants access to its integration interface, pass a selected passage to the local translator and repeat offline. Demonstrating NPU use would still require an independent execution trace.

The first milestone is simple. Tap “page 7” in an answer and land on the line that supports it.
