# Model candidates on OpenRouter (2026-11-16)

Free check for pending step 2 (pick the model list). **No model calls were made.**

- Sources: `GET https://openrouter.ai/api/v1/models` (469 models) and
  `GET https://openrouter.ai/api/v1/models/<id>/endpoints`, both fetched **without** the API key, 2026-11-16 ~21:04 UTC.
- Key usage (`GET /api/v1/key`, free): **$1.157583421** before (21:04:22 UTC) and **$1.157583421** after
  (21:04:55 UTC). Unchanged. Limit $5, $3.842 left.

## How to read the table

- **List price** = the `pricing` on the main model list, in US$ per million tokens (input / output). This is
  OpenRouter's headline price. Individual providers often charge less or more (shown per provider).
- **Reasoning** = whether `reasoning` is in the model's `supported_parameters` (i.e. you can set a reasoning
  effort, like gpt-oss's "medium").
- **Providers** = `provider (quantization, input/output $ per M)`. Quantization is how much the model's
  numbers were compressed to run cheaper: bf16/fp16 = full precision, fp8 = half size, fp4/int4 = quarter
  size (cheaper, can lose some accuracy). `unknown` = the provider doesn't say.
- ⚠ = the endpoint's `status` was not 0 (OpenRouter reports it as degraded or unavailable right now).
- A tag like `/flex` or `/priority` is the same provider at a different speed tier.

## Table

| Candidate | Exact model ID | List price in / out ($/M) | Reasoning | Providers (quantization, in/out $/M) |
|---|---|---|---|---|
| gpt-oss-120b | `openai/gpt-oss-120b` | 0.15 / 0.60 | yes | Near AI (fp4, 0.03/0.15); Venice (int4, 0.03/0.15); CoreWeave (fp4, 0.03/0.17); DekaLLM (bf16, 0.03/0.18); AkashML (fp4, 0.03/0.187); PrimeIntellect (fp4, 0.035/0.075); DeepInfra (bf16, 0.037/0.17); Crusoe (bf16, 0.05/0.25); Sail Research (fp4, 0.06/0.40); DigitalOcean (unknown, 0.06/0.42); Mancer 2 (fp8, 0.08/0.375); Google Vertex (unknown, 0.09/0.36); BaseTen (fp4, 0.10/0.50; also a /us endpoint); Parasail (fp4, 0.10/0.75; /fast fp4 0.15/0.75); SambaNova (unknown, 0.14/0.95); Nebius (fp4, 0.15/0.60); SiliconFlow (fp8, 0.15/0.60); Groq (unknown, 0.15/0.60); Cerebras (fp16, 0.35/0.75); Amazon Bedrock (unknown, 0.15/0.60) ⚠ both endpoints; Together (unknown, 0.15/0.60) ⚠ |
| gpt-oss-20b (reference) | `openai/gpt-oss-20b` | 0.075 / 0.30 | yes | Darkbloom (fp8, 0.018/0.09); AkashML (fp4, 0.018/0.09); PrimeIntellect (fp4, 0.02/0.03); DekaLLM (bf16, 0.029/0.14); CoreWeave (fp4, 0.03/0.13); DeepInfra (bf16, 0.03/0.14; /flex 0.024/0.112 ⚠); Parasail (fp4, 0.03/0.15); SiliconFlow (fp8, 0.04/0.18); Amazon Bedrock (unknown, 0.07/0.15; also eu-west-1); Groq (unknown, 0.075/0.30) |
| Qwen3 235B-A22B Thinking 2507 | `qwen/qwen3-235b-a22b-thinking-2507` | 0.45 / 3.50 | yes | Venice (fp8, 0.45/3.50) — **only one provider** |
| MiniMax M2.1 | **NOT FOUND** | — | — | — |
| Mistral Large 3 | `mistralai/mistral-large-2512` | 0.50 / 1.50 | no | Mistral (unknown, 0.50/1.50, "zdr" = zero data retention); Mistral EU (unknown, 0.55/1.65) |
| DeepSeek V3 0324 | `deepseek/deepseek-chat-v3-0324` | 0.29 / 1.14 | no | SiliconFlow (fp8, 0.25/1.00); GMICloud (fp8, 0.29/1.14) |
| Llama 3.1 70B Instruct | `meta-llama/llama-3.1-70b-instruct` | 0.72 / 0.72 | no | Amazon Bedrock (unknown, 0.72/0.72) — **only one provider** |
| Llama 3.3 70B Instruct | `meta-llama/llama-3.3-70b-instruct` | 0.71 / 0.71 | no | DeepInfra turbo (fp8, 0.10/0.32); AkashML (fp8, 0.20/0.52); Cloudflare (fp8, 0.293/2.253, 24k context); Groq (unknown, 0.59/0.79); SambaNova turbo (unknown, 0.60/1.20); CoreWeave (fp16, 0.71/0.71); Google Vertex (unknown, 0.72/0.72; also us-central1); Parasail (fp8, 0.22/0.50) ⚠ |
| MedGemma 27B | **NOT FOUND** | — | — | — |
| MedGemma 4B | **NOT FOUND** | — | — | — |
| Gemma 3 27B | `google/gemma-3-27b-it` | 0.08 / 0.35 | no | DeepInfra (fp8, 0.08/0.16; /flex 0.064/0.128; /priority 0.12/0.24); NextBit (fp8, 0.08/0.35); Parasail (fp8, 0.08/0.45); Nebius (fp8, 0.10/0.30, 110k context) |
| Gemma 3 4B | `google/gemma-3-4b-it` | 0.05 / 0.10 | no | Parasail (bf16, 0.04/0.05); DeepInfra (bf16, 0.05/0.10; /flex 0.04/0.08; /priority 0.075/0.15) |
| Mistral Small 3.1 | `mistralai/mistral-small-3.1-24b-instruct` | 0.351 / 0.555 | no | Cloudflare (unknown, 0.351/0.555) — **only one provider** |
| Mistral Small 3.2 (alternative) | `mistralai/mistral-small-3.2-24b-instruct` | 0.10 / 0.30 | no | DeepInfra (fp8, 0.075/0.20; /flex 0.06/0.16; /priority 0.1125/0.30); Venice (fp8, 0.0938/0.25); Mistral EU (unknown, 0.10/0.30, 32k context); Parasail (bf16, 0.09/0.30) ⚠ |
| Llama 3.1 8B Instruct | `meta-llama/llama-3.1-8b-instruct` | 0.02 / 0.04 | no | DeepInfra (fp8, 0.02/0.04); Groq (unknown, 0.05/0.08); Cloudflare (fp8, 0.152/0.287, 32k context); CoreWeave (bf16, 0.22/0.22) |

## Other versions on the list (which one is the main paid one)

- **gpt-oss-120b / gpt-oss-20b:** each also has a `:batch` variant (`openai/gpt-oss-120b:batch` 0.0296/0.136,
  `openai/gpt-oss-20b:batch` 0.024/0.112). Main paid IDs are the ones without a suffix. Unrelated:
  `openai/gpt-oss-safeguard-20b` (a safety-classifier version, not the same model). No `:free` variants.
- **Qwen3 235B:** `qwen/qwen3-235b-a22b-thinking-2507` (thinking, reasoning on) vs
  `qwen/qwen3-235b-a22b-2507` (Instruct 2507, no reasoning parameter, 0.14/0.80; providers DeepInfra fp8
  [main endpoint ⚠], Parasail fp8, Venice fp8, Nebius fp8). The Thinking one is the candidate asked for.
- **MiniMax:** no M2.1. Listed versions: `minimax/minimax-m2.5` (0.295/1.20), `minimax/minimax-m2.7`
  (0.21/0.84), `minimax/minimax-m3` (0.30/1.20, plus `:batch`), `minimax/minimax-m3.1-flash` (0.075/0.30).
  All have reasoning. "M2.1" appears only inside M2.5's description. Endpoints not fetched (not candidates).
- **Mistral Large:** `mistralai/mistral-large-2512` is "Mistral Large 3 2512" (main paid one). Older:
  `mistralai/mistral-large-2407` and `mistralai/mistral-large` (both 2.00/6.00). Newer:
  `mistralai/mistral-large-4-0` (Large 4, 0.70/2.10, reasoning).
- **DeepSeek V3:** `deepseek/deepseek-chat-v3-0324` is the March 2025 version asked for. Others:
  `deepseek/deepseek-chat` (original V3, Dec 2024, 0.2574/1.0287), `deepseek/deepseek-chat-v3.1`,
  `deepseek/deepseek-v3.1-terminus`, `deepseek/deepseek-v3.2-exp`, `deepseek/deepseek-v3.2` (all with reasoning).
- **MedGemma:** "medgemma" / "med-gemma" does not appear anywhere in the model list (IDs, names or
  descriptions). Gemma 4 exists (`google/gemma-4-31b-it`, `google/gemma-4-26b-a4b-it`, each with a `:free`
  variant), plus `google/gemma-3-12b-it` and `google/gemma-2-27b-it`.
- **Mistral Small:** 3.1 is listed but only on Cloudflare, at ~3.5× the input price of 3.2. Also listed:
  `mistralai/mistral-small-24b-instruct-2501` (Small 3) and `mistralai/mistral-small-2603` (Small 4, reasoning).
- **Llama:** no `:free` variants for the 70B or 8B models. Unrelated fine-tune with a similar name:
  `aion-labs/aion-rp-llama-3.1-8b`.

## Things worth noticing (not decisions)

- **Single-provider models** (Qwen3 Thinking on Venice, Llama 3.1 70B on Bedrock, Mistral Small 3.1 on
  Cloudflare): if that one provider has an outage or rate limit, there's no fallback.
- **Quantization differs by provider** for gpt-oss-120b (fp4, int4, fp8, bf16, fp16). Scores could shift
  slightly depending on which provider OpenRouter routes to, so it may be worth pinning a provider.
- **No candidate has a `:free` variant**, except via the Gemma 4 models (not on the list).

---

# Part 2 (2026-11-16, later): provider pinning, release precision, medical models

All free: no model calls. Sources: medarc-eval code, a local fake server, Hugging Face model files, and
OpenRouter's public `/endpoints` lists fetched without the key at ~21:40 UTC.

## 1. Can medarc-eval pin an OpenRouter provider? **Yes, with no code change.**

**How it works in the code** (`medarc_verifiers/utils/sampling_args.py`, `_sanitize_openai_chat` →
`_move_compatible_extras_to_extra_body`): any key in `--sampling-args` that isn't a standard OpenAI chat
parameter is moved into `extra_body`, and the OpenAI library merges `extra_body` into the top level of the
JSON it sends. `provider` isn't a standard OpenAI parameter, so it goes the same route as `reasoning` (which
we already verified on 2026-11-11). Only `model`, `messages`, `input`, `prompt`, `tools`, `system` and
`extra_headers` are dropped.

**Proof on the local fake server** (`scripts/mock_judge_server.py` on port 8765, fake key, 1 MedQA question,
`--no-save-results`, Hugging Face offline). Command:

```bash
FAKE_KEY=dummy HF_DATASETS_OFFLINE=1 HF_HUB_OFFLINE=1 uv run medarc-eval medqa \
  -m openai/gpt-oss-120b -b http://127.0.0.1:8765/v1 -k FAKE_KEY -n 1 -r 1 -c 1 --no-save-results \
  --sampling-args '{"reasoning": {"effort": "medium"}, "provider": {"order": ["deepinfra"], "allow_fallbacks": false}}'
```

The dry run showed both under `sampling_args.extra_body`. The exact body the fake server received at
`/v1/chat/completions` (message text trimmed here):

```json
{
  "model": "openai/gpt-oss-120b",
  "messages": [
    {"role": "system", "content": "Please reason step by step, then give your final answer within <answer>...</answ…(trimmed)"},
    {"role": "user", "content": "Question:A junior orthopaedic surgery resident is completing a carpal tunnel rep…(trimmed)"}
  ],
  "n": 1,
  "reasoning": {"effort": "medium"},
  "provider": {"order": ["deepinfra"], "allow_fallbacks": false}
}
```

`provider` sits at the top level next to `reasoning`, which is where OpenRouter expects it. In HealthBench
`--sampling-args` applies only to the tested model, so this setting doesn't affect the grader.

**Still to confirm on the first paid run (can't be checked for free):**
- That OpenRouter accepts the exact provider name we use. `order` takes provider slugs such as
  `"deepinfra"`. Several providers serve one model at more than one precision (e.g. DeepInfra bf16 vs fp8),
  so also add `"quantizations": ["bf16"]` (or `"fp8"` / `"fp4"`). Then OpenRouter can't route to a different
  precision from the same provider.
- Which provider actually answered. The OpenRouter Activity page shows the provider for each request. Check
  it for the first few requests of each model.

## 2. Release precision and recommended provider

**Official release precision** (from each Hugging Face repo's weight metadata and config, checked 2026-11-16):

| Model (OpenRouter ID) | Hugging Face repo | Release precision | Evidence |
|---|---|---|---|
| `openai/gpt-oss-120b` | openai/gpt-oss-120b | **MXFP4** (4-bit) for the MoE weights; attention, router, embeddings in BF16 | config `quant_method: mxfp4`; card: "post-trained with MXFP4… All evals were performed with the same MXFP4 quantization" |
| `openai/gpt-oss-20b` | openai/gpt-oss-20b | **MXFP4** (same layout) | config `quant_method: mxfp4` |
| `qwen/qwen3-235b-a22b-thinking-2507` | Qwen/Qwen3-235B-A22B-Thinking-2507 | **BF16** | weights all BF16, `torch_dtype: bfloat16` |
| `meta-llama/llama-3.3-70b-instruct` | meta-llama/Llama-3.3-70B-Instruct (gated) | **BF16** | weight metadata all BF16 |
| `mistralai/mistral-large-2512` | mistralai/Mistral-Large-3-675B-Instruct-2512 | **FP8** | card: "instruct post-trained version in **FP8**"; params.json `FP8_BLOCK` (BF16 and NVFP4 copies published separately) |
| `deepseek/deepseek-chat-v3-0324` | deepseek-ai/DeepSeek-V3-0324 | **FP8** (e4m3, 128×128 blocks) | config `quant_method: fp8`; weights mostly F8_E4M3 |
| `google/gemma-3-27b-it` | google/gemma-3-27b-it (gated) | **BF16** | weight metadata all BF16 |
| `mistralai/mistral-small-3.2-24b-instruct` | mistralai/Mistral-Small-3.2-24B-Instruct-2506 | **BF16** | weights all BF16, `torch_dtype: bfloat16` |
| `meta-llama/llama-3.1-8b-instruct` | meta-llama/Llama-3.1-8B-Instruct (gated) | **BF16** | weight metadata all BF16 |
| `google/gemma-3-4b-it` | google/gemma-3-4b-it (gated) | **BF16** | weight metadata all BF16 |

For the gated repos, the config file can't be read without logging in, but Hugging Face's public weight
metadata (the number of parameters in each number format) still shows 100% BF16.

**Recommendation per model.** "Uptime" = OpenRouter's `uptime_last_1d` (the longest window the API gives;
there's no 7- or 30-day figure). Prices are that provider's own, in $ per million tokens.

| Model | Recommended provider (`tag`) | Quantization | Price in / out | Max output tokens | Uptime 1 d | Matches release? |
|---|---|---|---|---|---|---|
| gpt-oss-120b | CoreWeave (`coreweave/fp4`) | fp4 | 0.03 / 0.17 | 117,964 | 100% | ✅ (see note a) |
| gpt-oss-20b | CoreWeave (`coreweave/fp4`) | fp4 | 0.03 / 0.13 | 117,964 | 100% | ✅ (see note a) |
| Qwen3 235B Thinking | Venice (`venice/fp8`), the only provider | fp8 | 0.45 / 3.50 | **16,384** | 100% | ⚠ **NO: fp8, release is BF16** (note b) |
| Llama 3.3 70B | CoreWeave (`coreweave/fp16`) | fp16 | 0.71 / 0.71 | 115,200 | 100% | ⚠ **No bf16 provider**; fp16 is also 16-bit (note c) |
| Mistral Large 3 | Mistral (`mistral/zdr`) | unknown | 0.50 / 1.50 | 209,715 | 99.93% | ⚠ **Unconfirmed**: only Mistral serves it, quantization not stated (note d) |
| DeepSeek V3 0324 | GMICloud (`gmicloud/fp8`) | fp8 | 0.29 / 1.14 | 115,200 | 100% | ✅ |
| Gemma 3 27B | — | — | — | — | — | ⚠ **NO provider at BF16** (all 6 are fp8). Closest: DeepInfra `deepinfra/fp8` 0.08/0.16, 16,384 out, 99.58% |
| Mistral Small 3.2 | — | — | — | — | — | ⚠ **NO working provider at BF16**: Parasail `parasail/bf16` is down (status −5, 6.6% uptime 1 d, 0% last 30 min). Mistral (`mistral/eu`, unknown, 0.10/0.30, 26,214 out, 32k context, 99.03%) is the only other non-fp8 option |
| Llama 3.1 8B | CoreWeave (`coreweave/bf16`) | bf16 | 0.22 / 0.22 | 117,964 | 100% | ✅ (11× DeepInfra fp8's price, but still tiny in $) |
| Gemma 3 4B | DeepInfra (`deepinfra/bf16`) | bf16 | 0.05 / 0.10 | 16,384 | 100% | ✅ (`deepinfra/bf16/priority` has the same 100% uptime and 117,964 out at 0.075/0.15) |

Notes:
- **a. gpt-oss "fp4".** OpenRouter's label is just `fp4`; it doesn't say MXFP4 (OpenAI's format) vs NVFP4
  (NVIDIA's, a different 4-bit format). Not checkable for free. Using CoreWeave for both gpt-oss models keeps
  the 20b/120b comparison on one serving stack. AkashML fp4 is an equal-uptime backup (120b 0.03/0.187;
  20b 0.018/0.09). Providers labelled `bf16`/`fp16` for gpt-oss (DeepInfra, DekaLLM, Crusoe, Cerebras) most
  likely converted the MXFP4 weights up to 16-bit; the values are the same, but it's a different serving
  setup, so fp4 is the closest match to "as released".
- **b. Qwen3 Thinking: two problems.** (1) Only fp8 is offered; the release is BF16. (2) Venice allows at
  most **16,384 output tokens**, while the Qwen model card recommends **32,768** for most queries (81,920 for
  hard reasoning benchmarks). Long MedQA reasoning could be cut off. Qwen does publish an official FP8 copy,
  but the original release is BF16.
- **c. Llama 3.3 70B.** fp16 and bf16 are both 16-bit, but they round numbers differently, so it's not
  bit-identical to the release. Groq, SambaNova and Google Vertex don't state their precision. Of those,
  Groq (100%, 32,768 out) is the best fallback if "unknown" is acceptable.
- **d. Mistral Large 3.** Mistral is the developer and is presumably serving its own FP8 release, but
  OpenRouter lists the precision as unknown. `mistral/zdr` = "zero data retention" endpoint.
- Max output tokens matter mainly for the 3 reasoning models (gpt-oss ×2, Qwen3 Thinking). The others don't
  reason first, so 16,384 is plenty for MedQA and HealthBench replies.
- Uptime numbers change hour to hour. Re-check them right before each run.

**Models to decide on** (no provider at the original precision): **Qwen3 235B Thinking** (fp8 only, and a
16k output limit), **Gemma 3 27B** (fp8 only), **Mistral Small 3.2** (the only bf16 provider is down),
**Llama 3.3 70B** (fp16, not bf16), **Mistral Large 3** (precision not stated).

## 3. Medical models on OpenRouter

Searched all 469 models' IDs, names and descriptions for any word containing `med`, `bio`, `clinic`,
`health` or `baichuan` (list fetched 2026-11-16 ~21:04 UTC). **No medical models found.** The only matches
were unrelated words:

| ID | Price in / out | Matched word |
|---|---|---|
| `mistralai/mistral-medium-3-5` (+ `:batch`) | 1.50 / 7.50 (batch 0.75 / 3.75) | "Medium" |
| `mistralai/mistral-medium-3.1` | 0.40 / 2.00 | "Medium" |
| `mistralai/mistral-medium-3` | 0.40 / 2.00 | "Medium" |
| `anthropic/claude-sonnet-5` (+ `:batch`) | 2.00 / 10.00 | "medium" in description |
| `bytedance-seed/seed-2.0-mini` | 0.10 / 0.40 | "medium" in description |
| `z-ai/glm-4.6v` | 0.30 / 0.90 | "media" in description |
| `deepseek/deepseek-v3.2-exp` | 0.27 / 0.41 | "intermediate" in description |

No Baichuan, MedGemma, Meditron, BioMistral or other health-tuned model is on OpenRouter today.
