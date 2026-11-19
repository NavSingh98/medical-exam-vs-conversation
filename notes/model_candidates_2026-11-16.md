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

---

# Part 3 (2026-11-16, evening): decisions, Qwen replacement, gpt-oss precision, pin table, MedQA cost

## Decisions recorded (2026-11-16)

- **Provider policy (amended):** each model uses ONE fixed provider and ONE quantization for both MedQA and
  HealthBench, with no fallbacks. **That part is required.** Original release precision is preferred; when no
  reliable provider offers it, use the closest available option and record the deviation for the write-up.
- **Accepted with recorded deviations:** Llama 3.3 70B on CoreWeave fp16; Gemma 3 27B on the most reliable fp8
  provider; Mistral Large 3 and Mistral Small 3.2 on Mistral's own endpoint (precision not stated).
- **Dropped: Qwen3 235B Thinking.** Only provider is fp8 and caps output at 16,384 tokens (Qwen recommends
  32,768), and there's no backup provider.
- **Pre-run checklist (SETUP_NOTES section 8):** after the first paid call for each model, confirm on the
  Activity page that the pinned provider answered.

All checks below are free (no model calls). OpenRouter `/endpoints` fetched without the key at
2026-11-16 21:51–21:52 UTC; Hugging Face weight metadata, configs and model cards fetched at the same time.

## 1. Replacement for Qwen3 Thinking

| | DeepSeek V3.2 | MiniMax M2.5 | Qwen3 235B Instruct 2507 |
|---|---|---|---|
| OpenRouter ID | `deepseek/deepseek-v3.2` | `minimax/minimax-m2.5` | `qwen/qwen3-235b-a22b-2507` |
| Hugging Face repo | deepseek-ai/DeepSeek-V3.2 | MiniMaxAI/MiniMax-M2.5 | Qwen/Qwen3-235B-A22B-Instruct-2507 |
| Release precision | **FP8** (e4m3, 128×128 blocks; config `quant_method: fp8`) | **FP8** (e4m3, 128×128 blocks; config `quant_method: fp8`) | **BF16** (weights all BF16) |
| Provider at release precision? | ✅ 3 fp8 providers ≥ 99.9% | ✅ 2 fp8 providers ≥ 99.6% | ❌ all 6 endpoints fp8 |
| Best provider | GMICloud `gmicloud/fp8` | Atlas Cloud `atlas-cloud/fp8` | DeepInfra `deepinfra/fp8/flex` (flex tier) / Parasail fp8 |
| Price in / out ($/M) | **0.2088 / 0.3096** | 0.295 / 1.20 | 0.072 / 0.44 (Parasail 0.14 / 0.80) |
| Max output tokens | 147,456 | 176,947 | 235,929 (Parasail 117,964) |
| Uptime 24 h | 100% | 100% | 100% (Parasail 99.72%) |
| `reasoning` supported | yes (thinking can be switched on/off) | yes (always thinks) | **no** (card: "supports only non-thinking mode") |
| Backup at same precision | SiliconFlow fp8 100% (0.259/0.80); Atlas Cloud fp8 99.93% | GMICloud fp8 99.62% (0.30/1.20) | — |

**Recommendation: DeepSeek V3.2 on GMICloud fp8.** It's served at its release precision, has the most
providers at that precision, has lots of output room, is a reasoning model (like the Qwen Thinking it
replaces), and is the cheapest per output token of the three. MiniMax M2.5 is a good second choice at ~4×
the output price. Qwen3 Instruct is not a like-for-like replacement: it doesn't reason, and it would add
another precision deviation.

Side effect worth knowing: DeepSeek V3 0324 is already in the pool, so V3 0324 (no reasoning) vs V3.2
(reasoning) is a same-family pair, which may help the matched-pairs part of the study (Option C).

**Open item:** DeepSeek V3.2's reasoning is a switch, not an effort level. Decide whether to run it with
thinking on, set it explicitly in `--sampling-args`, and check it in a dry run plus on the fake server, as was
done for gpt-oss's `reasoning.effort`.

## 2. gpt-oss: bf16 instead of fp4?

Rule: use a bf16 provider if one has **100% 24 h uptime** and enough output room.

| Model | bf16 endpoints (24 h uptime, max output, price in/out) | Meets rule? | Recommendation |
|---|---|---|---|
| gpt-oss-120b | **Crusoe `crusoe/bf16`**: 100%, 117,964, 0.05 / 0.25. DekaLLM bf16: 99.05%. DeepInfra bf16: 97.29% | ✅ Crusoe | **Crusoe bf16** instead of CoreWeave fp4 (0.03 / 0.17): +0.02 input, +0.08 output per M tokens, ≈ **+$0.10** for full MedQA (≈ $0.21 vs $0.11) |
| gpt-oss-20b | DeepInfra `deepinfra/bf16`: **99.67%**, 117,964, 0.03 / 0.14. DekaLLM bf16: 97.01%. DeepInfra bf16 flex: 81.82% | ❌ none at 100% | **Stay on CoreWeave fp4** (100%, 117,964, 0.03 / 0.13) per the rule. Near miss: DeepInfra bf16 at 99.67% costs only +0.01 out per M (≈ +$0.01 for full MedQA) |

Trade-off for your decision: with this rule the two gpt-oss models end up on different providers and number
formats (120b bf16 on Crusoe, 20b "fp4" on CoreWeave). If keeping the 20b/120b pair on the same kind of
weights matters more than the last 0.33% of uptime, use DeepInfra bf16 for gpt-oss-20b.

(Cerebras `fp16` for 120b is also 100% but has only 40,960 output and costs 0.35/0.75. fp16 also has a
narrower range than bf16, so the conversion isn't guaranteed lossless. Not recommended.)

The gpt-oss-20b pilot (MedQA 82/100, HealthBench pilot) was not pinned, so we don't know which provider or
format answered. The full study will re-run it pinned anyway.

## 3. Final pin table (10 models)

*Updated 2026-11-16 evening to the final decisions: DeepSeek V3.2 replaces Qwen3 Thinking (reasoning ON);
gpt-oss-120b on Crusoe bf16 and gpt-oss-20b on DeepInfra bf16, both at effort medium; non-reasoning models
recorded as "none (non-reasoning model)". **Row 2 changed later that day: gpt-oss-20b moved to CoreWeave fp4 (Part 5).***

Pass the `provider` block and the reasoning setting together in `--sampling-args`. Example for gpt-oss-120b:

```bash
--sampling-args '{"reasoning": {"effort": "medium"}, "provider": {"order": ["crusoe"], "allow_fallbacks": false, "quantizations": ["bf16"]}}'
```

| # | Model (OpenRouter ID) | `provider` block | Reasoning setting | Price in / out ($/M) | Max output | 24 h uptime | Deviation from release |
|---|---|---|---|---|---|---|---|
| 1 | `openai/gpt-oss-120b` | `{"order": ["crusoe"], "allow_fallbacks": false, "quantizations": ["bf16"]}` | `{"effort": "medium"}` | 0.05 / 0.25 | 117,964 | 100% | none (MXFP4 upcast to bf16, lossless) |
| 2 | `openai/gpt-oss-20b` | `{"order": ["akashml"], "allow_fallbacks": false, "quantizations": ["fp4"]}` (re-pinned 2026-11-19; was `coreweave` fp4, which rejected every multi-turn HealthBench conversation; see SETUP_NOTES "Current status") | `{"effort": "medium"}` | 0.018 / 0.09 | 117,964 | 100% (2026-11-19) | OpenRouter's "fp4" may not be the release's MXFP4 (e.g. NVFP4); not stated by the provider (accepted 2026-11-19). Earlier: CoreWeave fp4 (2026-11-16 to 2026-11-19), after DeepInfra bf16 refused every request (Part 5) |
| 3 | `deepseek/deepseek-v3.2` | `{"order": ["gmicloud"], "allow_fallbacks": false, "quantizations": ["fp8"]}` | `{"enabled": true}` (ON) | 0.2088 / 0.3096 | 147,456 | 100% | none |
| 4 | `meta-llama/llama-3.3-70b-instruct` | `{"order": ["coreweave"], "allow_fallbacks": false, "quantizations": ["fp16"]}` | none (non-reasoning model) | 0.71 / 0.71 | 115,200 | 100% | fp16 vs BF16 release (accepted) |
| 5 | `mistralai/mistral-large-2512` | `{"order": ["mistral"], "allow_fallbacks": false, "quantizations": ["unknown"]}` | none (non-reasoning model) | 0.50 / 1.50 (zdr) or 0.55 / 1.65 (eu) | 209,715 | 99.93% / 99.38% | precision not stated; release FP8 (accepted) |
| 6 | `deepseek/deepseek-chat-v3-0324` | `{"order": ["gmicloud"], "allow_fallbacks": false, "quantizations": ["fp8"]}` | none (non-reasoning model) | 0.29 / 1.14 | 115,200 | 100% | none |
| 7 | `google/gemma-3-27b-it` | `{"order": ["nebius"], "allow_fallbacks": false, "quantizations": ["fp8"]}` | none (non-reasoning model) | 0.10 / 0.30 | 99,000 | 99.64% | fp8 vs BF16 release (accepted) |
| 8 | `mistralai/mistral-small-3.2-24b-instruct` | `{"order": ["deepinfra"], "allow_fallbacks": false, "quantizations": ["fp8"]}` (re-pinned 2026-11-18; was Mistral, endpoint gone) | none (non-reasoning model) | 0.075 / 0.20 (base tier; flex 0.06 / 0.16, priority 0.1125 / 0.30) | 16,384 (base tier; flex and priority 102,400; the pin can't choose the tier) — OpenRouter endpoints API, 2026-11-18 19:53 UTC | 99.72% | fp8 vs BF16 release (accepted 2026-11-18) |
| 9 | `meta-llama/llama-3.1-8b-instruct` | `{"order": ["coreweave"], "allow_fallbacks": false, "quantizations": ["bf16"]}` | none (non-reasoning model) | 0.22 / 0.22 | 117,964 | 100% | none |
| 10 | `google/gemma-3-4b-it` | `{"order": ["deepinfra"], "allow_fallbacks": false, "quantizations": ["bf16"]}` | none (non-reasoning model) | 0.05 / 0.10 (base tier) | 16,384 (base tier) | 100% | none |

"none (non-reasoning model)" = no `reasoning` key is sent. These models have no reasoning parameter on
OpenRouter (Part 1 table).

DeepSeek V3.2's reasoning switch: OpenRouter's public model list gives it `"reasoning": {"mandatory": false,
"default_enabled": false}` and no effort levels. So reasoning is **off unless we send it**, and only on/off
applies. OpenRouter's reasoning docs: `"enabled": true` "Enables reasoning at the "medium" effort level with no
exclusions". gpt-oss lists `mandatory: true`, efforts `high/medium/low`, default `medium`.

*(Superseded: gpt-oss-20b moved to CoreWeave fp4, Part 5.)* gpt-oss-20b on DeepInfra: DeepInfra has two bf16 endpoints for it, `deepinfra/bf16` (99.67%, 0.03 / 0.14) and
`deepinfra/bf16/flex` (81.82%, 0.024 / 0.112). Same provider, same weights, same precision, so either one
satisfies the policy. The pin can't choose between the speed tiers.

Why these choices where there was a choice:
- **Gemma 3 27B → Nebius**, "the most reliable fp8 provider". DeepInfra's flex tier shows 100% for 24 h, but it
  has no 30-minute figure, and flex is a lower-priority service tier. DeepInfra also has 3 fp8 endpoints
  (base/flex/priority) that a provider + quantization pin can't tell apart. Nebius is a single endpoint at
  99.64% with 99,000 output. Next: DeepInfra base 99.58% but only 16,384 output.
- **Mistral Small 3.2 → `mistral`.** Mistral has a single endpoint for this model (`mistral/eu`). Note the
  32,768-token context: fine for MedQA and HealthBench prompts, but it's the smallest in the pool.
- **Mistral Large 3:** Mistral has two endpoints (`mistral/zdr`, `mistral/eu`), both Mistral's own and both
  "unknown". The pin can't choose between them, so assume the higher eu price.
- **Gemma 3 4B → DeepInfra bf16:** DeepInfra's three bf16 tiers serve the same weights at the same precision,
  so any of them satisfies "one provider, one quantization". The price may be 0.04–0.075 in / 0.08–0.15 out
  depending on the tier used. Parasail bf16 is cheaper but only 88.77% uptime.

**To confirm on the first paid call (can't be checked for free):**
1. OpenRouter accepts each slug in `order` (taken from the endpoint tags: `crusoe`, `coreweave`, `gmicloud`,
   `mistral`, `nebius`, `deepinfra`).
2. `"quantizations": ["unknown"]` is accepted for the two Mistral models. If it's rejected, drop that field
   for those two only. Mistral is their only "unknown" provider, so the provider pin alone still fixes it.
3. The Activity page shows the pinned provider (new checklist item, section 8).

## 4. Estimated cost of full MedQA (1,273 questions, `-r 1`)

**Guide: run `2be78da2`** (gpt-oss-20b, medium reasoning, 100 questions): input **283.9** tokens per question on
average; output **613.3** on average (median 366, 95th percentile 1,599, max 4,350). Output includes reasoning
tokens, which are billed. Check: those totals at the list price of the time (0.075 / 0.30) come to $0.0205 for
100 questions, which matches the ~$0.02 billed for gpt-oss-20b.

**Assumptions for the others** (none measured yet):
- Input: 284 tokens per question for every model. Tokenizers differ, but input is a small share of cost.
- Output: gpt-oss-120b same as 20b (613). **DeepSeek V3.2 with thinking on: 2,000** (a guess, ~3× gpt-oss; no
  data). Non-reasoning models: **400** (MedQA's system prompt asks them to "reason step by step" before the
  answer, so they write a short explanation).
- "High" column = 3× the assumed output, as a safety margin.
- Prices = the pinned endpoint's price (Mistral Large at the higher eu price; Gemma 3 4B at the base tier).

| Model | Output tokens assumed | Estimate | High (3× output) |
|---|---|---|---|
| gpt-oss-120b (Crusoe bf16) | 613 | $0.21 | $0.60 |
| gpt-oss-20b (CoreWeave fp4) | 613 (measured) | $0.11 | $0.32 |
| DeepSeek V3.2 (GMICloud fp8) | 2,000 | $0.86 | $2.44 |
| Llama 3.3 70B (CoreWeave fp16) | 400 | $0.62 | $1.34 |
| Mistral Large 3 (Mistral) | 400 | $1.04 | $2.72 |
| DeepSeek V3 0324 (GMICloud fp8) | 400 | $0.69 | $1.85 |
| Gemma 3 27B (Nebius fp8) | 400 | $0.19 | $0.49 |
| Mistral Small 3.2 (Mistral) | 400 | $0.19 | $0.49 |
| Llama 3.1 8B (CoreWeave bf16) | 400 | $0.19 | $0.42 |
| Gemma 3 4B (DeepInfra bf16) | 400 | $0.07 | $0.17 |
| **All 10** | | **≈ $4.17** | **≈ $10.84** |

⚠ Both figures exceed what's left on the key ($3.84 of the $5 limit at 21:04 UTC today), so pending item 7
(raise credits and the key limit) must come before the full MedQA runs. A 20–50-question pinned smoke run per
model would replace these guesses with measured token counts at a few cents each.

---

# Part 4 (2026-11-16, 22:16–22:28 UTC): paid MedQA smoke test, first 20 questions

Script: `scripts/smoke_medqa_2026-11-16.sh` (the 10 commands exactly as approved, one model at a time,
`-n 20 -r 1 -c 4`, `MEDARC_INCLUDE_USAGE=true`, no retries in the script). Report: `scripts/smoke_report.py`.
Before the paid run, the same 10 settings were sent to the local fake server: every request carried exactly
its pinned `provider` and `reasoning`, on the same 20 questions as pilot run `2be78da2` (example_id 0–19).

Note: medarc-eval's HTTP client retries a request by itself up to **10 times** on 429 / 5xx / connection errors
(`ClientConfig.max_retries = 10` in verifiers, used when `--http-max-retries` isn't given). It does not retry
400/404. The pilot runs had the same default.

## 1. Request errors / rejected provider settings

| Model | Run | Result |
|---|---|---|
| gpt-oss-120b (Crusoe bf16) | `b3604e03` | ✅ 20/20, no errors |
| **gpt-oss-20b (DeepInfra bf16)** | `8a42f8eb` | ❌ **20/20 failed: `429 - Provider returned error`** (rate limit from the provider). Took 4 min 49 s, consistent with the client's automatic retries |
| **DeepSeek V3.2 (GMICloud fp8, reasoning on)** | `942498da` | ❌ **20/20 failed: `400 - Provider returned error`** (the request was rejected) |
| Llama 3.3 70B (CoreWeave fp16) | `ff8cf0f0` | ✅ 20/20 |
| Mistral Large 3 (Mistral, unknown) | `4f52d053` | ✅ 20/20 (`quantizations: ["unknown"]` accepted) |
| DeepSeek V3 0324 (GMICloud fp8) | `39ab5d3b` | ✅ 20/20 |
| Gemma 3 27B (Nebius fp8) | `d6280a24` | ✅ 20/20 |
| Mistral Small 3.2 (Mistral, unknown) | `b91f6585` | ✅ 20/20 |
| Llama 3.1 8B (CoreWeave bf16) | `edd73f00` | ✅ 20/20 |
| Gemma 3 4B (DeepInfra bf16) | `bd814994` | ✅ 20/20 |

The tool saves only "Provider returned error"; the provider's own message (which OpenRouter sends in the error
body) is not kept, so the cause of both failures is **unknown**. DeepSeek V3 0324 on the same provider
(GMICloud fp8) worked, so the 400 is specific to V3.2 or its `reasoning: {"enabled": true}`. Not retried and
settings not changed, as instructed. That none of the 8 working models fell back is implied by
`allow_fallbacks: false` but **still needs checking on the Activity page** (checklist).

## 2. Blank answers (not retried)

All 8 working models: **0 blank, 0 unreadable** (unreadable = the benchmark's own parser finds no answer).
gpt-oss-20b and DeepSeek V3.2 show 20/20 empty answers, but these are the failed requests above, not blank
replies from the model.

## 3. Average tokens per question (measured, 20 questions)

| Model | Input | Output (avg) | Output (max) |
|---|---|---|---|
| gpt-oss-120b | 284.3 | 321.9 | 1,390 |
| Llama 3.3 70B | 229.7 | 509.4 | 695 |
| Mistral Large 3 | 220.2 | 505.9 | 1,007 |
| DeepSeek V3 0324 | 210.8 | 513.4 | 870 |
| Gemma 3 27B | 226.4 | 483.8 | 676 |
| Mistral Small 3.2 | 232.2 | 421.4 | 759 |
| Llama 3.1 8B | 230.7 | 496.0 | 696 |
| Gemma 3 4B | 226.4 | 457.8 | 655 |
| gpt-oss-20b | — (failed) | — | — |
| DeepSeek V3.2 | — (failed) | — | — |

## 4. Full-MedQA cost estimate (1,273 questions, pinned prices)

| Model | Basis | Estimate |
|---|---|---|
| gpt-oss-120b | measured | $0.121 |
| gpt-oss-20b | pilot `2be78da2` tokens (284 / 613) at DeepInfra bf16 0.03/0.14 | $0.120 |
| DeepSeek V3.2 | **still a guess** (284 / 2,000) | $0.864 |
| Llama 3.3 70B | measured | $0.668 |
| Mistral Large 3 | measured, at the eu price 0.55/1.65 | $1.217 |
| DeepSeek V3 0324 | measured | $0.823 |
| Gemma 3 27B | measured | $0.214 |
| Mistral Small 3.2 | measured | $0.191 |
| Llama 3.1 8B | measured | $0.204 |
| Gemma 3 4B | measured | $0.073 |
| **All 10** | | **≈ $4.49** (8 measured models: $3.51) |

The non-reasoning models wrote more than the assumed 400 output tokens (421–513), and gpt-oss-120b wrote about
half of the assumed 613. Still more than the $3.79 left on the key.

## 5. Key usage

| When (UTC) | usage | Change |
|---|---|---|
| 22:16:08 (before) | $1.157583421 | |
| 22:28:41 (right after) | $1.210907521 | +$0.053324 |
| 22:33:45 (5 min after) | $1.211466871 | +$0.053883 total |

Measured tokens × pinned prices for the 8 working models = $0.0551 (Mistral Large priced at eu). Billed: $0.0539.

## 6. Scores (20 questions; too few to mean anything)

gpt-oss-120b 0.90 · gpt-oss-20b 0.00 (failed) · DeepSeek V3.2 0.00 (failed) · Llama 3.3 70B 0.80 ·
Mistral Large 3 0.85 · DeepSeek V3 0324 0.85 · Gemma 3 27B 0.80 · Mistral Small 3.2 0.75 · Llama 3.1 8B 0.55 ·
Gemma 3 4B 0.45

---

# Part 5 (2026-11-17 00:42–00:50 UTC, still the 2026-11-16 session): diagnostics and gpt-oss-20b decision

## Activity page check

All 8 models that worked in the smoke test were answered by their pinned providers (checked on the OpenRouter
Activity page).

## Diagnostic requests (direct to OpenRouter, not through medarc-eval)

One short MedQA question (the shortest of the first 20, 494 characters, exactly as medarc-eval sends it), exact
pinned settings including `"n": 1` and `"usage": {"include": true}`. Key read from the environment, never
printed. 2 of the 3 allowed requests were sent.

**1. gpt-oss-20b, DeepInfra bf16, reasoning medium → HTTP 429 again (0.7 s).** Full error (account ID omitted):

```json
{"error": {"message": "Provider returned error", "code": 429,
  "metadata": {
    "raw": "openai/gpt-oss-20b is temporarily rate-limited upstream. Please retry shortly, or add your own provider key to use your own limits: https://openrouter.ai/workspaces/default/byok",
    "provider_name": "DeepInfra", "is_byok": false,
    "provider_error_code": "engine_overloaded",
    "limit_source": "upstream_provider_shared_pool",
    "remedy_hint": "Retry shortly, add your own provider key to use your own limits (https://openrouter.ai/workspaces/default/byok), or route to another provider with provider routing: https://openrouter.ai/docs/features/provider-routing."}}}
```

bf16 endpoints at 00:43 UTC: `deepinfra/bf16` 99.62% 24 h, no 30-min data (while refusing every request);
`dekallm/bf16` 97.42% 24 h, 100% 30 min; `deepinfra/bf16/flex` 69.23% 24 h, 0% 30 min.

**2. DeepSeek V3.2, GMICloud fp8, reasoning on → HTTP 200 (131.5 s).** `provider: "GMICloud"`,
`finish_reason: "stop"`, 189 input / **10,749 output tokens (10,556 reasoning)**, cost $0.0033673536. The smoke
test's 20× `400 - Provider returned error` was **not reproduced** with identical settings, so its cause is
unknown, probably temporary on GMICloud's side. The question refers to a photo the model can't see, which may
have made it reason longer than usual. GMICloud's endpoint lists `reasoning` and `include_reasoning` as
supported (not `reasoning_effort`, not `n`; `n` was sent and accepted).

**3. Not sent:** the "same settings without reasoning" request was only for the case where request 2 failed.

Key usage: $1.211466871 (00:42:50) → $1.214834224 (00:50:35, 5 min after) = +$0.003367353, exactly the DeepSeek
reply's cost. The 429 was not billed.

## Decision (2026-11-16): gpt-oss-20b → CoreWeave fp4 (option C)

DeepInfra's shared capacity was overloaded, and a provider that refuses requests mid-run is a bigger risk than
the number-format mismatch with gpt-oss-120b. **Deviation for the write-up:** "fp4" may be NVFP4 rather than
the release's MXFP4. gpt-oss-120b stays on Crusoe bf16. Pin table row 2 updated.

Options considered: (A) wait and retry DeepInfra bf16; (B) DekaLLM bf16 (97.42% 24 h); (C) CoreWeave fp4
(100%, chosen); (D) own DeepInfra key through OpenRouter (BYOK).

---

# Part 6 (2026-11-17 01:07–01:13 UTC, 2026-11-16 session): smoke test #2 for the two models that failed

Script `scripts/smoke2_medqa_2026-11-16.sh`: MedQA first 20 questions, `-r 1 -c 4`, `MEDARC_INCLUDE_USAGE=true`,
pinned as in the pin table (gpt-oss-20b CoreWeave fp4 effort medium; DeepSeek V3.2 GMICloud fp8 reasoning on).
Dry runs matched before the paid run. Report: `scripts/smoke_report.py <log_dir> 2026-11-17T01:07:00Z`.

## 1. Request errors / rejected provider settings

| Model | Run | Result |
|---|---|---|
| gpt-oss-20b (CoreWeave fp4) | `e8ac34a2` | ✅ 20/20, no errors |
| DeepSeek V3.2 (GMICloud fp8, reasoning on) | `9046ceed` | ✅ 20/20, no errors (the first smoke test's 400s did not recur) |

To do: confirm on the Activity page that CoreWeave and GMICloud answered (checklist item).

## 2. Blank answers

Both: 0 blank, 0 unreadable, 0 truncated.

## 3. Average tokens per question

| Model | Input | Output avg | Output median | Output max |
|---|---|---|---|---|
| gpt-oss-20b | 279.3 | 532.8 | 367 | 1,587 |
| DeepSeek V3.2 | 274.6 | **2,215.9** | 685 | **11,885** (example 16; also 7,458 on #0, 7,109 on #15) |

DeepSeek V3.2's average is driven by a few very long answers, so it may be noisy over 1,273 questions.

## 4. Full-MedQA cost estimate, all 10 models now measured

| Model | Estimate |
|---|---|
| gpt-oss-120b | $0.121 |
| gpt-oss-20b (CoreWeave fp4) | $0.099 |
| DeepSeek V3.2 | $0.946 |
| Llama 3.3 70B | $0.668 |
| Mistral Large 3 (eu price) | $1.217 |
| DeepSeek V3 0324 | $0.823 |
| Gemma 3 27B | $0.214 |
| Mistral Small 3.2 | $0.191 |
| Llama 3.1 8B | $0.204 |
| Gemma 3 4B | $0.073 |
| **All 10** | **≈ $4.56** |

Still more than the $3.77 left on the key (pending item 7: raise credits and the key limit).

## Time (new)

Seconds per question = average time for one answer (`timing.total`). Full-MedQA time = the run's wall time scaled
to 1,273 questions at `-c 4`.

| Model | s / question (max) | Full MedQA at `-c 4` |
|---|---|---|
| gpt-oss-120b | 1.9 (6.3) | 0.28 h |
| gpt-oss-20b (CoreWeave fp4) | 4.0 (10.3) | 0.51 h |
| DeepSeek V3.2 | 38.9 (193.1) | **5.16 h** |
| Llama 3.3 70B | 5.7 (7.4) | 0.64 h |
| Mistral Large 3 | 6.4 (12.9) | 0.73 h |
| DeepSeek V3 0324 | 13.6 (25.4) | 1.36 h |
| Gemma 3 27B | 12.6 (19.2) | 1.26 h |
| Mistral Small 3.2 | 3.4 (5.0) | 0.42 h |
| Llama 3.1 8B | 3.5 (4.8) | 0.43 h |
| Gemma 3 4B | 10.1 (20.7) | 1.08 h |
| **All 10, one after another** | | **≈ 11.9 h** |

(The first 8 rows other than gpt-oss-20b and DeepSeek V3.2 come from smoke test #1. With 20 questions and 4 at a
time, the scaled wall time is rough.)

## 5. Key usage

| When (UTC) | usage | Change |
|---|---|---|
| 01:07:29 (before) | $1.214834224 | |
| 01:13:28 (right after) | $1.231254659 | +$0.016420435 |
| 01:18:30 (5 min after) | $1.231254659 | no further change |

Measured tokens × pinned prices = $0.0164, matching what was billed.

## 6. Scores (20 questions; too few to mean anything)

gpt-oss-20b 0.80 · DeepSeek V3.2 0.85

---

# Part 7 (2026-11-17 20:43 → 2026-11-18 02:02 UTC): full MedQA run, 1,273 questions × 10 models

Script `scripts/full_medqa_2026-11-17.sh` (2 lanes after the first 7-lane launch ran out of memory at 20:15 UTC;
nothing was billed or saved by that launch). Logs: `logs/full_medqa_2026-11-17/` (not in git). All lanes exited
0 — which, as it turned out, says nothing about errors (SETUP_NOTES gotcha 11).

| Model | Run | Started → ended (UTC) |
|---|---|---|
| DeepSeek V3.2 | `6dcd26fe` | 20:43 → 23:55 |
| gpt-oss-120b | `85bdfbd5` | 20:45 → 20:59 |
| gpt-oss-20b | `37091dbd` | 20:59 → 21:40 |
| Llama 3.3 70B | `f690cb7f` | 21:40 → 22:12 |
| Mistral Large 3 | `7f4273df` | 22:12 → 22:54 |
| DeepSeek V3 0324 | `fbfe4ff0` | 22:54 → 23:42 |
| Gemma 3 27B | `f9ae6b81` | 23:42 → 00:46 |
| Mistral Small 3.2 | `71b418ce` | 00:46 → 00:46 (22 s) |
| Llama 3.1 8B | `8b46a199` | 00:46 → 01:30 |
| Gemma 3 4B | `47f23dd2` | 01:30 → 02:02 |

## Problem 1: Mistral Small 3.2 — every request failed (invalid run)

1,273 / 1,273 rows: `404 - No endpoints found for the request with quantization: unknown`. One direct request
(2026-11-18 02:06 UTC, exact pinned settings) returned the same 404; OpenRouter's routing details:
`"routing_funnel": [{"step": "Initial Endpoints", "endpoint_count": 5}, {"step": "Filter by Tier Endpoint Rows",
"endpoint_count": 4, ...}], "failed_routing_step": "Filter by Quantization"`. **Cause: Mistral's own endpoint is
no longer listed for this model on OpenRouter** (now only DeepInfra fp8 ×3 tiers, Venice fp8, Parasail bf16 at
15.6% uptime). It existed in the 2026-11-16 smoke test. Not billed. Not re-run (needs a decision on a new pin).

## Problem 2: DeepSeek V3.2 scored 0.811 — mostly not medical mistakes

| What | Count (of 1,273) |
|---|---|
| Answered and marked correct | 1,033 |
| **Request failed** (`400 - Provider returned error`, GMICloud; in bursts 22:00–22:20 and 23:00–23:10 UTC) | **119** |
| Answered, no `<answer>` tags (unreadable to the grader) | 27 (18 of them name the correct letter in bold text) |
| Answered with the correct letter inside `<answer>`, but the **whole explanation also inside the tags**, so the grader matched nothing (`method='none'`) | 35 |
| Answered and genuinely wrong | 59 |
| Blank / cut off | 0 / 0 |

- Score on the 1,154 answered questions: 0.895. If the 119 failures had been answered at that rate and the 53
  format cases with the correct letter were counted right, it would be ≈ 0.94, matching Vals' ~94%. **The 0.811
  is not a fair measure of the model.**
- No "reasoning reached the right answer but the final answer was recorded differently" pattern like Q35: in
  the 5 sampled wrong answers, two (160, 1164) agree with their reasoning and are wrong on the medicine; two
  (804, 1071) give the correct answer in bold without tags; one (1032) puts "B. Immediate debridement…" plus
  the explanation inside the tags.
- Same format checks for the other models (wrong answers caused by format): gpt-oss-20b 31 untagged (19 with the
  correct letter) + 1 long-tag; Llama 3.1 8B 25 untagged (7 correct letter); Gemma 3 4B 7 (3); Mistral Large 3
  2 (2) + 4 long-tag; gpt-oss-120b 4 (3); others ≤ 2.

## Blank answers (rule: retry once, still blank = wrong)

**0 blank answers for all 8 models in the retry plan**, so no retries were sent (cost $0). (Mistral Small 3.2 and
DeepSeek V3.2 excluded from the retry step as instructed; DeepSeek V3.2 also has 0 blanks.)

## Final MedQA scores (n = 1,273; blanks = 0; 95% margin of error = ±1.96·√(p(1−p)/n))

| Rank | Model | Score | Correct | ± |
|---|---|---|---|---|
| 1 | gpt-oss-120b (Crusoe bf16) | 91.7% | 1,167 | 1.5 |
| 2 | Mistral Large 3 (Mistral) | 89.2% | 1,136 | 1.7 |
| 3 | DeepSeek V3 0324 (GMICloud fp8) | 88.7% | 1,129 | 1.7 |
| 4 | Llama 3.3 70B (CoreWeave fp16) | 85.3% | 1,086 | 1.9 |
| 5 | gpt-oss-20b (CoreWeave fp4) | 83.2% | 1,059 | 2.1 |
| — | DeepSeek V3.2 (GMICloud fp8) ⚠ | 81.1% | 1,033 | 2.1 | ← 119 failed requests counted wrong; not valid as is |
| 6 | Gemma 3 27B (Nebius fp8) | 77.8% | 991 | 2.3 |
| 7 | Llama 3.1 8B (CoreWeave bf16) | 62.2% | 792 | 2.7 |
| 8 | Gemma 3 4B (DeepInfra bf16) | 52.6% | 670 | 2.7 |
| — | Mistral Small 3.2 ⚠ | 0% | 0 | — | ← every request failed; invalid |

**Within about 2 points:** Mistral Large 3 vs DeepSeek V3 0324 (0.5); gpt-oss-20b vs DeepSeek V3.2 (2.0, but
V3.2's score isn't valid); borderline: Llama 3.3 70B vs gpt-oss-20b (2.1).

## Cost and time per model (tokens × pinned prices; time = run wall time at `-c 4`)

| Model | Avg in / out tokens | Cost | Time |
|---|---|---|---|
| gpt-oss-120b | 301 / 302 | $0.115 | 13 min |
| gpt-oss-20b | 296 / 645 | $0.118 | 40 min |
| DeepSeek V3.2 | 290 / 2,586 (1,154 answered; max 50,570) | $0.994 | 3 h 11 min |
| Llama 3.3 70B | 246 / 544 | $0.714 | 32 min |
| Mistral Large 3 | 238 / 554 | $1.330 at eu price ($1.21 at zdr price) | 42 min |
| DeepSeek V3 0324 | 228 / 538 | $0.864 | 48 min |
| Gemma 3 27B | 244 / 526 | $0.232 | 1 h 3 min |
| Mistral Small 3.2 | — | $0 (all failed) | 22 s |
| Llama 3.1 8B | 247 / 876 (**max 117,754**: one runaway answer, 1,080 s) | $0.315 | 43 min |
| Gemma 3 4B | 244 / 514 | $0.081 | 32 min |
| **Total** | | **$4.76 computed; $4.67 billed** | 5 h 18 min wall clock |

## Key usage

| When (UTC) | usage |
|---|---|
| 2026-11-17 20:43:36 (before) | $1.231254659 |
| right after (02:02) | not read (Claude Code had been exited) |
| 2026-11-18 02:06:24 (4.5 min after) | $5.904632555 |
| 2026-11-18 02:08:22 (6.5 min after) | $5.904632555 |

Run cost: **$4.673377896**. The Mistral Small 3.2 diagnostic request (404) was not billed.

---

# Part 8 (2026-11-18): Mistral Small 3.2 re-pin, DeepSeek V3.2 re-asks, letter-only robustness score

## Letter-only rule (written 2026-11-18 before computing any letter-only score)

Secondary robustness check only; the **primary** score stays the benchmark's own grading.

A reply's letter-only result is the same as its primary result, **except** for a reply that the benchmark
could not grade:
- **(a) No tags:** the benchmark's parser (`parser.parse_answer`) finds no `<answer>…</answer>`; or
- **(b) Ungradable tags:** the parser finds tag text, but the benchmark's grader
  (`multiple_choice_accuracy(..., return_details=True)`) reports `method == "none"` (matched nothing).

Replies the benchmark read and graded as a different option are **real wrong answers and never change**. Failed
requests (rows with an `error`) never change.

For (a) and (b) only, find the letter the reply commits to:
- **(b) Tags present:** the text inside the tags, after stripping leading spaces, `*` and `(`, must begin with
  one capital letter A–D immediately followed by `.`, `)`, `:`, `*`, a space or the end of the text. That letter
  is the answer.
- **(a) No tags:** in the final reply (not the hidden reasoning), collect every
  1. bold span that starts with a letter: `**A.`, `**A)`, `**(A)`, or a bold single letter `**A**`; and
  2. explicit statement: `answer is A`, `answer: A`, `Answer — A` (case-insensitive "answer", capital A–D, the
     letter not followed by a lowercase letter, so "answer is a patient…" doesn't count).
  The reply commits to a letter **only if exactly one distinct letter appears among all of these across the
  whole reply**. Zero candidates, or two or more different letters (e.g. a bolded list of options) → ambiguous
  → stays wrong.

The reply counts **correct under letter-only** only if the committed letter equals the answer key. Implemented in
`scripts/letter_only_score.py`.

## Results (2026-11-18)

### Mistral Small 3.2 on DeepInfra fp8 (new pin; deviation: release is BF16)

- 20-question test `796bcdb6` (02:16–02:17 UTC): 0 request errors, 1 unreadable answer (question 9 ended with the
  literal `<answer>...</answer>`). Stopped per the condition; the user then ruled the condition too strict
  (meant for setup failures) and approved the full run.
- **Full run `daf1b907`** (02:34–03:18 UTC): **0 request errors, 0 blank**, **60 unreadable** by the benchmark
  (1 without tags, 59 with ungradable tags, 33 of them the literal placeholder `...`). Score **76.5%** (±2.3).
  Avg 238 input / 439 output tokens. Cost ≈ **$0.134** at DeepInfra's base price (0.075/0.20; the pin can't choose
  between DeepInfra's three fp8 speed tiers, so $0.11–0.20) + $0.002 for the 20-question test. 43 min 40 s.

### DeepSeek V3.2: 119 failed requests re-asked (rule decided 2026-11-18)

Copy-and-resume (`scripts/reask_deepseek_v3.2_2026-11-18.sh`; copy `6dcd26fe_reask`, original `6dcd26fe`
unchanged, checksum verified). **Round 1 (02:16–02:39 UTC): all 119 re-asked questions answered, 0 failed again**,
so rounds 2–3 weren't needed. 111 of the 119 correct. Cost **$0.101** (37,312 input / 300,442 output tokens).
**New primary score 89.9% (±1.7)** (was 81.1% with the failures counted wrong). **Disclosure: 119 of DeepSeek
V3.2's 1,273 questions (9.3%) were re-asked once because the provider rejected the first request.** No other
model had failed requests.

### Primary vs letter-only, all 10 models (n = 1,273 each)

| Model | Primary | ± | Letter-only | Answers changed |
|---|---|---|---|---|
| gpt-oss-120b | 91.7% | 1.5 | 91.9% | 3 |
| DeepSeek V3.2 (after re-ask) | 89.9% | 1.7 | 95.5% | 72 |
| Mistral Large 3 | 89.2% | 1.7 | 89.6% | 5 |
| DeepSeek V3 0324 | 88.7% | 1.7 | 88.7% | 0 |
| Llama 3.3 70B | 85.3% | 1.9 | 85.4% | 1 |
| gpt-oss-20b (AkashML fp4, run `eb63b5b2_blankretry`; re-pinned 2026-11-19) | 83.2% | 2.1 | 84.0% | 10 |
| Gemma 3 27B | 77.8% | 2.3 | 77.8% | 0 |
| Mistral Small 3.2 (DeepInfra fp8) | 76.5% | 2.3 | 76.6% | 1 |
| Llama 3.1 8B | 62.2% | 2.7 | 62.5% | 4 |
| Gemma 3 4B | 52.6% | 2.7 | 52.6% | 0 |

Letter-only changes only wrong → right (by construction). Only DeepSeek V3.2 moves rank: from 2nd to 1st.

*gpt-oss-20b row updated 2026-11-19:* its MedQA was re-run on AkashML fp4 (CoreWeave run `37091dbd` kept as a
record, no longer used: primary 83.2%, letter-only 84.1%, 11 changed). New run `eb63b5b2` had 3 blank answers;
under the blank-answer rule each was retried once by copy-and-resume (`eb63b5b2_blankretry`; original untouched):
all 3 answered, 2 correct. **Final: primary 83.2% (1,059 / 1,273, ±2.1), letter-only 84.0% (10 changed; 40 with
no tags, 10 tags not matched).** Disclosure: 3 of gpt-oss-20b's 1,273 questions were asked twice under the
blank-answer rule. Ranks unchanged.

### Disclosed limitations of the letter-only rule (rule kept exactly as written)

1. **Placeholder and dotted-letter replies stay wrong.** Replies whose tags hold just the template placeholder
   `...`: Llama 3.1 8B 39, Mistral Small 3.2 33, all others 0. Replies writing the letter between dots
   (`...C...`): Llama 3.1 8B 24 (14 with the correct letter), Mistral Small 3.2 1 (correct), others 0. **Counting
   the `...C...` ones as correct would not change any rank**: Llama 3.1 8B 62.5% → 63.6% (+14), Mistral Small 3.2
   76.6% → 76.7% (+1); neighbours are Gemma 3 4B (52.6%) and Gemma 3 27B (77.8%).
2. **"First letter inside the tags" can pick the wrong letter** when a reply starts its tags with one option and
   then argues for another. Found in a fairness check: Mistral Large 3 question 320 opens `C. Abdominal x-ray is a
   reasonable initial imaging modality in some cases, but … the most appropriate next step is A. Abdominal CT
   scan` and counts as C (the key). A heuristic scan (tag text naming a different `X. Capital…` option) flags
   **up to 6 of the 97 changes**: Mistral Large 3 #320, #821; DeepSeek V3.2 #265, #569, #1215; Mistral Small 3.2
   #334. Removing all 6 would change no rank (largest effect: Mistral Large 3 −0.2 points).

### Key usage

| When (UTC) | usage |
|---|---|
| 2026-11-18 02:15:27 (before) | $5.904632555 |
| 2026-11-18 03:23:20 (5 min after the last run ended at 03:18) | $6.14256085 |

Cost of today's runs: **$0.237928** (computed from tokens: $0.237).
