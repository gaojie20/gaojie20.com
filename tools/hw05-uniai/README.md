# MAG1 · uniai-lab 接口复核 / Local interface checks

[研究报告](https://gaojie20.com/hw05-uniai) · [English report](https://gaojie20.com/hw05-uniai-en) · [Expected CSV](../../site/public/assets/files/hw05-uniai-checks.csv)

在独立目录安装锁定的依赖。复核环境为 Windows、Node.js 24.20.0、npm 11.19.0。安装需要 npm 源。检查只使用本机回环接口和内存中生成的双页文本 PDF，无需手机、真实密钥或模型。库可能在运行目录创建缓存。

Run from this directory. Installation needs access to the npm registry. The checks use a loopback HTTP server and a synthetic PDF in memory. They need no handset, real credentials or model. The library may create a local cache.

```sh
npm ci --ignore-scripts --omit=optional
node check.cjs
```

The server returns fixed responses for five POST requests, including one intentionally invalid route. The vector length follows the requested dimension. The check with only a provider argument reproduces the call shape in [the MaaS helper](https://github.com/uniai-lab/uniai-maas/blob/1d69894478240de999c75c40eb6703d0b4d7ff45/app/service/UniAI.ts#L294-L296). The service itself was not deployed. The final check verifies the order of two text labels. None of the six cases measures inference speed, retrieval quality, OCR accuracy or device compatibility.

The [uniai package](https://www.npmjs.com/package/uniai/v/1.20.1) reports gitHead `a45e28d7301473f7cb08653c7c9ab57e0eca0761`. The [PDF package](https://www.npmjs.com/package/pdf2md-ts/v/1.1.1) reports `50ae90177c79bec31ac9e7940aa8db1fd06a031c`. Run the fixture in a fresh directory. The example stream decoder handles only the flat mock objects generated here.
