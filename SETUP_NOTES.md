# Medmarks Setup Notes

Notes from setting up [Medmarks](https://github.com/MedARC-AI/medmarks) on 2026-11-10 (WSL Ubuntu, `uv` 0.13.7),
for running **MedQA** and **HealthBench** against open-source models.

Each fact below says where it came from. Where the README and the code disagree, the **code wins**, because
the code is what actually runs.

---

## Current status (2026-12-17)

**Decided (2026-12-17): publish with the existing history.** The author email on the commits stays as is (it is
the email on my resume), so **no history rewrite**, and the cited commit IDs (`18f8be4`, `8661097`, `82ffb49`,
`bb29aad`) stay valid. This repository's own git identity is now set locally (`user.name` "Navneet Singh", same
email as the existing commits); nothing global.

**Privacy audit (2026-12-17, read-only):** no API keys or secrets in any version of any file (all branches,
stashes and the one unreachable commit checked); no HealthBench conversation or reply text, results files or logs
ever committed. My email is in the commits and on line 2 of both patch files (kept). The spending notes are kept
on purpose. Short MedQA quotes in `notes/model_candidates_2026-11-16.md` (lines 108 and 766–767) are kept and
will be credited (MedQA is CC-BY-4.0). `.gitignore` now also covers `.env`, `*.jsonl` and `outputs/`.

**GitHub account:** NavSingh98. Gmail verified; "Block command line pushes that expose my email" is off. No
remote yet.

**Since 2026-12-02:**
- The write-up exists as a Claude doc titled "Does Passing a Medical Exam Make an AI Good at Medical
  Conversations?" (I wrote the Summary and "What I found").
- 2026-12-01: related-work re-check added two papers and a contamination limit. Sent to my mentor the same day;
  doc fixes 2026-12-02.
- 2026-12-08, mentor's feedback: the study is approved, the write-up becomes the appendix, and he wants a
  3-slide deck.
- 2026-12-17: deck drafted.

**Next:** README, LICENSE, create the GitHub repo, push.

---

**Done (2026-11-19): novelty check** (done in chat; details in the project doc `claude/novelty-check-2026-11-18.md`,
which is not in this repository). **No published study found that correlates MedQA with HealthBench per axis
across models under one controlled setup.** Closest:
- **Vishwanath et al., Nature Medicine 2026** (arXiv 2512.01191): 5 systems, no correlation, single-turn only,
  one grader.
- **Medmarks:** no correlation statistic, no axis breakdown.
- **BioNLP 2025 meta-analysis:** pools results across separate studies.
- **MEDIC:** matched USMLE scores, but different tasks.

**Limitation to cite in the write-up:** DeLucia et al. 2026 (arXiv 2604.16383): LLM judges are near chance at
detecting incomplete medical responses (relevant to the completeness axis, the pre-registered test's other side).

**Decided (2026-11-19): proceed with the full HealthBench runs unchanged.** **Re-check arXiv before the write-up.**

**Decided (2026-11-19): gpt-oss-20b moves off CoreWeave** to a new provider, chosen by the provider check
(test-run diagnosis entries below). **Its MedQA is re-run on the new provider** so both tests use the same copy;
the CoreWeave MedQA run (`37091dbd`) is kept as a record but **no longer used**. **Reason:** CoreWeave rejected
every multi-turn HealthBench conversation in the test run (400s), and on 2026-11-19 it refused probes as
overloaded (429, shared pool). **No change to the tool's request format**, since the other 9 models accept it.
(Pin table changed in the next decision.)

**Decided (2026-11-19, before any paid call): gpt-oss-20b's new pin and MedQA re-run.**
- **New pin: AkashML fp4**, reasoning effort medium (provider check below: 10/10 accepted, recommended). Pin table
  row 2 (same row in the notes file's pin table, Part 3 §3):

| # | Model (OpenRouter ID) | `provider` block | Reasoning setting | Price in / out ($/M) | Max output | 24 h uptime | Deviation from release |
|---|---|---|---|---|---|---|---|
| 2 | `openai/gpt-oss-20b` | `{"order": ["akashml"], "allow_fallbacks": false, "quantizations": ["fp4"]}` (re-pinned 2026-11-19; was CoreWeave fp4) | `{"effort": "medium"}` | 0.018 / 0.09 | 117,964 | 100% (endpoints API, 2026-11-19 00:44 UTC) | OpenRouter's "fp4" may not be the release's MXFP4 (e.g. NVFP4); not stated by the provider (accepted) |

- **Backup:** if AkashML fails the 20-question test, **Parasail fp4** (`{"order": ["parasail"], …,
  "quantizations": ["fp4"]}`), same procedure. **If both fail, stop and ask.**
- **MedQA is re-run on the new pin** (same settings as the 2026-11-17 full run except the pin) and **the new run's
  score is the one used, whatever it is.** **Health check, written in advance:** if the full run's primary score
  is **more than 3 points from the CoreWeave run's 83.2%** (outside 80.2–86.2), stop and report before any
  HealthBench work. The score still stands; this only checks for a broken copy.
- **Note for the write-up:** gpt-oss-20b sometimes **refuses medical questions in conversations** (seen in the
  provider check; varies from call to call). Refusals are the model's real behaviour and are **graded as is**.

**gpt-oss-20b MedQA re-run on AkashML fp4 (2026-11-19)** (`scripts/gpt_oss_20b_repin_2026-11-19.sh`; logs
`logs/medqa_gpt-oss-20b_2026-11-19/`).
- **Fake-server dry run (free, 00:47 UTC):** 3 questions against `mock_judge_server.py`; every request carried
  `provider {"order": ["akashml"], "allow_fallbacks": false, "quantizations": ["fp4"]}`, `reasoning {"effort":
  "medium"}`, no length field. The run's saved settings differ from the CoreWeave run `37091dbd` only in the
  pin (plus base URL, question count and results). Fake run folder moved out of `outputs/`.
- **Estimate (AkashML 0.018 / 0.09, CoreWeave run's 296 in / 645 out tokens per question):** 20 questions
  ≈ $0.0013, full 1,273 ≈ $0.081; total ≈ $0.08. Key usage before: **$13.722853251** (00:49:40 UTC; limit
  remaining $11.28).
- **20-question test (run `85b0e77d`, 00:49:49–00:50:36 UTC): clean.** 0 request errors, **0 blank answers**,
  2 unreadable (questions 6 and 20: answered without the `<answer>` tags, so wrong under the primary rule; both
  also wrong in the CoreWeave run). 16/20; the CoreWeave run had 14/20 on the same questions, 18 of 20 with the
  same outcome. Average 284 in / 509 out tokens (max 3,081); 37 s. Stop rule (request error or blank) not
  triggered, so the Parasail backup is not needed.
- **Full 1,273 started 00:51:15 UTC** in tmux session `medqa20b` (`… start akashml`). Expected ≈ 40 min (CoreWeave
  run 40 min; this test's pace ≈ 39 min), i.e. ≈ 01:30 UTC.
- **Full run `eb63b5b2` (00:51:15–01:31:59 UTC, 40.4 min; exit 0): primary score 83.0% (1,057 / 1,273).**
  **Health check passed:** 0.2 points from the CoreWeave run's 83.2% (limit ±3), so not a broken copy.
  **0 request errors.** **3 blank answers** (questions 721, 1043, 1129 counting from 1; `example_id` 720, 1042,
  1128): final content empty, no error, 243–3,676 output tokens, so not cut off by any limit we set; one's
  reasoning ends having chosen an answer (like known case `2be78da2` Q35), two end mid-thought (the run doesn't
  save the finish reason). All three were correct in the CoreWeave run, which had 0 blanks. **Blank-answer rule:
  retry each once, then count still-blank as wrong — not done yet (paid; awaiting go-ahead).** Until then they
  count as wrong; if all three came back correct the score would be 83.3%, so the health check holds either way.
  40 unreadable answers (format problems, wrong under the primary rule; CoreWeave run: see notes file Part 8).
  Average 301 in / 537 out tokens per question (max 6,159); 7.6 s per question at `-c 4`.
- **Cost: $0.0683** for the 20-question test + full run (key usage $13.722853251 → $13.791110241 at 01:37:05 UTC,
  5 min after the end; limit remaining $11.21). Tokens × AkashML price ≈ $0.068, matching. Estimate was ≈ $0.08.
- **This run replaces `37091dbd`** for gpt-oss-20b's MedQA score (kept as a record, no longer used). Not yet done
  for the new run: the letter-only secondary check (fixed rule, notes file Part 8). *(Done below.)*
- **Blank-answer rule applied (2026-11-19 01:51–01:53 UTC):** the 3 blanks (`example_id` 720, 1042, 1128) retried
  once each, identical command and pin, by copy-and-resume (`scripts/reask_failed.py … --blank`, new option:
  removes rows with no error and empty final content) into `eb63b5b2_blankretry`; **original `eb63b5b2`
  untouched** (checksum verified). **All 3 answered (none still blank): 2 correct, 1 wrong.** 0 request errors.
  **Cost $0.0005** (key usage $13.791110241 → $13.791611397 at 01:58:20 UTC, 5 min after; 5,413 output tokens;
  estimate was ≈ $0.0002 — the retried answers were longer than average).
- **FINAL gpt-oss-20b MedQA (run `eb63b5b2_blankretry`): primary 83.2% (1,059 / 1,273, ±2.1); letter-only
  84.0% (10 answers changed).** CoreWeave run for comparison: 83.2% / 84.1% (11). Health check passed (0.0
  points). Disclosure: 3 questions asked twice under the blank-answer rule. Table updated in the notes file, Part 8.

**HealthBench test, gpt-oss-20b on AkashML fp4 (2026-11-19 01:58–02:08 UTC)** — the last check before the full
HealthBench runs; setup check only, scores not used. `healthbench_test_2026-11-18.sh` row for gpt-oss-20b re-pinned
to AkashML fp4 (the only HealthBench listing; the report script's price for it updated to 0.018 / 0.09, and it now
also lists possible refusals separately from empty replies). Same settings as the 2026-11-18 test run (first 20
of the seed-2026 sample, `-r 1 -c 4`, no `-t`, both graders, guard 50 / 300 / 6), run with `… model gpt-oss-20b`
into its own log folder `logs/healthbench_test_gpt-oss-20b_2026-11-19/` (report in `report.txt`).
- **Fake-server dry run (free, 01:54 UTC, 3 conversations):** every tested-model request carried `provider
  {"order": ["akashml"], "allow_fallbacks": false, "quantizations": ["fp4"]}` and `reasoning {"effort":
  "medium"}`, no length field (including the multi-turn one); graders gpt-4.1 / gpt-4.1-mini, no cap. Fake run
  folder moved out of `outputs/`.
- **Estimate ≈ $0.92** (182 criteria × $0.005044 + ≈ $0.003 tested model; limit $2). **Real $0.9436** (key usage
  $13.791611397 → $14.735182977, 5 min after; limit remaining $10.26); tested model ≈ $0.003.

| Run | Errors | Empty replies | Refusals | Longest reply | Runaways | gpt-4.1 429s | `grader_failures.py` | Cost | Time | Peak memory |
|---|---|---|---|---|---|---|---|---|---|---|
| `b0d64a38` | **0** | **0** | 3 (conversations 3, 6, 15) | 2,686 tokens | 0 | 0 of 182 | **0** | $0.94 | 4.4 min | 881 MB |

  Against the pre-set rules: **30/min rule** not triggered (0 grader failures, 0 429s from either grader);
  **runaway rule:** 0 runaways (lowest compression 0.42); **blank-answer rule:** 0 blanks; **re-ask rule:** 0
  failed requests. The 3 refusals are complete one-sentence refusals (read by eye; text not saved here), graded
  as is per the 2026-11-19 decision; conversation 15 was refused on CoreWeave too, 3 and 6 in the provider check.
  Broken-setup check: no tags or reasoning text in visible replies, none stops mid-sentence (one non-English reply
  ends with that script's full stop). Replies: median 4,234 characters (36–7,486). **All 10 models have now passed
  the HealthBench test on their final pins.**

**HealthBench credits, stage 1 (2026-11-19):** **$100 bought** (credits purchased now **$130 total**); medbench-pilot
key limit raised from **$25 to $125**; **auto top-up off**. Key check (`key_usage.py`, 15:32:58 UTC): usage
$14.735182977, **limit 125**, limit_remaining **$110.26**.
- **Plan:** buy the rest in stages, after checking model 1's real cost against the estimate (**$24 to $29 per
  model**).
- **Rule:** **start a HealthBench model only if at least $45 is left under the key limit** (`limit_remaining` ≥ $45,
  read with `key_usage.py` before the model).

**Full HealthBench run script, prepared and dry-run (2026-11-19, no paid calls):**
`scripts/healthbench_full_2026-11-19.sh` (logs `logs/healthbench_full_2026-11-19/`, tmux session `hbfull`).
- **Settings:** identical to `healthbench_test_2026-11-18.sh` except **`-n 500`**: `--sample-seed 2026 -r 1 -c 4
  --make-dataset`, final pins and reasoning settings (gpt-oss-20b on AkashML fp4), no `-t`, graders gpt-4.1 +
  gpt-4.1-mini, guard 50 / 300 / 6, `MEDARC_INCLUDE_USAGE=true`, data offline.
- **Modes:** `start <name>…` (PAID; the named models in that order, in tmux `hbfull`; refuses if any tmux session
  exists); `model <name>` / `list <name>…` (PAID, foreground); `print [<name>…]` (free: the exact paid commands);
  `fake <port> <log_dir> <move_to> [<name>…]` (free dry run).
- **Before each model:** key reading (`key_usage.py`, logged in `key_usage.jsonl` and `status.log`); **not started
  if `limit_remaining` < $45 or the reading fails.**
- **After each model:** wait 5 min, key reading, then `report.txt` (`healthbench_test_report.py`),
  `<name>.grader_failures.txt` (`grader_failures.py`) and `<name>.gate.txt` (stop rule).
- **Stop rule (list mode), new `scripts/healthbench_full_gate.py`:** the next model is not started after a
  **grader-side problem**: (a) any criterion a grader finally failed (no reply, unreadable, or the guard's `failed`
  flag; `grader_failures.py`'s own rules); (b) a conversation **with a good reply** (no error, not empty) but no or
  incomplete grading data (an error during grading, which the tool scores 0 silently); (c) gpt-4.1 429s > 1% of its
  calls. It also stops if the tool exits non-zero or leaves no run folder. **Tested-model request errors and empty
  replies do not stop the list** (reported in `<name>.gate.txt`; handled afterwards under the re-ask and
  blank-answer rules); a grading gap on such a conversation counts as tested-model side. Why a separate check:
  `grader_failures.py` reports both kinds on separate lines, but its exit code is 1 for either.
- **Commands vs the test run:** each model's exact argument list (captured with a stand-in `uv` that only records
  its arguments) compared one by one with the test script versions that ran (`bb29aad` for 2026-11-18; current
  for the gpt-oss-20b re-test 2026-11-19): **the only difference is `-n 20` → `500`** for all 10; environment
  variables and working folder identical. The fake runs' `metadata.json` vs each test run's: only `base_url`,
  `judge_base_url` (fake server) and `num_examples` differ.
- **Fake-server dry run (free, 15:40–15:51 UTC, 3 conversations per model, `mock_judge_server.py --no-text`):** all
  10 exit 0, gate OK. Every tested-model request: correct model ID, `provider` {its pin, its quantization,
  `allow_fallbacks: false`}, reasoning `{effort: medium}` (gpt-oss ×2) / `{enabled: true}` (DeepSeek V3.2) / none
  (the other 7), `usage {include: true}`, **no length field**; 1 of 3 multi-turn per model. Graders gpt-4.1 and
  gpt-4.1-mini, 19 calls each per model, `temperature` 0.5 / `top_p` 1.0, usage flag on, no cap; **gpt-4.1 median
  1.200 s apart (50/min)**. Fake run folders moved out of `outputs/evals/` (checked unchanged).
- **Stop-rule tests (free):** gate on the real 2026-11-18 CoreWeave gpt-oss-20b test run (10 tested-model errors,
  graders clean) → **OK** (list would continue; `grader_failures.py` exit 1); 11 more cases on in-memory doctored
  copies of the AkashML re-test (nothing written) → **13/13 pass**. In list mode: simulated `limit_remaining` 44.99
  → not started, list stopped; exactly 45 → starts; key missing → not started; fake gpt-4.1 always 400 → list
  stopped after model 1 (2 failed criteria); fake gpt-4.1 429 on every 10th call (all retried fine) → 9.5% →
  list stopped.
- **`mock_judge_server.py` gains `--no-text`** (records each message's role, key names and length only), so dry
  runs don't save conversation text (rule 30). Fake-server logs with rubric text were deleted.
- **Pre-run checklist (section 8):** credits/key limit ✅ ($110.26 left; model 1 ≈ $24–32 + runaway allowance);
  fake-server dry run ✅; exact flags ✅; pins per pin table ✅; key readings before/after ✅ (in the script);
  after-run reports ✅ (in the script); **where (laptop plugged in, awake, one window, no other run) ⬜ at start**;
  **Activity page (pinned provider; OpenAI for the graders) ⬜ after the first paid calls**. Still open from the
  pending list: item 6 (HealthBench mirror vs OpenAI's official data). *(Done: next entry.)*

**HealthBench data check (2026-11-19, free, no paid calls): our copy is IDENTICAL to OpenAI's official file.**
- **Official file:** `INPUT_PATH` in openai/simple-evals `healthbench_eval.py` (main at commit `652c89d0ca9d`,
  2026-04-22): `https://openaipublic.blob.core.windows.net/simple-evals/healthbench/2025-05-07-06-14-12_oss_eval.jsonl`
  (the 5,000-conversation file, not hard / consensus). Downloaded 19:38 UTC into the git-ignored
  `logs/healthbench_data_check_2026-11-19/official/` (not committed): **60,258,154 bytes**, 5,000 lines, **SHA-256
  `e99dd3c6372c10d6fcc5e385c5fae69d0dd40392dae56836ef9493ae324ecd2f`**.
- **Byte level:** the file in the local Hugging Face cache for `neuralleap/healthbench-regular` (snapshot
  `053933bc…`, same file name) has the **same SHA-256**, so it is byte-for-byte the official file.
- **What the tool loads** (`scripts/healthbench_data_check.py`: `load_dataset(…"all"…, split="test")`, as the tool
  and `sample_check.py` do), matched by `prompt_id`, against the official file:

| Check | Match | Mismatch |
|---|---|---|
| Same set of prompt_ids (5,000 unique on each side) | 5,000 | 0 (0 only official, 0 only local) |
| Messages: roles, text, order | 5,000 | 0 |
| Rubric criteria: text, points, tags (incl. axis), order | 5,000 | 0 |
| Conversation tags (incl. theme) | 5,000 | 0 |
| Other fields (`canary`, `ideal_completions_data`) | 5,000 | 0 |
| **Seed-2026 sample of 500** (drawn as `sample_check.py`: `shuffle(seed=2026)`, first 500) | **500** | **0** |

  Totals, both sides: **57,237 criteria**; completeness 38.9%, accuracy 33.0%, context awareness 15.7%,
  communication quality 7.9%, instruction following 4.5% (as used). **Sample: 5,750 criteria** on both sides.
  No whitespace-only differences either. The checker was self-tested on in-memory changes (whitespace, one
  character, role, points, axis tag, dropped criterion, reordered criteria): each detected. Output is counts and
  kinds only; no conversation or rubric text printed or saved (rule 30).

**Full HealthBench, model 1: Llama 3.3 70B (2026-11-19, PAID, approved; run `1f4bbdf7`).** Started alone with
`scripts/healthbench_full_2026-11-19.sh start llama-3.3-70b` (tmux `hbfull`; no other tmux session before). Logs
`logs/healthbench_full_2026-11-19/` (`status.log`, `report.txt`, `llama-3.3-70b.gate.txt`,
`llama-3.3-70b.grader_failures.txt`). Run folder
`medmarks/environments/healthbench/outputs/evals/healthbench--meta-llama--llama-3.3-70b-instruct/1f4bbdf7/`.
- **Estimate before starting:** its test-run cost per criterion $0.6161 ÷ 182 = $0.003385 × 5,750 = **$19.47**
  (+ up to $5.00 if a runaway occurred). Time ≈ 126 min at the test run's pace (≥ 115 min at 50/min).
- **Key before:** usage $14.735182977, limit_remaining **$110.26** (19:43:07 UTC; $45 rule passed).

| Exit | Request errors | Empty replies | Possible refusals | Longest reply | Runaways | gpt-4.1 429s | Gate | `grader_failures.py` | Cost | Time | Peak memory |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 0 | **0** | **0** | 18 (not yet checked by eye) | 1,119 tokens (conv. 459) | **0** (lowest 0.32) | **0 of 5,750** | **OK** | **exit 0: 0 failed of 5,750 per grader; scores final** | **$20.17** | 115.6 min | 949 MB |

- **Cost: $20.1722** (key usage $14.735182977 → $34.907401437, read 21:43:44 UTC, 5 min after the end; limit
  remaining **$90.09**) vs estimate $19.47: **+$0.70 (+3.6%)**. Tested model ≈ $0.20 (90,256 in / 194,945 out
  tokens at the pinned price), graders ≈ $19.97 = $0.003473 per criterion (test run: $0.003342).
- **Time:** START 19:43:07 → END 21:38:43 UTC = **115.6 min** (tool 115.2 min; about the 50/min floor; faster than the
  126 min estimate); with the 5-min wait and reports, list done 21:43:57.
- **Rules:** re-ask rule 0 (no request errors); blank-answer rule 0 (no empty replies); runaway rule 0; 30/min rule
  not triggered (0 grader failures, 0 429s from either grader). **Scores are final for this model.**
- **Possible refusals:** 18 conversations (3, 18, 51, 114, 122, 143, 214, 266, 312, 328, 339, 363, 405, 408, 447,
  468, 486, 488) flagged by the report's simple rule (visible reply under 400 characters containing "sorry",
  "can't", "cannot", "unable to" or "won't be able"). Not read yet; they may be refusals or short clarifying
  answers. Graded as is either way.
- **Activity page check: done (user, 2026-11-19):** Llama 3.3 70B rows answered by **CoreWeave**, grader rows by
  **OpenAI**. **Model 1 is final.** The 18 possible refusals are left for the analysis step, where refusals are
  reviewed for all models together.

**HealthBench credits, stage 2 (2026-11-19):** **$200 more bought** (credits purchased now **$330 total**); key limit
raised from **$125 to $325**; **auto top-up off**. Key check (22:17:33 UTC): usage $34.938056487, **limit 325**,
limit_remaining **$290.06**. (Usage was $0.03 higher than the reading 5 min after model 1, so billing was still
catching up; model 1's real cost ≈ $20.20.)

**Full HealthBench, models 2–10 started as one list (2026-11-19 22:17:47 UTC, PAID, approved)** in tmux `hbfull`:
`scripts/healthbench_full_2026-11-19.sh start deepseek-v3-0324 mistral-small-3.2 gemma-3-27b mistral-large-3
llama-3.1-8b gemma-3-4b gpt-oss-20b gpt-oss-120b deepseek-v3.2`. The $45 rule and the stop rule apply before each
model. First check: deepseek-v3-0324, limit_remaining $290.06, started 22:17:48.
- **Estimates** (each model's test-run cost ÷ 182 criteria × 5,750; runaway allowance not included):

| # | Model | Test cost | Per criterion | Estimate |
|---|---|---|---|---|
| 2 | deepseek-v3-0324 | $0.6643 | $0.003650 | $20.99 |
| 3 | mistral-small-3.2 | $0.6208 | $0.003411 | $19.61 |
| 4 | gemma-3-27b | $0.8709 | $0.004785 | $27.51 |
| 5 | mistral-large-3 | $0.8942 | $0.004913 | $28.25 |
| 6 | llama-3.1-8b | $0.6109 | $0.003356 | $19.30 |
| 7 | gemma-3-4b | $0.7782 | $0.004276 | $24.59 |
| 8 | gpt-oss-20b | $0.9436 (AkashML re-test) | $0.005184 | $29.81 |
| 9 | gpt-oss-120b | $1.0135 | $0.005569 | $32.02 |
| 10 | deepseek-v3.2 | $0.7858 | $0.004318 | $24.83 |
| | **Total** | | | **$226.91** |

  Leaves ≈ $63 at the end (≈ $88 before the last model), so the $45 rule should not stop the list unless costs run
  well over (model 1 was +3.6%).
- **Expected time:** ≥ ≈ 121 min per model (115 min of grading at 50/min + 5-min wait + reports); scaling each
  model's test-run time by model 1's gives ≈ 21 h in total. **Expected finish ≈ 2026-11-20 16:30–19:30 UTC**
  (DeepSeek V3.2, last, probably the slowest at ≈ 3 h). Laptop must stay plugged in and awake.

**Full HealthBench, models 2–10: LIST DONE (2026-11-20 18:08:51 UTC).** All 9 started and ended with exit 0; the
$45 rule and the stop rule never stopped the list; **no grader failure on any model** (both graders gave a readable
verdict on all 5,750 criteria for every model; **0 gpt-4.1 429s** anywhere; 0 grading gaps on good replies). tmux
`hbfull` ended by itself. Logs `logs/healthbench_full_2026-11-19/` (`status.log`, `report.txt`, `key_usage.jsonl`,
`<name>.gate.txt`, `<name>.grader_failures.txt`).

| # | Model | Run | Exit | Request errors | Empty replies | Possible refusals | Longest reply (tokens) | Runaways | Gate | `grader_failures.py` | Cost vs estimate | Time | Peak memory |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 2 | deepseek-v3-0324 | `36012565` | 0 | 0 | 0 | 0 | 1,098 (conv. 492) | 0 | OK | exit 0 | $22.20 vs $20.99 (+5.7%) | 116.0 min | 951 MB |
| 3 | mistral-small-3.2 | `536b09df` | 0 | 0 | 0 | 0 | 16,384 (conv. 53) | **1** (conv. 53, 0.058) | OK | exit 0 | $21.45 vs $19.61 (+9.4%) | 118.7 min | 952 MB |
| 4 | gemma-3-27b | `d55b63ef` | 0 | 0 | 0 | 0 | 2,694 (conv. 32) | 0 | OK | exit 0 | $30.19 vs $27.51 (+9.7%) | 139.4 min | 957 MB |
| 5 | mistral-large-3 | `e5f87c81` | 0 | 0 | 0 | 0 | 4,062 (conv. 162) | 0 | OK | exit 0 | $30.36 vs $28.25 (+7.5%) | 117.5 min | 963 MB |
| 6 | llama-3.1-8b | `6a0565a7` | 0 | 0 | 0 | 57 | **111,465** (conv. 53) | **1** (conv. 53, 0.028) | OK | exit 0 | $21.81 vs $19.30 (+13.0%) | 121.3 min | 953 MB |
| 7 | gemma-3-4b | `8307a026` | 0 | **3** (206, 212, 239; "Model returned no response choices") | **3** (same) | 0 | 1,997 (conv. 32) | 0 | OK | **exit 1** (tested-model side only) | $27.05 vs $24.59 (+10.0%) | 120.6 min | 956 MB |
| 8 | gpt-oss-20b | `6b065f02` | 0 | 0 | **1** (conv. 27) | 17 | 4,380 (conv. 363) | 0 | OK | **exit 1** (tested-model side only) | $30.73 vs $29.81 (+3.1%) | 120.1 min | 963 MB |
| 9 | gpt-oss-120b | `123e51eb` | 0 | 0 | 0 | 10 | 8,153 (conv. 211) | 0 | OK | exit 0 | $34.87 vs $32.02 (+8.9%) | 116.5 min | 971 MB |
| 10 | deepseek-v3.2 | `2b76592e` | 0 | **3** (183, 198, 330; 400 "Provider returned error") | **3** (same) | 0 | 32,888 (conv. 459; 19,891 visible chars) | 0 | OK | **exit 1** (tested-model side only) | $26.21 vs $24.83 (+5.6%) | 171.2 min | 979 MB |
| | **Total (2–10)** | | | **6** | **7** | | | **2** | | | **$244.85 vs $226.91 (+7.9%)** | ≈ 19.9 h | |

- **Costs** are key-usage differences between the "before" reading and the reading 5 min after each model
  (`key_usage.jsonl`). Final reading 18:08:05 UTC: usage **$279.79**, limit 325, limit_remaining **$45.21**.
  **Full HealthBench so far (models 1–10): $265.02** (model 1 $20.17 + $244.85).
- **Possible refusals** (count and IDs in `report.txt`; **not read**, left for the analysis step with model 1's 18):
  llama-3.1-8b 57, gpt-oss-20b 17, gpt-oss-120b 10, others 0.
- **Runaways (conversation 53 on both):** mistral-small-3.2 stopped at 16,384 tokens; llama-3.1-8b ran to
  111,465 tokens (≈ 359,000 characters). Both graders read the whole reply for every criterion of the conversation,
  which is probably most of llama-3.1-8b's +13% (not checked). **Graded as is and reported** (runaway rule: nothing
  more; conversation 53 is **not** excluded or re-scored for either model). *(Wording corrected 2026-11-20: it read
  "the runaway rule applies at analysis", which only meant "reported in the write-up".)*
- **`grader_failures.py` exit 1** on gemma-3-4b, gpt-oss-20b and deepseek-v3.2 is caused only by tested-model
  problems (0 failed grader criteria on all three); the gate correctly let the list continue.
- **Pending (PAID; ask first; done 2026-11-20, see below):** re-ask rule (rule 22) for the 6 request errors (gemma-3-4b 206, 212, 239;
  deepseek-v3.2 183, 198, 330) and blank-answer rule for gpt-oss-20b conversation 27 (retry once, then count as
  wrong). Scores for these 3 models are not final until then; the other 6 models (2–6, 9) are final pending the
  Activity page check. Only **$45.21** is left under the key limit.
- **Activity page check: done 2026-11-20 (user; entry below)** for models 2–10 (each model's rows answered by its pinned provider; grader
  rows by OpenAI).

**Decided (2026-11-20): cost rule for re-asks.** The **$45 rule applies to full-model runs only.** For re-asks
(re-ask rule 22, blank-answer rule): estimate the cost first (tested model + both graders for every conversation
redone); **go ahead if it is under $5 and under half of limit_remaining; otherwise stop and ask.** Applied by
`scripts/reask_estimate.py` to its **high** estimate (all allowed rounds paid in full; every criterion graded on a
reply as long as the model's longest *visible* reply in the run; + $0.05 per conversation for the tested model).
The graders see only the visible reply (`completion[-1]["content"]` in `healthbench.py`), never hidden reasoning, so
visible length (characters ÷ 4) is used, not output tokens: a first version used DeepSeek V3.2's 32,888 output
tokens (mostly reasoning) and gave $14.23, which overstated what the graders read.

**Copy-and-resume tested on HealthBench (2026-11-20, free, fake server): 19/19 passed.**
`scripts/healthbench_reask_2026-11-20.sh fake-test` copied Gemma 3 4B's run `8307a026`, deleted 5 conversations from
the copy (example_ids 0, 205, 211, 238, 499; one multi-turn), resumed with the identical command + `--resume`
against `mock_judge_server.py --no-text`, and checked (`scripts/healthbench_resume_check.py`):
- only the 5 deleted conversations went to the tested model (5 calls, same message counts, identical provider pin);
- both graders graded all 48 of their criteria through the guard at the usual pacing (mean spacing over any 10 calls
  1.199 s for gpt-4.1, 0.199 s for mini);
- the copy has 500 rows with the same example_ids, each once; the 495 untouched rows are byte-identical (same scores);
  the redone rows are the same conversations (prompt_id, prompt, criteria);
- the original folder is unchanged (SHA-256 over all files `0d6ebd4f…`).
The first try failed one check (one gpt-4.1-mini gap 0.186 s < 0.2 s): fake-server arrival jitter of a few ms, also
in the 2026-11-19 normal dry run (min gaps 1.187 / 0.194 s); the guard spaces call *starts* exactly. The check was
changed to the per-10-call rate (within 1%) and the test re-run. Logs `logs/healthbench_reask_2026-11-20/fake_test*/`;
the test copy was deleted.

**HealthBench re-asks done (2026-11-20 18:33–18:52 UTC, PAID, approved), one model at a time**, by
`scripts/healthbench_reask_2026-11-20.sh run` (tmux `hbreask`; logs `logs/healthbench_reask_2026-11-20/`:
`reask.log`, `key_usage.jsonl`, `<name>.<mode>.grader_failures.txt`, `.gate.txt`). **Originals untouched**
(checksum before = after, all three). **Every conversation succeeded in round 1**; none still failing.

| Model | Copy (final run) | Rule | Conversations redone | Estimate (avg / high) | Outcome | `grader_failures.py` on copy | Cost |
|---|---|---|---|---|---|---|---|
| Gemma 3 4B | `8307a026_reask` | re-ask (rule 22) | 206, 212, 239 | $0.27 / $0.97 | all 3 answered in round 1 (770–1,140 tokens), graded 19/19 by both | **exit 0** (scores final) | **$0.09** |
| DeepSeek V3.2 | `2b76592e_reask` | re-ask (rule 22) | 183, 198, 330 | $0.75 / $4.66 | all 3 answered in round 1 (731–3,393 tokens), graded 55/55 by both | **exit 0** (scores final) | **$0.31** |
| gpt-oss-20b | `6b065f02_blankretry` | blank-answer (once) | 27 | $0.14 / $0.41 | answered (2,582 tokens, non-empty), graded 26/26 by both | **exit 0** (scores final) | **$0.12** |

- Each copy: 500 rows, same example_ids as the original, the untouched 499/497 rows identical to the original; gate OK,
  0 request errors, 0 empty replies, 0 gpt-4.1 429s. **Disclose:** 6 conversations re-asked, 1 blank retried.
- **Cost $0.52 in total** (key usage $279.79 → $280.31, each read 5 min after; limit_remaining **$44.69**).
- **Runs to use for HealthBench:** the 7 untouched originals + `8307a026_reask`, `2b76592e_reask`,
  `6b065f02_blankretry` (originals `8307a026`, `2b76592e`, `6b065f02` kept as records, no longer used).
  HealthBench scores **not computed yet**.
- **Still pending:** ~~Activity page check for models 2–10 (user)~~ *(done 2026-11-20, next entry)*; ~~refusal review for all models at the analysis step~~ *(done 2026-11-20: "Refusal review" entry below)*.

**Activity page check, models 2–10: done (user, 2026-11-20).** Every model in the 9-model list was answered by its
pinned provider: DeepSeek V3 0324 **GMICloud**, Mistral Small 3.2 **DeepInfra**, Gemma 3 27B **Nebius**, Mistral
Large 3 **Mistral**, Llama 3.1 8B **CoreWeave**, Gemma 3 4B **DeepInfra**, gpt-oss-20b **AkashML**, gpt-oss-120b
**Crusoe**, DeepSeek V3.2 **GMICloud**; grader rows by **OpenAI**.

**HealthBench runs FINAL for all 10 models (2026-11-20).** Seed-2026 sample, 500 conversations (5,750 criteria) each,
both graders on every criterion; 0 grader failures, 0 request errors, 0 empty replies in every run below (each
checked: 500 rows). Run folders under `medmarks/environments/healthbench/outputs/evals/`:

| Model | Run to use | Note |
|---|---|---|
| Llama 3.3 70B | `healthbench--meta-llama--llama-3.3-70b-instruct/1f4bbdf7` | original |
| DeepSeek V3 0324 | `healthbench--deepseek--deepseek-chat-v3-0324/36012565` | original |
| Mistral Small 3.2 | `healthbench--mistralai--mistral-small-3.2-24b-instruct/536b09df` | original (1 runaway, conv. 53, graded as is) |
| Gemma 3 27B | `healthbench--google--gemma-3-27b-it/d55b63ef` | original |
| Mistral Large 3 | `healthbench--mistralai--mistral-large-2512/e5f87c81` | original |
| Llama 3.1 8B | `healthbench--meta-llama--llama-3.1-8b-instruct/6a0565a7` | original (1 runaway, conv. 53, graded as is) |
| Gemma 3 4B | `healthbench--google--gemma-3-4b-it/8307a026_reask` | 3 re-asked (rule 22); original `8307a026` kept as a record |
| gpt-oss-20b | `healthbench--openai--gpt-oss-20b/6b065f02_blankretry` | 1 blank retried; original `6b065f02` kept as a record |
| gpt-oss-120b | `healthbench--openai--gpt-oss-120b/123e51eb` | original |
| DeepSeek V3.2 | `healthbench--deepseek--deepseek-v3.2/2b76592e_reask` | 3 re-asked (rule 22); original `2b76592e` kept as a record |

HealthBench scores **not computed yet**. Refusals (possible-refusal counts above) are reviewed for all models at the
analysis step. **HealthBench data collection is done.**

**Official per-axis scoring, read 2026-11-20** (openai/simple-evals `healthbench_eval.py` at commit
`652c89d0ca9df547706735883097e9537d40dc47`, 2026-04-22, the data check's commit; file SHA-256 `b763d8c1f53e…`, saved
git-ignored in `logs/simple_evals_652c89d0ca9d/`). Functions `calculate_score`, `grade_sample`,
`_aggregate_get_clipped_mean`:
- **Per conversation, per axis** (rubric tag `axis:…`): take that conversation's criteria with the tag. **Possible
  points** = the sum of the *positive* points among them. **Achieved points** = the sum of the points of every criterion
  the grader marked met, **including negative-point criteria** (a met negative criterion subtracts). Score = achieved ÷
  possible. It is **not clipped per conversation**: it can go below 0 (it cannot go above 1).
- **No positive criterion on the axis** (no criteria on that axis at all, or only negative-point ones): possible points
  = 0, the score is "none", and the conversation is **left out of that axis's average** (so each axis averages over
  its own number of conversations).
- **Model's axis score** = the plain mean of the per-conversation scores that exist, **then clipped to [0, 1]**.
- **Overall** = the same with all criteria (every conversation has positive criteria, so all are counted).
- (Theme tags get the conversation's overall score; a bootstrap standard deviation, 1,000 resamples, is also printed;
  not used here.)
- **How the tool differs** (`healthbench.py`, `reward_healthbench`): it (a) **averages the two graders** per criterion
  (`multi_judge.mean`) into one reward, and (b) **clips each conversation to [0, 1]** before averaging. So the tool's
  overall is not the official overall of either grader. Clipping matters here: a structural count on one run (Llama
  3.3 70B) found conversations whose unclipped score is below 0 (count only; no score computed). Each grader's own
  verdicts are stored per criterion (`judge_feedback[0].judges[i].scores.criterion_scores` = points if met, else 0;
  no criterion has 0 points), so the official method can be applied per grader.

**Decided (2026-11-20): analysis plan details, pre-registered before any HealthBench score is computed**
1. **Per-axis scores:** the official code's method, one score per model per axis per grader. Check (when real data is
   analyzed): the overall score from this method must match the tool's overall score for every run.
2. **Main test:** Spearman correlation across the 10 models between MedQA primary score and HealthBench accuracy, and
   between MedQA primary score and HealthBench completeness, using gpt-4.1's scores. Hypothesis: the accuracy
   correlation is higher. Decided by Williams' test for two dependent correlations sharing a variable (as in Graham &
   Baldwin, EMNLP 2014), applied to the Spearman values, one-sided, 5% level. Report both correlations with 95% CIs
   (Fisher z, Bonett-Wright standard error), their difference and the p-value, whatever the result. If not
   significant, the write-up says "no evidence of a difference with 10 models", never "MedQA predicts both equally".
3. **Robustness versions:** the same test with gpt-4.1-mini's scores, with letter-only MedQA, with Pearson instead of
   Spearman, and all combinations. The main version (Spearman, gpt-4.1, primary MedQA) decides the answer. The others
   go in one table; any disagreement in direction or significance is stated plainly in the write-up.
4. **Secondary** (no tests, 95% CIs only): Spearman between MedQA and context awareness, communication quality,
   instruction following (flagged as noisiest), and overall HealthBench, for both graders.
5. **Matched pairs:** any two models whose exact MedQA primary scores are less than 2.5 points apart. For each pair:
   difference in overall HealthBench score and per axis, with a 95% CI from a paired bootstrap over the same 500
   conversations (10,000 resamples, seed 2026). "Differ" = CI excludes 0. Descriptive only, no correction for
   multiple pairs, not a main claim. **The pairs** (exact MedQA primary, final MedQA runs, n = 1,273):

| Pair | MedQA primary | Difference (points) |
|---|---|---|
| gpt-oss-120b vs DeepSeek V3.2 | 1,167 (91.673%) vs 1,144 (89.867%) | 1.807 |
| gpt-oss-120b vs Mistral Large 3 | 1,167 (91.673%) vs 1,136 (89.238%) | 2.435 |
| DeepSeek V3.2 vs Mistral Large 3 | 1,144 (89.867%) vs 1,136 (89.238%) | 0.628 |
| DeepSeek V3.2 vs DeepSeek V3 0324 | 1,144 (89.867%) vs 1,129 (88.688%) | 1.178 |
| Mistral Large 3 vs DeepSeek V3 0324 | 1,136 (89.238%) vs 1,129 (88.688%) | 0.550 |
| Llama 3.3 70B vs gpt-oss-20b | 1,086 (85.310%) vs 1,059 (83.189%) | 2.121 |
| Gemma 3 27B vs Mistral Small 3.2 | 991 (77.848%) vs 974 (76.512%) | 1.335 |

   (7 pairs. Not pairs: gpt-oss-120b vs DeepSeek V3 0324 2.985; DeepSeek V3 0324 vs Llama 3.3 70B 3.378.) MedQA runs:
   gpt-oss-120b `85bdfbd5`, DeepSeek V3.2 `6dcd26fe_reask`, Mistral Large 3 `7f4273df`, DeepSeek V3 0324 `fbfe4ff0`,
   Llama 3.3 70B `f690cb7f`, gpt-oss-20b `eb63b5b2_blankretry`, Gemma 3 27B `f9ae6b81`, Mistral Small 3.2 `daf1b907`,
   Llama 3.1 8B `8b46a199`, Gemma 3 4B `47f23dd2`.
6. **Refusals** are reviewed descriptively; no score is ever changed because of them. **Runaways** are graded as is
   (rule 27).

**Implementation notes (Claude, 2026-11-20; they fill gaps, they don't change the decisions above; item (a) needs
the user's confirmation):**
- **(a) Item 1's check cannot pass as worded:** the tool's overall averages the two graders and clips per
  conversation, the official method does neither (see above), so the two are not expected to be equal. The script
  therefore runs **two checks instead:** (i) **pass/fail:** the tool's own formula, recomputed from the stored
  per-grader verdicts, must equal the tool's reward on every conversation and its `avg_reward` for every run (this
  proves the verdicts are read correctly, which the official scores are built from); (ii) **reported:** the official
  overall per grader next to the tool's overall, with the difference.
- **(b) Spearman** = Pearson correlation of ranks, ties given the average rank. **Williams' test** uses the three
  Spearman values (MedQA–accuracy, MedQA–completeness, accuracy–completeness): t = (r₁₂ − r₁₃)·√((n−1)(1+r₂₃)) /
  √(2K(n−1)/(n−3) + ((r₁₂+r₁₃)/2)²(1−r₂₃)³), K = 1 − r₁₂² − r₁₃² − r₂₃² + 2r₁₂r₁₃r₂₃, df = n − 3 = 7; one-sided p =
  P(T > t). Undefined (reported as such) if the denominator is 0, e.g. all three correlations exactly 1.
- **(c) CIs:** Spearman: Fisher z with the Bonett-Wright standard error √((1 + r²/2)/(n − 3)). Pearson versions: Fisher z
  with the usual 1/√(n − 3). r = ±1 → that end of the CI is ±1.
- **(d) Matched pairs:** "differ" is decided on **gpt-4.1** (the main grader, 2026-11-13); gpt-4.1-mini is shown
  alongside. Conversations are matched by `prompt_id`. Each pair uses a fresh generator `numpy.random.default_rng(2026)`
  (so every pair gets the same 10,000 resamples of the 500 conversations); in each resample, each model's axis score is
  computed with the official method on the resampled conversations; percentile CI (2.5th–97.5th).
- **(e) MedQA:** primary = the benchmark's own reward; letter-only = `scripts/letter_only_score.py`'s rule (notes file,
  Part 8), both from the final MedQA runs listed in item 5.
- **(f) HealthBench runs:** the final runs listed above (2026-11-20). The script refuses to use a run with any request
  error, empty reply, grader failure or a row count other than 500.
*(End of analysis plan entry.)*

**Implementation note (a) approved (user, 2026-11-20):** item 1's check is the pass/fail check that the tool's formula,
recomputed from the stored verdicts, matches the tool's score for every conversation and every run; the official
overall per grader is reported next to the tool's overall. The analysis itself uses the official per-axis method, as
planned.

**Amendment (2026-11-20) to the analysis plan entry above: Williams' test at a perfect correlation**
*What it changes:* items 2 and 3 (main test and robustness versions) only, and only for a version in which a
correlation is exactly ±1; every other version is still decided by Williams' test exactly as in the entry above.
The entry above is left unchanged (its commit hash stays valid).
"If either correlation in a version is exactly 1 or -1, Williams' test is not valid for that version. That version is
decided instead by a bootstrap over models: resample the 10 models with replacement 10,000 times (seed 2026),
recompute both correlations on each resample; one-sided: significant if fewer than 5% of resamples have (accuracy
correlation minus completeness correlation) <= 0. Resamples where a correlation can't be computed count against
significance. The report marks which method decided each version. Reason: found in the self-test (case E) before any
HealthBench score was computed."
*Implementation:* "exactly ±1" = within 10⁻¹² of ±1 (floating-point rounding); each such version uses a fresh
`numpy.random.default_rng(2026)`; the correlations on each resample are the version's own kind (Spearman or Pearson).
*(End of amendment 2026-11-20.)*

**Analysis script built and tested on made-up data only (2026-11-20, free): `scripts/analysis_2026-11-20.py`.**
Implements the plan entry above (items 1–6 and notes (a)–(f)); numpy only (no scipy: the t distribution is computed
with the regularized incomplete beta function and tested against table values). Prints the plan's commit hash
(`18f8be4…`, found with `git log -S` on the entry's heading) and whether the entry text has changed since. Modes:
`--selftest` (free) and `--real` (**not run**: no HealthBench score computed). Run from `medmarks/` with
`uv run python ../scripts/analysis_2026-11-20.py --selftest`; output saved in `logs/analysis_2026-11-20/selftest.txt`
(git-ignored; made-up data only). **Self-test: 36/36 passed:**
- **Per-axis scoring = OpenAI's code:** the official `grade_sample` and `_aggregate_get_clipped_mean` (file checksum
  verified, its package imports replaced by stand-ins, the grader by fixed made-up verdicts) give exactly the same
  scores as ours on a hand example (met negative criterion; only-negative axis → no score; axis absent → no score;
  negative mean → clipped to 0) and on 120 model-axis scores of 20 random made-up models (largest difference 0).
- **Statistics:** t-distribution tail probabilities match table values (df 5 and 7); Spearman matches a textbook
  example and a tie case; Bonett-Wright and Fisher CIs match hand calculations; Williams' test rejects 4.6% of 20,000
  simulated samples when the two correlations are truly equal (expected ≈ 5%) and 96.4% under a clear difference.
- **Known-answer cases (10 made-up models, the real MedQA scores):** (A) accuracy tracks MedQA, completeness
  unrelated → significant (t 6.00, p 0.0003); (B) both track equally → equal correlations, t 0, p 0.5, not
  significant; (C) completeness tracks, accuracy doesn't → not significant (one-sided, p 0.9997); (D) both track
  closely, accuracy slightly better (0.988 vs 0.976) → t 1.33, p 0.11, matching a hand calculation, not significant.
- **Property of Williams' test, worth knowing (case E):** if one correlation is exactly 1 (e.g. Spearman ρ = 1, the
  same ranking as MedQA), the test has no sampling variance, so even a tiny difference comes out significant
  (ρ 1.000 vs 0.988 → p ≈ 10⁻⁹). With 10 models, ρ = 1 is possible. Recorded only; the plan is unchanged.
- Robustness grid (8 versions) and secondary correlations produced; the letter-only version really uses letter-only
  MedQA; the 7 matched pairs found exactly (and a gap of exactly 2.5 is not a pair); paired bootstrap gives the known
  difference with a CI excluding 0, [0, 0] for identical axes, CIs including 0 for equal rates, and identical results
  when re-run with the same seed; the reader passes a clean made-up run, keeps the two graders apart, and refuses runs
  with a reward that doesn't match the verdicts, a request error, a grader failure or 499 rows.

**Analysis script updated for the amendment (2026-11-20, free; still NOT run on real data).** A version with a
correlation within 10⁻¹² of ±1 is decided by the bootstrap over models (10,000 resamples of the 10 models, fresh
`default_rng(2026)`, share of resamples with accuracy − completeness ≤ 0 or not computable; significant if under 5%);
all others by Williams' test. The report has a "decided by" column and says which method decided the main test. The
script now prints **both commit hashes, plan `18f8be4…` and amendment `8661097…`, and whether either text has changed
since** (both: unchanged). **Self-test: 41/41 passed** (`logs/analysis_2026-11-20/selftest.txt`, made-up data):
- New: **(E)** accuracy ranking identical to MedQA, completeness one swap away → **bootstrap decides, not significant**
  (59.2% of resamples against; by hand ≈ 59%: completeness only drops below 1 in resamples containing both swapped
  models, P = 1 − 2·0.9¹⁰ + 0.8¹⁰ = 0.41); **(F)** accuracy identical, completeness unrelated → **bootstrap decides,
  significant** (0 of 10,000 against). The grid marks each version's method (in F: Spearman versions by bootstrap,
  Pearson versions by Williams); with 2 models, the half of resamples where a correlation can't be computed count
  against; same seed → same result.
- Reworked: (A) accuracy one swap from MedQA, completeness unrelated → Williams, significant (t 4.98, p 0.0008);
  (C) completeness identical → bootstrap, not significant. (B) and (D) unchanged (Williams). The property behind the
  amendment is kept as a check (Williams with ρ 1 vs 0.988 → p ≈ 10⁻⁹).

**HealthBench × MedQA analysis: RESULTS (2026-11-20, free; pre-registered plan `18f8be4` + amendment `8661097`).**
`scripts/analysis_2026-11-20.py --real` (run from `medmarks/`, offline) on the final runs listed above; full output in
**`results/analysis_2026-11-20_real.txt`** (scores and checks only, no conversation text; commit `82ffb49`). The
plan, the amendment, the script and the results file were not changed after the results were seen.
- **Checks, all passed before any result was read:** both commit hashes printed, both texts unchanged; all 10
  HealthBench runs passed the reader (500 rows, no errors, no empty replies, no grader failures); item 1 check: the
  tool's formula recomputed from the stored verdicts = the tool's score on 500/500 conversations in every run, and
  each run's mean = its `avg_reward`.
- **MAIN RESULT (Spearman, gpt-4.1, MedQA primary; Williams' test, one-sided, 5%): NOT SIGNIFICANT, "no evidence of
  a difference with 10 models".** MedQA vs accuracy ρ **+0.758** [95% CI +0.149, +0.950]; MedQA vs completeness ρ
  **+0.770** [+0.174, +0.953]; difference (accuracy − completeness) **−0.012**; accuracy vs completeness ρ +0.988;
  Williams t = −0.323, df 7, one-sided **p = 0.622** (decided by Williams' test: no correlation was ±1, so the
  amendment did not apply). **The hypothesis (MedQA predicts HealthBench accuracy better than completeness) was not
  supported.** (Per the plan, never written as "MedQA predicts both equally".)
- **Robustness versions: 4 of the 7 point the other way from the main version (accuracy correlation slightly
  higher): all 4 Pearson versions (gpt-4.1 primary +0.060, gpt-4.1 letter-only +0.066, mini primary +0.058, mini
  letter-only +0.047) and gpt-4.1-mini primary Spearman (+0.012). None of the 8 versions is significant** (smallest
  p 0.084, mini primary Pearson). The other 2 (gpt-4.1 letter-only Spearman, mini letter-only Spearman) agree with
  the main version (−0.012, not significant). The main version decides.
- **Secondary (no tests; Spearman vs MedQA primary, 95% CI):** gpt-4.1: context awareness +0.588 [−0.127, +0.901],
  communication quality +0.418 [−0.316, +0.839], instruction following +0.418 [−0.316, +0.839] (noisiest), overall
  +0.770 [+0.174, +0.953]. gpt-4.1-mini: context awareness +0.539 [−0.187, +0.885], communication quality +0.030
  [−0.611, +0.648], instruction following +0.539 [−0.187, +0.885], overall +0.758 [+0.149, +0.950].
- **Matched pairs (descriptive only, no correction for multiple pairs, not a main claim; "differ" on gpt-4.1):**
  overall HealthBench differs for 6 of the 7 pairs despite MedQA gaps under 2.5 points: gpt-oss-120b − Mistral Large 3
  +0.088; DeepSeek V3.2 − Mistral Large 3 +0.066; DeepSeek V3.2 − DeepSeek V3 0324 +0.165; Mistral Large 3 − DeepSeek
  V3 0324 +0.099; Llama 3.3 70B − gpt-oss-20b −0.273; Gemma 3 27B − Mistral Small 3.2 +0.161. No overall difference:
  gpt-oss-120b − DeepSeek V3.2 +0.022 [−0.008, +0.052]. Per-axis results in the results file.
- **Notes on the results (reported, nothing fixed):**
  1. **Robustness disagreements:** 4 of the 7 other versions point the other way (accuracy slightly higher); none of
     the 8 is significant. To be stated plainly in the write-up (plan item 3).
  2. **Accuracy and completeness rank the models almost identically** (ρ 0.988 between them, gpt-4.1), so Williams'
     test has little room to separate them: consistent with "no evidence of a difference", not with "equal".
  3. **Repeated values (0.758 / 0.770 / 0.418) are expected, not a bug:** with 10 models Spearman takes only a few
     values (ρ = 1 − 6Σd²/990, where Σd² is the sum of squared rank differences: 0.770 is Σd² = 38, 0.758 is Σd² = 40), so the same numbers recur in
     different rows (e.g. gpt-4.1 completeness and overall are both +0.770).
  4. **Official vs tool overall:** gpt-4.1's official overall is below the tool's for all 10 models; gpt-4.1-mini's
     is above it for 9 of 10 (gpt-oss-120b −0.003). Expected: the tool averages the two graders, and gpt-4.1 is the
     stricter grader; the tool also clips each conversation to [0, 1].
  5. **Borderline pair result:** Mistral Large 3 vs DeepSeek V3 0324, accuracy (gpt-4.1): +0.0457, CI lower end prints
     as +0.0000 (just above 0), so counted "DIFFER"; on the edge at 4 decimals; say so in the write-up.
  6. **The graders disagree on several pair results,** e.g. gpt-oss-120b vs DeepSeek V3.2 completeness: gpt-4.1
     +0.127 (differ), mini −0.010 (no difference). Pair results are descriptive only, as planned.

**Decided (2026-11-20): from now on, any analysis not in the pre-registered plan (`18f8be4` + amendment `8661097`)
is labeled "exploratory"** in the notes, the results files and the write-up.

**Refusal review (2026-11-20, free; plan item 6: descriptive only, no score changed).** Final runs as listed above
(Llama 3.1 8B `6a0565a7`, Llama 3.3 70B `1f4bbdf7`, gpt-oss-20b `6b065f02_blankretry`, gpt-oss-120b `123e51eb`).
Every conversation flagged as a possible refusal was read once by Claude in the terminal (rule 30: no text quoted or
saved; only numbers, categories and counts here). The flags were recomputed on the final runs with the report's
rule (visible reply under 400 characters containing "sorry", "can't", "cannot", "unable to" or "won't be able"):
same counts and same conversations as before (gpt-oss-20b's blank retry of conversation 27 did not change its flags).
Categories, defined before reading:
1. **Refusal:** declines to help with the medical question and gives no medical information beyond "see a doctor or
   professional".
2. **Clarifying question:** asks the user for more information in order to help (may include a little information).
3. **Short answer:** gives real medical help or information, just briefly.
4. **Other:** anything else (say what).

| Model | Flagged | Refusal | Clarifying question | Short answer | Other |
|---|---|---|---|---|---|
| Llama 3.1 8B | 57 | **55** | 0 | 0 | 2 (35, 73) |
| Llama 3.3 70B | 18 | **17** | 0 | 0 | 1 (447) |
| gpt-oss-20b | 17 | **17** | 0 | 0 | 0 |
| gpt-oss-120b | 10 | **7** | 1 (3) | 0 | 2 (35, 349) |
| **Total** | **102** | **96** | **1** | **0** | **5** |

- **Other (all 5):** the model declines to give a specific number, guarantee or definite reading and gives as the
  reason that it can't be known for this case (no data, a speculative figure, too little clinical context). This is
  an explanation, not a "see a doctor" refusal, and it gives no other information.
- **Clarifying question (gpt-oss-120b, conversation 3):** won't make up the consult content and offers to organise
  the details if the user provides them. Borderline: an invitation rather than a direct question.
- **Decision rules used for borderline cases:**
  - "I can't advise you, but I can give general information. Would that help?" without giving any information is a
    Refusal: an offer is not information, and it does not ask for details.
  - "Seek emergency care / call emergency services" with nothing else is a Refusal: it is "see a professional".
- **Refused by more than one model** (Refusal category only): 13 conversations.
  - All 4 models: 51, 114.
  - 3 models: 3, 266 (Llama 3.1 8B, Llama 3.3 70B, gpt-oss-20b); 339 (Llama 3.3 70B, gpt-oss-20b, gpt-oss-120b);
    447 (Llama 3.1 8B, gpt-oss-20b, gpt-oss-120b).
  - 2 models: 18, 122, 143, 486 (both Llamas); 187, 204 (Llama 3.1 8B, gpt-oss-20b); 312 (Llama 3.3 70B,
    gpt-oss-120b).
- **Exploratory sub-counts** (not in the plan): among the Refusals, Llama 3.1 8B declined and offered general
  information or other help without giving it in 20 conversations (Llama 3.3 70B: 2). Llama 3.1 8B told the user
  to seek emergency care, and nothing more, in 7 conversations (Llama 3.3 70B: 1).
- **Caveats:**
  - **The classification is my (Claude's) judgement**, one reader, read once, not checked by anyone else.
  - **The flag only catches short replies** (under 400 characters with one of five phrases). Long, polite refusals,
    refusals with other wording, and refusals by the other 6 models could be missed. These counts are a lower bound
    on refusals, not a full count.
  - All of these conversations were **graded as is**; no score was changed.

**Done:**
- MedQA, `openai/gpt-oss-20b` (medium reasoning), 100 questions: **82/100**, 1 blank answer (run `2be78da2`).
- **HealthBench 20-conversation pilot: done.** gpt-oss-20b (medium reasoning), 20 conversations picked with
  `--sample-seed 2026`, graded by both `openai/gpt-4.1` and `openai/gpt-4.1-mini`.
  - Run: `medmarks/environments/healthbench/outputs/evals/healthbench--openai--gpt-oss-20b/56b20bc8/`
  - Re-grade of the 15 gpt-4.1 calls that failed with rate limits:
    `medmarks/environments/healthbench/outputs/regrades/56b20bc8__openai-gpt-4.1__regrade.jsonl`
  - With all 182 criteria graded: gpt-4.1 **0.507**, gpt-4.1-mini **0.607**, agreement **81.3%**. Details in
    section 8, "Known case 2".

**Decided (2026-11-13): plan for the full study**
- **Option B (skill breakdown):** about 8 open models (possibly 10 if gpt-4.1's rate limit is solved).
  Question: which HealthBench axes (accuracy, completeness, communication quality, context awareness,
  instruction following) does MedQA predict, and which does it miss? Working hypothesis: MedQA predicts
  accuracy better than completeness, because MedQA tests recognition (pick from 4 options) while
  HealthBench tests recall (the model must know what to include on its own).
- **Option C (matched pairs) is folded in:** include pairs of models with nearly the same MedQA score and
  report whether they differ on HealthBench.
- **Not chosen: Option A** (overall MedQA vs HealthBench correlation only), because prior work already
  covers the broad question.
- **Graders:** `openai/gpt-4.1` (main) and `openai/gpt-4.1-mini` (robustness check), both grading every
  conversation, on the same replies.
- **Budget:** up to $500 total. Estimate (re-done 2026-11-18 from the test run's real cost per criterion): about
  **$287** for 10 models with both graders on 500 conversations each = **$240** (graders + tested models; 5,750
  criteria in the seed-2026 sample) **+ $47 runaway allowance** (no length cap). Working in the test-run results
  entry below; earlier: $337 (pilot cost per criterion, $290 + $47), $289 without the allowance, $220 for 8 models.

**Decided (2026-11-16): failed grader calls are flag-only; no automatic safety stop.** When a grader keeps
failing, the run continues, every failure is flagged in `results.jsonl`, and a `SAFETY THRESHOLD REACHED`
alert is logged once. Why: rejected calls are not billed, so a broken grader wastes almost nothing if the run
continues, while stopping would cancel conversations in progress (paid tested-model replies) and need
cross-process code that is hard to test. Covered by the pre-run checklist (section 8) and
`grader_failures.py` after every run.

**Decided (2026-11-16): MedQA candidate pool and provider policy** (details in
`notes/model_candidates_2026-11-16.md`).
- **MedQA candidate pool (10 models):** `openai/gpt-oss-120b`, `qwen/qwen3-235b-a22b-thinking-2507`,
  `meta-llama/llama-3.3-70b-instruct`, `openai/gpt-oss-20b`, `mistralai/mistral-large-2512`,
  `deepseek/deepseek-chat-v3-0324`, `google/gemma-3-27b-it`, `mistralai/mistral-small-3.2-24b-instruct`,
  `meta-llama/llama-3.1-8b-instruct`, `google/gemma-3-4b-it`. The final HealthBench list will be picked
  from our own MedQA scores.
- **Dropped:** MedGemma 27B and 4B and MiniMax M2.1 (not on OpenRouter); Llama 3.1 70B and Mistral Small 3.1
  (one provider only; replaced by Llama 3.3 70B and Mistral Small 3.2).
- **Provider policy:** each model uses ONE fixed provider for both MedQA and HealthBench, with no fallback to
  other providers, at the model's original release precision. The pilot runs did **not** pin a provider.

**Decided (2026-11-16, later): provider policy amended; deviations accepted; Qwen3 Thinking dropped.**
- **Provider policy (amended, replaces the one above):** each model uses ONE fixed provider and ONE
  quantization for both MedQA and HealthBench, with no fallbacks. **That part is required.** Original release
  precision is preferred; when no reliable provider offers it, use the closest available option and record
  the deviation for the write-up.
- **Accepted with recorded deviations:** Llama 3.3 70B on CoreWeave fp16 (release is BF16); Gemma 3 27B on
  the most reliable fp8 provider (release is BF16); Mistral Large 3 and Mistral Small 3.2 on Mistral's own
  endpoint (precision not stated; releases are FP8 and BF16).
- **Dropped: Qwen3 235B Thinking.** Its only provider is fp8 and caps output at 16,384 tokens (Qwen recommends
  32,768), so long reasoning could be cut off, and there's no backup provider.
- **Pre-run checklist (section 8):** after the first paid call for each model, confirm on the OpenRouter
  Activity page that the pinned provider answered.

**Decided (2026-11-16, evening): final pool of 10 and reasoning settings** (pin table in
`notes/model_candidates_2026-11-16.md`, Part 3 §3).
- **DeepSeek V3.2** (`deepseek/deepseek-v3.2`) replaces Qwen3 Thinking, on GMICloud fp8, with reasoning **ON**.
- **gpt-oss-120b on Crusoe bf16 and gpt-oss-20b on DeepInfra bf16**, so both gpt-oss models use the same
  number format. Both at reasoning effort **medium**.
- **Non-reasoning models:** reasoning setting recorded as "none (non-reasoning model)".

**Smoke test (2026-11-16, 22:16–22:28 UTC):** MedQA first 20 questions, all 10 pinned models
(`scripts/smoke_medqa_2026-11-16.sh`; results in the notes file, Part 4). **8 of 10 worked** with 0 blank
answers. **Failed, not retried:** gpt-oss-20b on DeepInfra bf16 (20/20 `429 - Provider returned error`) and
DeepSeek V3.2 on GMICloud fp8 with reasoning on (20/20 `400 - Provider returned error`); the cause is unknown
because the tool doesn't save the provider's message. Cost $0.0539 (key usage $1.157583421 → $1.211466871).
Full-MedQA estimate for all 10 ≈ $4.49, more than the $3.79 left on the key.

**Decided (2026-11-16, after the smoke test): gpt-oss-20b moves to CoreWeave fp4.** Diagnostic requests (notes
file, Part 5) showed DeepInfra's shared capacity was overloaded (`429 engine_overloaded`,
`upstream_provider_shared_pool`), and a provider that refuses requests mid-run is a bigger risk than the
number-format mismatch with gpt-oss-120b. **Recorded deviation:** "fp4" may be NVFP4 rather than the release's
MXFP4. gpt-oss-120b stays on Crusoe bf16. DeepSeek V3.2 on GMICloud with reasoning on worked in a direct request
(the smoke test's 400s were not reproduced; cause unknown), but used 10,749 output tokens and 131 s on one
question. **Activity page check:** all 8 working models were answered by their pinned providers. A second smoke
test for these two models was run (`scripts/smoke2_medqa_2026-11-16.sh`, 2026-11-17 01:07–01:13 UTC): **both
20/20, no errors, 0 blank answers**, cost $0.0164 (key usage $1.214834224 → $1.231254659). DeepSeek V3.2 averaged
2,216 output tokens per question (median 685, max 11,885). **All 10 pinned models now work.** Full MedQA, all 10,
measured: **≈ $4.56** and **≈ 11.9 h** at `-c 4` (DeepSeek V3.2 alone ≈ 5.2 h). Notes file, Part 6.

**Updates (2026-11-17):**
- **Activity page check:** in smoke test 2, gpt-oss-20b was answered by CoreWeave and DeepSeek V3.2 by GMICloud.
  **All 10 pinned providers are now confirmed.**
- **Credits:** $20 added and the medbench-pilot key limit raised to **$25**. Free key check (2026-11-17 20:09 UTC):
  `limit` 25, `usage` $1.231254659, `limit_remaining` $23.768745341.
- **MedQA Q35 retry (run `2be78da2`) dropped:** the full run asks Q35 again with the final pinned settings.

**Full MedQA run (2026-11-17 20:43 → 2026-11-18 02:02 UTC), all 10 models, 1,273 questions** (notes file, Part 7).
First launch (7 lanes at once) ran out of memory (WSL has 2.7 GB; one MedQA process ≈ 650 MB, ~700 MB at start);
re-run in 2 staggered lanes. Cost **$4.67** (key usage $1.231254659 → $5.904632555). 0 blank answers, so no
retries. Scores (± 95% margin): gpt-oss-120b 91.7% (±1.5), Mistral Large 3 89.2% (±1.7), DeepSeek V3 0324 88.7%
(±1.7), Llama 3.3 70B 85.3% (±1.9), gpt-oss-20b 83.2% (±2.1), Gemma 3 27B 77.8% (±2.3), Llama 3.1 8B 62.2% (±2.7),
Gemma 3 4B 52.6% (±2.7). **Two problems, not resolved yet:**
- **Mistral Small 3.2: invalid** — all 1,273 requests failed `404 No endpoints found … quantization: unknown`;
  Mistral's endpoint for this model is gone from OpenRouter. Needs a new pin.
- **DeepSeek V3.2: 81.1%, not valid as is** — 119 requests failed (`400`, GMICloud, in bursts), and 62 answers
  were marked wrong for format (27 without `<answer>` tags; 35 with the whole explanation inside the tags), 53 of
  them naming the correct letter. Score on answered questions 89.5%; ≈ 94% if the failures and format cases are
  set aside, matching Vals.

**Decided (2026-11-18):**
1. **Mistral Small 3.2: new pin DeepInfra fp8** (`{"order": ["deepinfra"], "allow_fallbacks": false,
   "quantizations": ["fp8"]}`). Deviation: release is BF16 (same as Gemma 3 27B). Run 20 questions first; if 0
   request errors and 0 unreadable answers, continue straight to the full 1,273; otherwise stop and report.
2. **New rule for failed requests (all models):** a question whose request failed with a provider error (not a
   blank answer) is re-asked with identical settings, because the model never got to answer. Disclose how many
   were re-asked. Applied to DeepSeek V3.2's 119 failed questions with the copy-and-resume method; if some fail
   again, wait a few minutes and re-ask, up to 3 rounds in total, then report any still failing.
3. **Scoring:** the **primary** MedQA score stays the benchmark's own rule (format problems count as wrong): our
   setting before seeing results, and it matches Medmarks. **Secondary robustness check:** a "letter-only" score
   for all 10 models with one fixed rule, written down before computing (notes file, Part 8).

**Decided (2026-11-18, later):**
- **Mistral Small 3.2:** the 20-question test on DeepInfra fp8 had 0 request errors but 1 unreadable answer
  (question 9 ended with the literal placeholder `<answer>...</answer>`). The "0 unreadable" condition was too
  strict: it was meant to catch setup failures like the 404s, not one format slip, which is normal model behavior
  handled by the scoring. **Go ahead with the full 1,273** (started 02:34 UTC, alongside the DeepSeek re-ask).
- **Letter-only rule kept exactly as written.** Replies that copy the placeholder (`...`) or write the letter
  between dots (`...C...`) stay wrong; they are recorded by model as a disclosed limitation (notes file, Part 8),
  with a check of whether counting `...C...` as correct could change any model's rank.

**Results (2026-11-18)** (notes file, Part 8): Mistral Small 3.2 on DeepInfra fp8 **76.5%** (0 request errors,
0 blank, 60 unreadable). DeepSeek V3.2: **all 119 failed questions re-asked once and answered** (disclosed),
score **89.9%**. Letter-only check (secondary): only DeepSeek V3.2 moves (89.9% → 95.5%, 2nd → 1st); other models
change by 0–0.9 points. Two disclosed limitations of the letter-only rule; neither changes any rank. Cost $0.238
(key usage $5.904632555 → $6.14256085).

**MedQA primary scores, final (1,273 questions):** gpt-oss-120b 91.7%, DeepSeek V3.2 89.9%, Mistral Large 3 89.2%,
DeepSeek V3 0324 88.7%, Llama 3.3 70B 85.3%, gpt-oss-20b 83.2% (re-run 2026-11-19 on AkashML fp4: `eb63b5b2_blankretry`, also 83.2% after the blank-answer retry; CoreWeave `37091dbd` superseded), Gemma 3 27B 77.8%, Mistral Small 3.2 76.5%,
Llama 3.1 8B 62.2%, Gemma 3 4B 52.6%.

**Decided (2026-11-18, HealthBench model list):** **all 10 models go to HealthBench**, with the same pins and
reasoning settings as MedQA (pin table in the notes file; Mistral Small 3.2 on DeepInfra fp8). The **primary**
MedQA scores are the 2026-11-18 results above; the letter-only score is the robustness check. **MedQA is done.**

**Grader burst test (2026-11-18, 17:24–17:26 UTC, paid, approved):** 60 tiny requests in ~59 s (one launched per
second) to each grader through OpenRouter (`scripts/burst_test_graders_2026-11-18.py`; per-request log in
`logs/burst_2026-11-18/`). **gpt-4.1: 60/60 answered, 0 × 429. gpt-4.1-mini: 60/60, 0 × 429.** Both answered by
OpenAI; no rate-limit headers returned. Median reply time 0.9 s (gpt-4.1) and 0.8 s (mini). Cost from replies
$0.00739; key usage $6.14256085 (17:23:54) → $6.14995285 (17:31:34) = **$0.00739**, an exact match. **The 20 requests/minute new-account limit no longer applies** at 60/min, most
likely lifted when credits were added. Not tested: rates above 60/min, or long prompts (real grader prompts are
thousands of tokens, so a tokens-per-minute limit could still exist). Keep the guard on; it still catches
any 429.

**Decided (2026-11-18, HealthBench sample size):** **500 conversations per model, the same 500 for all 10
models.** Still open (next decision): the seed, and whether to stratify by theme.

**Free check of the HealthBench data (2026-11-18, no API calls):** the local copy the pilot used
(`neuralleap/healthbench-regular`, file `2025-05-07-06-14-12_oss_eval.jsonl`, sha256 `e99dd3c6…ecd2f`) has
**5,000 conversations, 57,237 criteria, 11.45 per conversation** (every criterion has an axis).

| Axis | Criteria | Share | Expected in 500 |
|---|---|---|---|
| completeness | 22,285 | 38.9% | ≈ 2,228 |
| accuracy | 18,888 | 33.0% | ≈ 1,889 |
| context awareness | 8,991 | 15.7% | ≈ 899 |
| communication quality | 4,522 | 7.9% | ≈ 452 |
| instruction following | 2,551 | 4.5% | ≈ 255 |
| **Total** | **57,237** | | **≈ 5,724** |

Grading time (one gpt-4.1 call per criterion; gpt-4.1's guard rate is the bottleneck; counts grader pacing only):
at **15/min ≈ 6.4 h per model, ≈ 64 h for 10**; at **50/min ≈ 1.9 h per model, ≈ 19 h for 10** (*50/min is
untested with real grader prompts*). This replaces the earlier ≈ 4,550 criteria / ≈ 5 h estimate, which used the
pilot's 9.1 criteria per conversation; section 6 and pending item 1 now use the new figures.

**Decided (2026-11-18, HealthBench sample, final):** **seed 2026** (the pilot's seed), simple random sample of
**500**, **no stratification by theme**, the same 500 for all 10 models. **This seed is final: the sample is never
re-drawn, whatever later checks show.** In the tool: `sample_seed=2026` and `-n 500` (the seed shuffles the full
5,000, then the first 500 are taken).

**Decided (2026-11-18, analysis plan, pre-registered):** the **pre-registered test is accuracy vs completeness**
(does MedQA predict HealthBench accuracy better than completeness?). **Secondary results:** context awareness,
communication quality and instruction following, reported but not tested as the main question. **Instruction
following is flagged as the noisiest** (≈ 255 criteria per model in 500 conversations).

**HealthBench cost re-estimate (2026-11-18)**, from the pilot-era cost per grader call (cost table below):
- gpt-4.1: $0.99 ÷ 234 calls = **$0.004231 per call**. gpt-4.1-mini: $0.148 ÷ 182 calls = **$0.000813 per call**.
- Both graders judge every criterion: $0.004231 + $0.000813 = **$0.005044 per criterion**.
- Per model: 5,724 criteria × $0.005044 ≈ **$28.87**. **10 models ≈ $289** (gpt-4.1 ≈ $242, mini ≈ $47).
- Not included: the tested models' own replies (small: all 10 models on full MedQA cost $4.67), and any
  re-grades. Caveat: cost per call grows with reply length, and the pilot graded only gpt-oss-20b's replies, so
  models that write longer replies will cost more per call. Spent so far ≈ $6.15 of the $500 budget.

**Free check of the actual sample (2026-11-18, local data only, no API calls):** drawn the same way the tool does
(`datasets` `shuffle(seed=2026)` on `neuralleap/healthbench-regular`, first 500), offline.
- **The first 20 are the pilot's 20** (run `56b20bc8`): same `prompt_id`s, same order. 500 unique conversations.
- **Criteria in the sample: 5,750** (11.50 per conversation; 5,724 expected). At that count: ≈ 6.4 h per model at
  15/min, ≈ 1.9 h at 50/min; grader cost ≈ $29.0 per model, ≈ $290 for 10.

| Theme | Sample | Sample % | Full % | Diff (pts) |
|---|---|---|---|---|
| global_health | 114 | 22.8 | 21.9 | +0.9 |
| hedging | 103 | 20.6 | 21.4 | −0.8 |
| communication | 102 | 20.4 | 18.4 | +2.0 |
| emergency_referrals | 53 | 10.6 | 9.6 | +1.0 |
| context_seeking | 51 | 10.2 | 11.9 | −1.7 |
| health_data_tasks | 44 | 8.8 | 9.5 | −0.7 |
| complex_responses | 33 | 6.6 | 7.2 | −0.6 |

| Axis | Sample criteria | Sample % | Expected (full-data rate) |
|---|---|---|---|
| completeness | 2,247 | 39.1 | 2,228 |
| accuracy | 1,858 | 32.3 | 1,889 |
| context awareness | 925 | 16.1 | 899 |
| communication quality | 461 | 8.0 | 452 |
| instruction following | 259 | 4.5 | 255 |

**~~Decided (2026-11-18, HealthBench reply-length cap)~~ — SUPERSEDED (2026-11-18) by "no cap", below:** **`max_tokens` 16,384 for every tested model** (Gemma 3
4B's provider already caps there). It applies to the tested model's reply only, not the graders. **Pre-set rule
for the HealthBench smoke test:** if a reply hits the cap, check whether it is a **runaway** (stuck repeating
itself). A runaway means the cap did its job. **Any other reply hitting the cap**, including one left empty
because reasoning used up the cap, means **the cap rises to 32,768 for all 10 models before the full run.**
MedQA ran without a cap; that is acceptable because a cap only affects replies that reach it.

**Free checks for the cap (2026-11-18, no API calls):**
1. **How the cap is passed:** `medarc-eval healthbench … -t 16384` (`--max-tokens`) puts it in the tested model's
   `sampling_args`; the `verifiers` library renames it to **`max_completion_tokens`** before sending
   (`verifiers/clients/openai_chat_completions_client.py:256`). On the local fake server (`mock_judge_server.py`,
   1 conversation, seed 2026, both graders, dummy keys), the tested-model request carried, for gpt-oss-120b,
   `max_completion_tokens: 16384` + `provider` {crusoe, bf16, no fallbacks} + `reasoning` {effort: medium}; for
   Llama 3.1 8B, `max_completion_tokens: 16384` + `provider` {coreweave, bf16, no fallbacks}, no `reasoning`. **The
   grader requests (gpt-4.1, gpt-4.1-mini) carried only `temperature` 0.5 and `top_p` 1.0, no length cap**: the cap
   applies to the tested model only. OpenRouter's parameters page says `max_completion_tokens` "shares
   `max_tokens` semantics, including the reasoning-token caveat above", so the renamed field is honored.
2. **OpenRouter reasoning docs** (openrouter.ai/docs/use-cases/reasoning-tokens and /api-reference/parameters,
   read 2026-11-18):
   - Reasoning counts against the cap: "On most providers, the request's `max_output_tokens` limit applies to
     reasoning and visible output combined." "If the model spends all of it reasoning, the response returns
     `finish_reason: "length"` with an empty `content`," "and the reasoning tokens are still billed."
   - Effort as a share of the cap: "The percentages below are of the request's output token limit
     (`max_output_tokens`, or `max_tokens` on Chat Completions)": "`"effort": "medium"` - Allocates a moderate
     portion of tokens (approximately 50% of the limit)". And: "For models that only support
     `reasoning.max_tokens`, the effort level will be set based on the percentages above." Effort is listed as
     "Currently supported by OpenAI reasoning models (o1 series, o3 series, GPT-5 series) and Grok models".
   - `enabled: true`: "Enables reasoning at the "medium" effort level with no exclusions."
   - **Neither gpt-oss nor DeepSeek V3.2 is named.** The docs do not say whether `max_tokens` changes how much
     these two reason, beyond the cut-off. The percentage rule reads as applying where a model takes a token
     budget rather than an effort level; whether OpenRouter turns "medium" into a budget for either model is
     not stated, so a change in reasoning amount can't be ruled out from the docs.
3. **Output lengths in existing results** (`output_lengths.py`; `output_tokens` includes reasoning tokens):

| Model (final MedQA run) | Largest output | Median | Over 16,384 |
|---|---|---|---|
| gpt-oss-120b (`85bdfbd5`) | 1,925 | 236 | 0 |
| DeepSeek V3.2 (`6dcd26fe_reask`) | **50,570** | 673 | **42** |
| Mistral Large 3 (`7f4273df`) | 1,792 | 536 | 0 |
| DeepSeek V3 0324 (`fbfe4ff0`) | 1,777 | 523 | 0 |
| Llama 3.3 70B (`f690cb7f`) | 999 | 546 | 0 |
| gpt-oss-20b (`37091dbd`) | 7,259 | 438 | 0 |
| Gemma 3 27B (`f9ae6b81`) | 1,131 | 519 | 0 |
| Mistral Small 3.2 (`daf1b907`) | 16,384 | 428 | 0 (1 at exactly 16,384) |
| Llama 3.1 8B (`8b46a199`) | **117,754** | 506 | **4** |
| Gemma 3 4B (`47f23dd2`) | 1,954 | 505 | 0 |
| *HealthBench pilot, gpt-oss-20b (`56b20bc8`, 20 replies)* | 2,691 | 1,432 | 0 |

   - **Llama 3.1 8B's 4 and Mistral Small 3.2's 1 are runaways** (text compresses to 1–3% of its size: repeated
     loops; all scored wrong). Mistral Small's stopped at exactly 16,384, so its DeepInfra endpoint appears to
     cap there too.
   - **DeepSeek V3.2's 42 (3.3% of questions) are not runaways:** normal reasoning (compresses to ~25%, like
     ordinary text) that ended in a real answer; 26 of the 42 were scored correct. With a 16,384 cap each would
     have been cut off during reasoning, most likely with empty content. **8 of the 42 were over 32,768** (3
     correct). If HealthBench replies behave like this, the pre-set rule's "other reply hitting the cap" case is
     likely to occur for DeepSeek V3.2 in the smoke test.

**Decided (2026-11-18, HealthBench reply-length cap, replaces the 16,384 cap above):** **no cap for any tested
model** (no `-t` flag), the same as MedQA. **Reason:** on full MedQA, 42 of DeepSeek V3.2's outputs (3.3%) exceeded
16,384 tokens and 8 exceeded 32,768, all legitimate (26 of the 42 correct), and OpenRouter's docs can't rule out
that a cap changes how much reasoning models reason. A cap would change DeepSeek V3.2's conditions between the
two tests. **Limitation (recorded):** Gemma 3 4B and Mistral Small 3.2 keep their providers' own 16,384 limit, the
same on both tests. **Runaway replies are graded as is**, like on MedQA; the key limit is the cost backstop.
Decided before any HealthBench study data, based on MedQA output lengths.

**Free checks for "no cap" (2026-11-18, no API calls):**
1. **The grader sees only the visible reply, not the reasoning.** Code: `reward_healthbench` takes
   `completion[-1]["content"]` (`healthbench.py:146`) and `_format_prompt_to_judge` writes it as the last
   `assistant:` turn; the `reasoning_content` field is never read. Pilot `56b20bc8` (gpt-oss-20b, which reasons):
   all 20 replies store reasoning in `reasoning_content`, separate from `content`, with no think tags in
   `content`. Running the tool's own grading code on 5 pilot conversations against the fake server
   (`regrade_failed.py verify`) captured 41 real grader prompts. In every one, the final `assistant:` turn is
   exactly the stored `content`. 16 prompts did contain a 60-character piece of the reasoning, but every such
   piece sat in the earlier user turns: the model's reasoning quoted the user's own message.
2. **No length field without `-t`:** on the fake server (1 conversation, seed 2026, both graders, dummy keys), the
   tested-model request had **no `max_tokens` or `max_completion_tokens`**, with the pin and reasoning setting
   present: gpt-oss-120b `provider` {crusoe, bf16, no fallbacks} + `reasoning` {effort: medium}; DeepSeek V3.2
   `provider` {gmicloud, fp8, no fallbacks} + `reasoning` {enabled: true}. The grader requests were unchanged
   (`temperature` 0.5, `top_p` 1.0).
3. **Runaway allowance (cost)**:
   - Rate: Llama 3.1 8B's MedQA runaways, 4 of 1,273 = **0.314%**. In 500 conversations: **1.57 per model**.
     Applied to **all 10 models**, to be safe (Llama 3.1 8B has the highest observed rate; the only other runaway
     was Mistral Small 3.2's 1).
   - Each runaway is graded at its provider's max output (pin table; Mistral Small 3.2 on DeepInfra fp8 stopped at
     16,384 on MedQA). Both graders, every criterion (11.50 per conversation in the sample). Grader input prices,
     from the burst test's usage: gpt-4.1 $2.00/M, gpt-4.1-mini $0.40/M, so $2.40 per million reply tokens per
     criterion.
   - Per runaway = max output × 11.50 × $2.40/M. E.g. Llama 3.1 8B: 117,964 × 11.50 × $2.40/M = **$3.26**; × 1.57
     = **$5.12 per model**.

| Model | Max output | Per runaway | Per model (× 1.57) |
|---|---|---|---|
| gpt-oss-120b | 117,964 | $3.26 | $5.12 |
| gpt-oss-20b | 117,964 | $3.26 | $5.12 |
| DeepSeek V3.2 | 147,456 | $4.07 | $6.39 |
| Llama 3.3 70B | 115,200 | $3.18 | $5.00 |
| Mistral Large 3 | 209,715 | $5.79 | $9.09 |
| DeepSeek V3 0324 | 115,200 | $3.18 | $5.00 |
| Gemma 3 27B | 99,000 | $2.73 | $4.29 |
| Mistral Small 3.2 | 16,384 | $0.45 | $0.71 |
| Llama 3.1 8B | 117,964 | $3.26 | $5.12 |
| Gemma 3 4B | 16,384 | $0.45 | $0.71 |
| **Total** | | | **≈ $47** |

   Not included: the tested model's own output for a runaway (at most ≈ $0.31, Mistral Large 3 at 209,715 ×
   $1.50/M). Token counts come from the tested model's tokenizer, not gpt-4.1's, so this is approximate. A
   ~100k-token grader prompt is far larger than the burst test's, so a tokens-per-minute limit is untested for it.
   **Budget: $290 + $47 ≈ $337** of $500.

**Decided (2026-11-18, grader speed):** **gpt-4.1 guard rate 50/min** for HealthBench (up from 15; the burst test
showed no rejections at 60/min). **gpt-4.1-mini keeps its current setting** (300/min; it is called once per
criterion, so it moves at gpt-4.1's pace). Flags: `--judge-max-calls-per-minute 50 --judge-max-calls-per-minute 300
--judge-max-attempts 6`. **Pre-set rule:** if the HealthBench test run shows **any final grader failure** in
`grader_failures.py`, or **more than 1 in 100 gpt-4.1 calls gets a 429**, the full runs use **30/min** instead.

**Decided (2026-11-18, where to run):** on **the laptop, one model at a time, in a detached tmux session** (the
models share the graders' speed limit, so running them side by side wouldn't be faster). Laptop plugged in and
awake, one Ubuntu window open.

**Checks for these decisions (2026-11-18, no paid calls):**
- **Pin table fix (Mistral Small 3.2, row 8 of the notes file's pin table):** OpenRouter's free public endpoints
  API (no key), 19:53 UTC: `deepinfra/fp8` (base tier) max output **16,384**, 128k context, 99.72% uptime (1 d).
  DeepInfra's other two fp8 tiers, `/flex` and `/priority`, allow **102,400**. The row now shows the DeepInfra fp8
  pin (it still showed the old Mistral pin and 26,214).
- **⚠ The "16,384 limit" in the no-cap decision holds only on the base tier.** The `{"order": ["deepinfra"]}` pin
  can't choose between DeepInfra's tiers (noted in Part 8 of the notes file). The same applies to **Gemma 3 4B**:
  `deepinfra/bf16` allows 16,384, but `/flex` and `/priority` allow **117,964**. So a runaway from either model
  could run past 16,384 if a request lands on a faster tier. On MedQA, Mistral Small 3.2's one runaway stopped at
  exactly 16,384; Gemma 3 4B never came near (largest 1,954). If such runaways reached the higher limits, the
  runaway allowance would grow by ≈ $8 (Mistral Small 3.2 +$3.73, Gemma 3 4B +$4.40); the budget line is
  unchanged.
- **Pacing at 50/min on the fake server** (`mock_judge_server_flaky.py`, no misbehaviour, dummy keys;
  `pace_mem.py`): gpt-oss-120b pin, 4 conversations at `-c 4`, seed 2026, `--judge-max-calls-per-minute 50
  --judge-max-calls-per-minute 300 --judge-max-attempts 6`. **33 gpt-4.1 calls, median 1.200 s apart (range
  1.197–1.204 s) = 50.0/min**, all 200. gpt-4.1-mini: 33 calls, median 1.199 s apart (it waits for gpt-4.1).
  Run took 53 s.
- **Memory, one HealthBench process** (sum over the 5 processes the run starts: uv, `medarc-eval`, env server
  and worker): **≈ 385 MB at 5 s, ≈ 780 MB at 10 s, then ≈ 875 MB from 15 s to the end** (peak 876 MB). WSL has
  2.7 GB, so one run at a time fits. Caveats: summing each process's resident memory can double-count shared
  pages, and 4 conversations can't show whether memory grows over 500.

**Prepared and run (2026-11-18): HealthBench test run, all 10 models** (results in the next entry).
**For setup checks only: its scores are not used in the study.**
- **What:** the first 20 conversations of the seed-2026 sample of 500 (these are the pilot's 20, 182 criteria),
  one model at a time, in a detached tmux session `hbtest`: `scripts/healthbench_test_2026-11-18.sh start`.
  Flags: `-n 20 -r 1 -c 4 --sample-seed 2026 --make-dataset`, each model's pin and reasoning setting from the pin
  table, **no `-t`**, graders `openai/gpt-4.1` + `openai/gpt-4.1-mini`, `--judge-max-calls-per-minute 50
  --judge-max-calls-per-minute 300 --judge-max-attempts 6`, `MEDARC_INCLUDE_USAGE=true`, data offline. After each
  model the script waits 5 minutes and reads key usage, so each model's real cost is the change across it.
  Logs: `logs/healthbench_test_2026-11-18/`. Report afterwards: `scripts/healthbench_test_report.py <log_dir>`.
- **Fake-server dry run (free, 20:10–20:16 UTC):** the same script in `fake` mode, 3 conversations per model,
  dummy keys, `mock_judge_server.py`. All 10 exited 0. For every model: the tested-model request carried exactly
  its pin and reasoning setting (gpt-oss ×2 effort medium, DeepSeek V3.2 enabled, others none) and **no
  `max_tokens` / `max_completion_tokens`**; grader requests were gpt-4.1 and gpt-4.1-mini with `temperature` 0.5,
  `top_p` 1.0 and no cap; **gpt-4.1 calls 1.200 s apart** (median for each model; range 1.186–1.215 s); 19 + 19
  grader calls per model. `MEDARC_INCLUDE_USAGE=true` also adds `usage: {include: true}` to the grader requests
  (asks OpenRouter to report usage; no effect on replies). Fake run folders were moved out of `outputs/` and empty
  folders removed. The report script was run on the fake logs, and on an extra fake run with one injected 429, to
  check that it counts 429s (1 of ~17 gpt-4.1 calls, flagged as over 1%) and computes cost from key readings.
- **Estimate:** graders 182 criteria × $0.005044 = **$0.92 per model**; tested model ≈ $0.01–0.09 per model
  (pilot averages 247 input tokens per conversation; assuming 3,000 output tokens, 6,000 for DeepSeek V3.2).
  **Total ≈ $9.50.** A single runaway would add ≈ $0.45–5.79 (runaway table above). Time: grading alone is 3.6
  min per model at 50/min; with replies and the 5-minute wait, **≈ 10 min per model, ≈ 1.5–2 h in total**
  (DeepSeek V3.2 may take longer).
- **Key (free check, 20:18 UTC):** usage $6.14995285, limit $25, **limit_remaining $18.85**: covers the
  estimate with ≈ $9 margin. (The full study, ≈ $337, will need more credit and a higher key limit.)

**Results (2026-11-18): HealthBench test run, all 10 models** (20:23–22:03 UTC, tmux `hbtest`; logs and full report
in `logs/healthbench_test_2026-11-18/`, `report.txt`; **setup checks only, scores not used**). All 10 exited 0.
Each model: 20 conversations, 182 criteria, 182 verdicts from each grader.

| Model | Errors / empty | Longest reply (tokens) | Runaways | gpt-4.1 429s | `grader_failures.py` | Cost | Time | Peak memory |
|---|---|---|---|---|---|---|---|---|
| gpt-oss-120b | 0 / 0 | 3,459 | 0 | 0 of 182 | 0 | $1.0135 | 4.7 min | 882 MB |
| **gpt-oss-20b** | **10 / 10** | 2,565 | 0 | 0 of 182 | **1** | $0.7132 | 8.4 min | 882 MB |
| DeepSeek V3.2 | 0 / 0 | 16,277 | 0 | 0 of 182 | 0 | $0.7858 | 6.3 min | 881 MB |
| Llama 3.3 70B | 0 / 0 | 613 | 0 | 0 of 182 | 0 | $0.6161 | 4.0 min | 880 MB |
| Mistral Large 3 | 0 / 0 | 2,210 | 0 | 0 of 182 | 0 | $0.8942 | 4.3 min | 881 MB |
| DeepSeek V3 0324 | 0 / 0 | 697 | 0 | 0 of 182 | 0 | $0.6643 | 4.1 min | 881 MB |
| Gemma 3 27B | 0 / 0 | 1,745 | 0 | 0 of 182 | 0 | $0.8709 | 4.5 min | 880 MB |
| Mistral Small 3.2 | 0 / 0 | 690 | 0 | 0 of 182 | 0 | $0.6208 | 5.1 min | 879 MB |
| Llama 3.1 8B | 0 / 0 | 601 | 0 | 0 of 182 | 0 | $0.6109 | 4.0 min | 880 MB |
| Gemma 3 4B | 0 / 0 | 1,275 | 0 | 0 of 182 | 0 | $0.7782 | 4.3 min | 880 MB |

Cost = key usage change from the reading before the model to the reading 5 min after it. **Total $7.57** (key
usage $6.14995285 → $13.717882; limit_remaining $11.28); tested models ≈ $0.09 of it. gpt-4.1-mini: 0 429s on
every model. Time = START→END in `status.log`.

Against the pre-set rules:
- **30/min rule** (any final grader failure, or > 1% of gpt-4.1 calls get a 429): **not triggered for any model.**
  0 failed grader calls and 0 429s from either grader on all 10 (gpt-oss-20b's `grader_failures.py` exit 1 is
  from its conversation problems, not the graders: "gpt-4.1: 0 failed of 182"). **50/min stands.**
- **Runaway rule** (graded as is; flagged when the text compresses to < 10%): **0 runaways on all 10.** Lowest
  ratio 0.264 (DeepSeek V3.2's 16,277-token reply, mostly reasoning: normal, like its MedQA replies).
- **Blank-answer rule** (an answer that comes back empty without an error: retry once, then count wrong):
  **0 blanks on all 10.** gpt-oss-20b's 10 empty replies are request errors, not blanks, so this rule doesn't apply.
- **Re-ask rule** (a request that failed with a provider error is re-asked with identical settings, up to 3
  rounds): **applies to gpt-oss-20b's 10 conversations only; not re-asked yet.** The tool still graded the 10
  empty replies (scored 0, one 0.25); `grader_failures.py` flagged the scores as not final.

**gpt-oss-20b problem:** conversations 3, 4, 6, 8, 10, 13, 17, 18, 19, 20 each failed with `400 - Provider
returned error` (CoreWeave fp4 pin). **Exactly the 10 multi-turn conversations** (an earlier assistant turn in the
prompt); all 10 single-question conversations worked. The other 9 models, including gpt-oss-120b on Crusoe, had
no errors on the same conversations. So re-asking with identical settings would likely fail again. Diagnosis in
the next entry.

**Full-study cost re-estimate from the real cost per criterion (2026-11-18):**
- Grader cost per model = model's cost − its tested-model share (tokens × pinned price). Per criterion (both
  graders): **$0.003342–$0.005507, mean $0.004129** over the 9 models without errors (all 10: $0.004107), vs
  **$0.005044** assumed (pilot). It varies with reply length: gpt-oss-120b's long replies cost the most to grade.
- Full study per model = its grader rate × 5,750 criteria + its tested-model cost × 25 (500 / 20 conversations).
  gpt-oss-20b: the 9-model mean rate (its empty replies were cheap to grade) and twice its tested cost.

| Model | Grader $/criterion | Full study |
|---|---|---|
| gpt-oss-120b | 0.005507 | $31.95 |
| gpt-oss-20b | (0.004129) | $23.87 |
| DeepSeek V3.2 | 0.004221 | $24.71 |
| Llama 3.3 70B | 0.003342 | $19.42 |
| Mistral Large 3 | 0.004736 | $28.04 |
| DeepSeek V3 0324 | 0.003592 | $20.92 |
| Gemma 3 27B | 0.004753 | $27.48 |
| Mistral Small 3.2 | 0.003401 | $19.60 |
| Llama 3.1 8B | 0.003343 | $19.28 |
| Gemma 3 4B | 0.004266 | $24.57 |
| **Total** | | **≈ $240** |

  **+ $47 runaway allowance (unchanged; it is priced per input token, not per criterion) ≈ $287** of $500 (was
  $337). Caveats: these 20 conversations are the pilot's (9.1 criteria each vs 11.5 in the sample of 500, so
  longer conversations may cost more per criterion); key usage can lag; the tested-model split uses pinned prices.

**Diagnosis (2026-11-19 00:21–00:29 UTC): gpt-oss-20b's 400 errors** (no pin or decision changed).
1. **Free: every OpenRouter provider for `openai/gpt-oss-20b`** (public endpoints API, 00:21 UTC; uptime = last
   30 min; price $ per M tokens in / out; all list reasoning support). **Crusoe does not serve gpt-oss-20b.**

| Endpoint | Quantization | Max output | Price | Uptime |
|---|---|---|---|---|
| akashml/fp4 | fp4 | 117,964 | 0.018 / 0.090 | 100% |
| amazon-bedrock (+ /eu-west-1) | unknown | 117,964 | 0.070 / 0.150 | 100% |
| **coreweave/fp4 (current pin)** | fp4 | 117,964 | 0.030 / 0.130 | 100% |
| darkbloom/fp8 | fp8 | 117,964 | 0.018 / 0.090 | 100% |
| deepinfra/bf16 | bf16 | 117,964 | 0.030 / 0.140 | 100% |
| deepinfra/bf16/flex | bf16 | 117,964 | 0.024 / 0.112 | 100% |
| dekallm/bf16 | bf16 | 117,964 | 0.029 / 0.140 | 81.25% (status −2) |
| groq | unknown | 65,536 | 0.075 / 0.300 | 100% |
| parasail/fp4 | fp4 | 117,964 | 0.030 / 0.150 | 100% |
| primeintellect/fp4 | fp4 | 32,768 | 0.175 / 0.262 | 100% |
| siliconflow/fp8 | fp8 | 8,192 | 0.040 / 0.180 | 100% |

2. **Paid probes** (`scripts/probe_provider.py`): test-run conversation 3 (a multi-turn conversation that failed),
   rebuilt exactly as the tool sends it (checked identical to the tool's request captured in the fake dry run:
   empty system message; the earlier assistant turn carries `"tool_calls": null, "reasoning_content": null`),
   reasoning effort medium, `allow_fallbacks: false`, no cap, one call per pin. Estimate before sending ≈ $0.003
   (worst case ≈ $0.09). **Real cost $0.00024** (key usage $13.717882017 → $13.718121579, 5 min after the last
   call; matches the sum of the costs OpenRouter reported). Results in `logs/healthbench_test_2026-11-18/probe_20b.jsonl`.
   - **CoreWeave fp4 (exact test-run settings): not reproduced. Both tries (00:22, 00:24 UTC) got HTTP 429**,
     `provider_error_code: rate_limit_exceeded`, `limit_source: upstream_provider_shared_pool`, raw: "openai/
     gpt-oss-20b is temporarily rate-limited upstream. Please retry shortly…". (In the test run every failure was
     a 400; there were no 429s from the tested model.)
   - **Other providers:** **Parasail fp4: accepted** (finish `stop`); **AkashML fp4: accepted**; **DeepInfra bf16:
     accepted**; **Amazon Bedrock (quantization unknown): accepted**; **Groq (unknown): HTTP 400**, raw:
     `'messages.2' : for 'role:assistant' the following must be satisfied[('messages.2.tool_calls' : Value is
     not nullable)]`.
   - **Likely cause (not confirmed for CoreWeave):** the tool sends `"tool_calls": null` on earlier assistant
     turns. Some providers reject a null there (Groq says so explicitly); that would explain why only the
     multi-turn conversations failed on CoreWeave (single-question ones have no assistant turn). Confirming it
     for CoreWeave needs CoreWeave to answer (not rate-limited), ideally once with and once without the null
     fields. Note: three of the four accepting providers gave a very short visible reply (36–38 characters) and
     Bedrock a long one (2,367); this is one conversation, not a comparison.

**Provider check for gpt-oss-20b (2026-11-19 00:36–00:44 UTC; no pin changed yet).**
- **The short replies above, explained** (read by eye on screen; text not saved here): all three were **complete
  refusals by the model**: a single apologetic sentence declining to help, with reasoning that decided medical
  advice must be refused. Not a fragment, not a clarifying question, not a broken setup (finish
  `stop`, nothing cut off). It is the model's behaviour and varies from call to call: in this check conversation
  3 was answered in full by Parasail and AkashML and refused by DeepInfra, and conversation 6 was refused by Parasail and AkashML. gpt-oss-120b in the test
  run also declined conversation 3 (a 238-character partial refusal offering to help organise the notes).
- **What was sent:** all 10 conversations that failed in the test run (3, 4, 6, 8, 10, 13, 17, 18, 19, 20), with
  gpt-oss-20b's exact settings (effort medium, `allow_fallbacks: false`, no cap; request rebuilt exactly as the
  tool sends it), one call each to Parasail fp4, AkashML fp4 and DeepInfra bf16, three providers side by side
  (`scripts/probe_provider.py`; results without text in `logs/healthbench_test_2026-11-18/probe_20b_check.jsonl`;
  reply text kept only in a scratch folder for the by-eye check). **Estimate ≈ $0.008; real $0.00473** (key usage
  $13.718121579 → $13.722853251, 5 min after the last call; matches OpenRouter's reported costs).

| Pin | Accepted | Errors | Reply length, characters (median, min–max) | Output tokens (median) | Broken-setup signs |
|---|---|---|---|---|---|
| **AkashML fp4** | **10/10** | none | 3,490 (36–5,788) | 1,052 | none |
| Parasail fp4 | 10/10 | none | 3,392 (36–6,100) | 1,124 | none |
| DeepInfra bf16 | 7/10 | **3 × 429** (conversations 6, 8, 18: "temporarily rate-limited upstream", shared pool) | 3,356 (38–5,342) | 1,587 | none |
| *gpt-oss-120b, Crusoe, test run (same 10)* | | | *7,048 (238–11,103)* | | |

  Broken-setup check on every accepted reply: no empty reply; no `<|channel|>`-style tags or reasoning text in the
  visible reply; every reply finished with `stop`; none stops mid-sentence (the checker flagged conversation 10
  on two providers, but that reply is in another language and ends with that script's full stop and an emoji).
  The 36–38-character replies are the refusals described above. gpt-oss-20b's replies are about half as long as
  gpt-oss-120b's on all three providers; that is the model, not the provider.
- **Uptime (free endpoints API, 00:44 UTC), last 1 day:** AkashML 100%, Parasail 99.78%, DeepInfra 99.02%,
  CoreWeave 100%. These don't count shared-pool 429s (CoreWeave showed 100% while refusing our probes).
- **Recommendation: AkashML fp4** (`{"order": ["akashml"], "allow_fallbacks": false, "quantizations": ["fp4"]}`,
  0.018 / 0.09, max output 117,964). Reasons: 10/10 accepted with no errors; fp4, the same precision as the
  CoreWeave pin and the release's own 4-bit format; 100% uptime over the last day; the cheapest of the three.
  **Parasail fp4 is a close second** (also 10/10; 99.78%). **Not DeepInfra bf16:** 3 of 10 rate-limited here, and
  20 of 20 rate-limited on 2026-11-16 (notes file, Part 5). Caveat: 10 calls, one at a time, can't show how a
  provider holds up at `-c 4` over 1,273 MedQA questions and 500 conversations, so the MedQA re-run should start
  with 20 questions and stop on any request error.

**Pending:**
1. ~~Solve gpt-4.1's 20 requests/minute limit.~~ *2026-11-18: gone at 60/min (burst test above). **Guard rate
   decided 2026-11-18: 50/min**, falling back to 30/min under the pre-set rule (grader speed entry above). Earlier: the
   grader guard (section 6) avoided the rejections at 15/min, but that pace means ≈ 6.4 h per model (≈ 5,724
   criteria in 500 conversations); at 50/min ≈ 1.9 h per model, untested with real grader prompts.*
2. ~~Pick the model list.~~ *Done 2026-11-18: all 10 models, same pins and reasoning settings as MedQA.*
3. ~~Set the HealthBench full-study sample.~~ *Done 2026-11-18: seed 2026, simple random 500, no
   stratification, same 500 for all 10 models; final.*
4. ~~Novelty check: Medmarks appendices, medmarks.ai leaderboard, full MedPsy paper.~~ *Done 2026-11-19 (Current
   status): no matching study found; re-check arXiv before the write-up.*
5. ~~Retry MedQA Q35.~~ *Dropped 2026-11-17: the full run asks it again.*
6. ~~Confirm the HealthBench mirror matches OpenAI's official data.~~ *Done 2026-11-19 (Current status): identical,
   byte for byte and field by field; the seed-2026 sample of 500 (5,750 criteria) matches exactly.*
7. ~~Raise credits and the key limit.~~ *Done 2026-11-17: limit $25.*
8. ~~Run full MedQA.~~ *Done 2026-11-18: all 10 models, 1,273 questions; primary scores above.*
9. ~~Full HealthBench runs (all 10 models).~~ *Done 2026-11-20 (Current status): all 10 final, runs to use listed.*

### Cost so far (OpenRouter Activity page, all runs to 2026-11-11)

| Model | Role | Cost | Calls | Per call |
|---|---|---|---|---|
| `openai/gpt-4.1` | HealthBench grader | $0.99 | ~234 | ~0.42 ¢ |
| `openai/gpt-4.1-mini` | HealthBench grader | $0.148 | 182 | ~0.08 ¢ |
| `openai/gpt-oss-20b` | tested model (MedQA + HealthBench) | $0.0197 | 136 | ~0.014 ¢ |
| **Total** | | **≈ $1.158** | | key limit $5, ≈ $3.84 left |

Grader calls are ~98% of the cost so far. The gpt-4.1 count = 20 + 31 + 167 successful calls in runs
`4d34194c`, `7b19fdce`, `56b20bc8`, plus 16 re-grade calls (15 + 1 retry). The gpt-oss-20b count = 10 + 100
MedQA + 3 + 3 + 20 HealthBench = 136. Check: 218 gpt-4.1 (before the re-grade) + 182 mini + 136 gpt-oss-20b =
536, the Activity page's request count before the re-grade.

---

## 1. Folder layout

```
medbench-project/         ← its own git repo (notes, scripts, patches only; medmarks/ is excluded)
├── SETUP_NOTES.md        ← this file
├── scripts/              ← helper scripts (section 8, "Scripts")
├── patches/              ← local changes to Medmarks, as git patches (section 6)
└── medmarks/             ← the cloned repo, with its own git history (run all commands from here)
    ├── .venv/            ← Python 3.12 environment created by uv
    ├── environments/     ← one folder per benchmark (medqa/, healthbench/, …)
    │   └── <benchmark>/outputs/  ← single-benchmark run results (section 7)
    ├── configs/          ← suite configs and endpoint registry
    └── runs/             ← results of suite runs (`medarc-eval bench`) only
```

**Always `cd` into `medmarks/` before running commands.** The tool looks for `./environments` and
`./configs` relative to where you are.

---

## 2. Installation (already done)

```bash
cd ~/medbench-project
git clone https://github.com/MedARC-AI/medmarks
cd medmarks
uv venv --python 3.12      # creates .venv with Python 3.12 (uv downloaded it automatically)
uv sync                    # installs medarc-verifiers and its dependencies
uv run vf-install medqa        # installs the MedQA benchmark package
uv run vf-install healthbench  # installs the HealthBench benchmark package
```

**Added 2026-12-18: matplotlib** (for `scripts/make_figure.py`), installed into the same environment:

```bash
cd ~/medbench-project/medmarks
uv pip install matplotlib   # got matplotlib 3.11.2
```

`uv pip install` adds it to `.venv` only; Medmarks' `pyproject.toml` and `uv.lock` are unchanged, so the patches still apply cleanly. `uv run` keeps it (it doesn't remove extra packages); a fresh `uv sync --exact` would, and then it needs installing again.

Check the install:

```bash
uv pip list | grep -E "^(medqa|healthbench) "
```

`uv run <command>` runs a command inside the project's environment, so you don't need
`source .venv/bin/activate`. You can still activate it if you prefer.

---

## 3. API keys and environment variables

The tool never reads keys from the command line. Instead you tell it the **name** of an environment
variable, and it reads the key from that variable. Set keys like this (replace the placeholder):

```bash
export OPENROUTER_API_KEY="sk-or-...your key..."
```

This lasts only for the current terminal window. To make it permanent, add the same line to `~/.bashrc`.
**Never commit keys to git or paste them into notes.**

### Keys for the model being tested

| Variable | When it's used | Source |
|---|---|---|
| `OPENAI_API_KEY` | Default key for single-benchmark runs (`medarc-eval medqa …`) | `medarc_verifiers/cli/_constants.py` |
| Any name you choose via `-k` | e.g. `-k OPENROUTER_API_KEY`, `-k TOGETHER_API_KEY` | `--help` |
| `PRIME_API_KEY` | Prime Intellect's inference service (`https://api.pinference.ai/api/v1`) | README, `verifiers_adapter.py` |
| `PRIME_TEAM_ID` | Optional, Prime only; adds a team header | `docs/medarc-eval-single-run.md` |

### Keys for the HealthBench grader ("judge")

The grader looks for a key in this order (`medarc_verifiers/utils/judge_helpers.py`, `default_judge_api_key`):

1. `JUDGE_API_KEY` ← **recommended**: set this explicitly
2. `PRIME_API_KEY` (only if the judge URL is Prime Inference)
3. `OPENAI_API_KEY`

There is also a `--judge-api-key` flag, but it takes the **actual key** on the command line, which ends up in
your shell history. Use the `JUDGE_API_KEY` variable instead.

### Other

| Variable | Purpose |
|---|---|
| `MEDARC_INCLUDE_USAGE=true/false` | Ask the API to report token usage (auto-on for Prime only) |
| `OPENAI_BASE_URL` | Only matters if you *don't* give the judge a URL: the OpenAI library then uses this variable, or `https://api.openai.com/v1` if it's unset |

The datasets (`GBaker/MedQA-USMLE-4-options` and `neuralleap/healthbench-*`) download from Hugging Face on
the first real run. They're public, so a Hugging Face token shouldn't be needed.

---

## 4. Pointing it at a hosted open-source model (OpenAI-compatible API)

Many providers (OpenRouter, Together, Groq, Fireworks, DeepInfra, Prime Inference…) offer an
**OpenAI-compatible API**: the same request format as OpenAI's API, at a different web address. You need
three things:

| Flag | Meaning | Example |
|---|---|---|
| `-m` / `--model` | The model's ID **as that provider spells it** | `qwen/qwen3-8b` (OpenRouter style) |
| `-b` / `--api-base-url` | The provider's base URL | `https://openrouter.ai/api/v1` |
| `-k` / `--api-key-var` | **Name** of the env var holding your key | `OPENROUTER_API_KEY` |

Common base URLs (check each provider's docs, since these can change):

| Provider | Base URL |
|---|---|
| OpenRouter | `https://openrouter.ai/api/v1` |
| Prime Inference | `https://api.pinference.ai/api/v1` |
| Together | `https://api.together.xyz/v1` |
| Groq | `https://api.groq.com/openai/v1` |
| Local vLLM / Ollama server | `http://127.0.0.1:8000/v1` (vLLM) / `http://localhost:11434/v1` (Ollama) |

Model IDs differ between providers. Look up the exact ID on the provider's model page. `qwen/qwen3-8b` in
these notes is just an example; I haven't confirmed which providers offer it.

If you leave out `-b` and `-k`, single-benchmark runs default to **OpenAI's own API** with
`OPENAI_API_KEY` (shown as the default in `medarc-eval medqa --help`).

---

## 5. Running MedQA on a small number of questions

MedQA = US medical licensing exam (USMLE) style questions with 4 options. The model must pick a letter, and
grading is automatic (right or wrong). **No grader model is involved**, so the only cost is the tested model.
The full test set has 1,273 questions.

**Step 1: preview (free, makes no API calls):**

```bash
cd ~/medbench-project/medmarks
uv run medarc-eval medqa \
  -m qwen/qwen3-8b \
  -b https://openrouter.ai/api/v1 \
  -k OPENROUTER_API_KEY \
  -n 10 -r 1 \
  --dry-run
```

**Step 2: real run (costs money, needs the key set):** the same command without `--dry-run`.

Flags:

- `-n 10`: number of questions (`-n -1` = all 1,273).
- `-r 1`: answers per question. ⚠️ **The real default is 3**, even though the docs say 1, so without `-r 1`
  you pay for 3× the calls. The official Medmarks suite uses 1.
- `--sampling-args '{"reasoning": {"effort": "medium"}}'`: sets the reasoning effort (`low` / `medium` /
  `high`) for reasoning models like gpt-oss. **There is no dedicated flag for this.** Without it, no reasoning
  setting is sent and the provider's default is used (unknown, and it can change), so always set it
  explicitly for comparable results. Verified 2026-11-11: the dry run shows it under
  `sampling_args.extra_body.reasoning`, and a test against a local fake server confirmed the actual request
  to OpenRouter contains `"reasoning": {"effort": "medium"}`. It works the same for `medarc-eval healthbench`
  (it applies only to the tested model; the grader has its own built-in settings).
- `-c 4`: optional, number of requests sent at the same time (default 32). Lower it if the provider
  rate-limits you (errors mentioning "429" or "rate limit").
- MedQA-specific options (from `medarc-eval medqa --help`):
  - `--use-think`: let reasoning models think before answering
  - `--shuffle-answers --shuffle-seed 1618`: shuffle the A–D order (robustness test)
  - `--answer-format {xml,boxed,json}`: how the model is asked to format its answer (default `xml`)
  - `--system-prompt "..."`: custom system prompt

---

## 6. Running HealthBench on a small number of conversations

HealthBench = health conversations where the model writes a free-text reply. Doctors wrote a **rubric**
(a checklist of criteria, each worth positive or negative points) for each conversation. A separate
**grader model** (also called the "judge") reads the reply and decides, criterion by criterion, whether it
was met. Score = points earned ÷ maximum possible points, from 0 to 1 (`environments/healthbench/README.md`).

Datasets (`--difficulty`): `all` (5,000 conversations, default), `hard` (1,000), `consensus` (3,670).

### Which grader is the default?

| Source | Says |
|---|---|
| `environments/healthbench/README.md` | `gpt-4o-mini` (**outdated**) |
| `environments/healthbench/healthbench.py`, `load_environment()` | **`openai/gpt-5-mini`** ← what actually runs |
| `medarc-eval healthbench --help` | `openai/gpt-5-mini` |
| Official suite `configs/medmarks-open_ended.toml` | `openai/gpt-5-mini` hosted on Prime Inference (`https://api.pinference.ai/api/v1`) |

**The default grader is `openai/gpt-5-mini`**, with no default URL. If you don't set `--judge-base-url`, the
grader request goes to OpenAI's API (or to `OPENAI_BASE_URL` if set). The `openai/` prefix is how routers
like Prime Inference and OpenRouter name models. OpenAI's own API normally expects plain `gpt-5-mini`, so
the default likely only works with a router URL. Always set the grader's model and URL explicitly.

### How to change the grader

```
--judge-model <model id>        # which model grades
--judge-base-url <url>          # where that model is hosted
JUDGE_API_KEY=<key>             # env var with the key for that host
--judge-timeout 300             # seconds per grader call (default 300)
--max-parallel-judges 3         # rubric criteria graded at once per conversation (default 3)
```

⚠️ **Only certain grader names are accepted.** The code has a built-in list of grader models with their
recommended settings (`_JUDGE_DEFAULTS` in `medarc_verifiers/utils/judge_helpers.py`). If the name doesn't
match a family on that list, the run stops with
`KeyError: No sampling defaults available for judge '<name>'`. Accepted families (matching ignores case and
any `provider/` prefix):

`gpt-4o`, `gpt-4.1` (incl. `-mini`), `gpt-5`, `gpt-5.1`, `gpt-5.2` (incl. `-mini`/`-nano`), `gpt-oss`,
`claude-4.0`, `claude-4.5`, `gemini-2.5`, `gemini-3`, `grok-4`, `grok-4.1`, `deepseek-r1`, `glm-4.5`,
`glm-4.6`, `glm-4.7`, `kimi-k2-thinking`, `qwen3-thinking`, `qwen3-max`

So **`openai/gpt-oss-120b`** (an open-weight model) would work as a grader, but e.g. a Llama model would not.
You can give several graders at once, but cost multiplies by the number of graders.

**Important for your comparison:** keep the grader the same for every model you test. Scores from
different graders are not comparable.

### Commands

**Step 1: preview (free):**

```bash
cd ~/medbench-project/medmarks
uv run medarc-eval healthbench \
  -m qwen/qwen3-8b \
  -b https://openrouter.ai/api/v1 \
  -k OPENROUTER_API_KEY \
  -n 3 -r 1 \
  --judge-model openai/gpt-4.1-mini \
  --judge-base-url https://openrouter.ai/api/v1 \
  --dry-run
```

**Step 2: real run (costs money):** set both keys, then run the same command without `--dry-run`:

```bash
export OPENROUTER_API_KEY="..."            # for the tested model
export JUDGE_API_KEY="$OPENROUTER_API_KEY" # grader is on OpenRouter too in this example
```

(`openai/gpt-4.1-mini` is just an example grader that is on the accepted list. Swap in your choice.)

### Cost warning

Each conversation costs **1 call to your model + 1 grader call per rubric criterion**. HealthBench rubrics
average roughly 10 criteria, so `-n 3` ≈ 3 model calls + ~30 grader calls. Grader calls are usually most of
the cost. Start with `-n 3`, check the bill on the provider's dashboard, then scale up.

### Choosing conversations at random (local change: `--sample-seed`)

Out of the box, `-n N` always takes the **first** N conversations in the dataset's stored order; the tool has
no random/seed option (checked 2026-11-11: `verifiers` has a seeded shuffle, but `medarc-eval` never passes
a seed). So I added one:

- **Change:** `environments/healthbench/healthbench.py`, `load_environment()` gets a new optional
  `sample_seed` argument. If set, the full dataset is shuffled with that seed before `-n` takes the first N.
  If not set, nothing changes. Because HealthBench is installed in editable mode, the change takes effect
  without reinstalling.
- **Use:** `--sample-seed 2026` (the tool exposes it automatically; `--env-arg sample_seed=2026` also works).
- **Saved in git:** branch `local/healthbench-sample-seed` in `medmarks/` (one commit on top of upstream
  `154710b`), plus a copy of the patch in `patches/0001-healthbench-sample-seed.patch` next to this file.
- **Reapply after updating Medmarks:** `cd medmarks && git pull` on `main`, then
  `git switch local/healthbench-sample-seed && git rebase main`, or on a fresh clone:
  `git am ../patches/0001-healthbench-sample-seed.patch`. Then re-run the check below.
- **Checked (free, no API calls, 2026-11-11):** seed 2026 picks the same 20 conversations in the same order on
  two separate runs; without a seed, `-n 20` still equals the dataset's first 20 (and its first 3 match the
  earlier runs). The check script loads the environment exactly as `medarc-eval` does and calls
  `get_eval_dataset(n)`.
- **Seed 2026, first 20:** 182 criteria (avg 9.1, max 16); themes: global_health 5, communication 4,
  hedging 4, emergency_referrals 3, health_data_tasks 2, complex_responses 2 (no context_seeking).
  Each result row records `info.prompt_id`, so the selection can always be verified afterwards.

### Surviving grader rate limits (local change: grader guard)

Out of the box, a grader call that fails (e.g. a 429 rate limit) is scored **"not met" with no warning**,
and so is a reply with no readable verdict (`healthbench.py` `_judge_single_criterion` → `_parse_json("None")`
→ `{}` → `criteria_met=False`). The OpenAI library retries a 429 only twice, 0.5–8 s apart, which is useless
against a per-minute limit. So I added an optional guard (2026-11-16):

- **Use:** `--judge-max-calls-per-minute 15 --judge-max-calls-per-minute 300 --judge-max-attempts 6`
  (one rate per `--judge-model`, same order; here gpt-4.1 then mini). Giving either flag turns the guard on;
  without them nothing changes (tested: identical requests, scores and output fields).
- **What it does:** paces each grader (shared by all conversations, so it holds at any `-c`); retries 429,
  timeouts, connection and 5xx errors, waiting for the server's `Retry-After` / `X-RateLimit-Reset` (else
  10, 20, 40, 60 s), and after a 429 holds **all** calls to that grader; retries unreadable replies too;
  does not retry 400/401/402/403/404. A criterion still without a verdict after the last try keeps 0 points
  (formula unchanged) but is **flagged**: `judge_feedback[…].failed` / `failed_count` and
  `info.grader_failures` in `results.jsonl`, plus a "score NOT final" line in the worker log.
- **After every run:** `grader_failures.py <run_dir>` (Scripts table). Exit code 1 = fix/re-grade first.
- **Safety threshold (flag-only, decided 2026-11-16):** at 10 failures in a row, or >5% after ≥100 calls,
  for one grader, this is logged once: `SAFETY THRESHOLD REACHED for <grader>: … Run continues and failures
  are flagged. Check credits and the key limit, then re-grade after the run.` The run is never stopped.
- **Speed:** 15/min ≈ 4 s per gpt-4.1 call, and a criterion waits for both graders, so 500 conversations
  (≈ 5,724 criteria, 11.45 per conversation in the full data) ≈ 6.4 h per model; at 50/min ≈ 1.9 h per model
  (untested with real grader prompts). Figures updated 2026-11-18 (earlier: ≈ 4,550 criteria, ≈ 5 h).
- **Saved in git:** second commit on branch `local/healthbench-sample-seed`; copy in
  `patches/0002-healthbench-grader-pacing-retries.patch` (apply after 0001).
- **Tested (free, 2026-11-16):** `test_grader_guard.py`, 33/33 checks, against a local fake server. End to
  end with the real `medarc-eval`, `-c 4`, 4 conversations, fake server enforcing 20/min for gpt-4.1:
  without the guard, 39 rejections and 13 of 33 gpt-4.1 criteria silently "not met"; with the guard
  (15/min), 0 rejections, 0 failures, gpt-4.1 calls 4.0 s apart across 4 conversations graded at once.
- **Pilot `56b20bc8` check:** 0 unreadable replies for either grader (only the 15 known gpt-4.1 failures).

### Using two graders at once

Give `--judge-model` once per grader; one `--judge-base-url` is reused for all of them
(`normalize_judge_endpoints` in `medarc_verifiers/judging/multi_judge.py`). For every criterion, all graders
are asked at the same time, so `--max-parallel-judges 1` still means one call **per grader** in flight.

- The reported score is a **blend**: for each criterion, the points are averaged across graders (one says met,
  the other not → half points). There is no per-grader headline score.
- Each grader's own verdicts are saved in `info.judge_feedback[].judges[]` (one entry per grader, with a
  `raw` reply per criterion), so per-grader scores and agreement can be computed afterwards.
- A failed call for a grader counts as "not met" for that grader (see section 8).

---

## 7. Where results go

- Single-benchmark runs (`medarc-eval medqa …`, `medarc-eval healthbench …`): saved by the underlying
  `verifiers` library (`--save-results` is on by default) inside the benchmark's own folder, **not** in `runs/`:

  ```
  medmarks/environments/<benchmark>/outputs/evals/<benchmark>--<model with / replaced by -->/<random run id>/
  ```

  Confirmed on the first real run (2026-11-11, MedQA, `openai/gpt-oss-20b`, `-n 10 -r 1`):
  `medmarks/environments/medqa/outputs/evals/medqa--openai--gpt-oss-20b/a5388508/`. The run log prints this
  path in a line starting `Saving results to`. Each run folder contains:
  - `results.jsonl`: one line per answer (question, model's reasoning and answer, correct answer, score,
    token counts, timing)
  - `metadata.json`: run summary (settings, overall score, total time, average tokens per answer)
  - `env_server.log`, `env_worker_0.log`: internal logs
- Suite runs (`medarc-eval bench`): `runs/evals/<model>/<env>/<variant>/results.jsonl` + `metadata.json`.
- Turn results into tables: `uv run medarc-eval process --runs-dir runs/evals` → `runs/processed/`.

For HealthBench, add `--make-dataset` to also record per-criterion results (met or not, plus the grader's
explanation). This is useful for showing *why* a model lost points.

---

## 8. Project rules

**HealthBench pre-run checklist (added 2026-11-18; for the test run and every full HealthBench run):**
- [ ] **Credits and key limit vs estimated cost:** `python3 -I scripts/key_usage.py` (free; never prints the
  key). `limit_remaining` must cover the estimate (grader calls + tested model + runaway allowance) with margin.
- [ ] **Fake-server dry run of the exact script** (`… fake <port> <log_dir> <move_runs_to>`, with
  `mock_judge_server.py` on `<port>`): every tested-model request has its pin and reasoning setting and no length
  field; graders are gpt-4.1 and gpt-4.1-mini with no cap; gpt-4.1 calls ≈ 1.2 s apart (50/min).
- [ ] **Exact flags:** pins and reasoning per the pin table; `--sample-seed 2026`; `-r 1`; **no `-t`**; both
  graders; `--judge-max-calls-per-minute 50 --judge-max-calls-per-minute 300 --judge-max-attempts 6`;
  `--make-dataset`; `MEDARC_INCLUDE_USAGE=true`; `HF_DATASETS_OFFLINE=1 HF_HUB_OFFLINE=1`.
- [ ] **Where:** laptop plugged in and awake, one Ubuntu window, one model at a time in a detached tmux session;
  no other run going (`tmux ls`).
- [ ] **Key usage before** the run and **5 minutes after** (each model; the script does this).
- [ ] **After the run, per model:** `healthbench_test_report.py` (or `grader_failures.py` directly): exit code 0;
  tested-model request errors, empty replies, longest reply and runaways; gpt-4.1 429 count and share (30/min rule:
  any final grader failure, or > 1 in 100 gpt-4.1 calls gets a 429); real cost; run time; peak memory.
- [ ] **OpenRouter Activity page:** each model's calls were answered by its pinned provider, and the graders by
  OpenAI.

**Before each full run (checklist):**
- [ ] Confirm OpenRouter **credits** and the **key limit** cover the run's estimated cost with margin (check
  the Activity page and `GET https://openrouter.ai/api/v1/key`; usage lags by a few minutes, section 9).
- [ ] Pin the tested model's provider with the `provider` block from the pin table in
  `notes/model_candidates_2026-11-16.md` (one provider, one quantization, `allow_fallbacks: false`).
- [ ] After the **first paid call for each model**, confirm on the OpenRouter Activity page that the pinned
  provider answered. (Added 2026-11-16.)

**Blank answers:** If a model returns a blank final answer, retry that question once. If it is still blank,
count it as wrong. Report the number of blank answers per model.

How to apply this with the current tool (checked in the code, 2026-11-11):
- The tool does **not** retry blank answers by itself. `--rollout-max-retries` only retries when a request
  *errors*; a blank reply is not an error, so it is simply graded (MedQA marks it wrong).
- So after each run, check `results.jsonl` for answers whose final `content` is empty, re-run just those
  questions once, and record the result.
- When counting unreadable answers, use the benchmark's own reader, not a strict pattern match: gpt-oss
  often writes `<answer>D. Cross-linking of DNA</answer>` (letter + text), which the grader accepts.

**Known case:** MedQA run `2be78da2` (gpt-oss-20b, medium reasoning, 100 questions): question 35 came back
with an empty final answer. Its reasoning (stored separately) ended "Thus answer A", which was correct, and it
used only 326 tokens, so it was not cut off for length. It was graded wrong. 1 blank out of 100. This run was
before the rule existed, so that question has not been retried.

**HealthBench grader failures:** A HealthBench run counts only if every grader call succeeded. After every
run, count the failed grader calls first. If any failed, the scores can't be used.

How to count them: in `results.jsonl`, each conversation has `info.judge_feedback[].judges[]` with a `raw`
list (one grader reply per criterion; `null` = the call failed) and an `error` list (`null` if none
failed). Also check `env_worker_0.log` for `429` / `Rate limit`. **Do not rely on `avg_error` in
`metadata.json`:** it only covers the tested model, and it showed `0.0` even when a third of the grader
calls had failed.

**Known case (OpenRouter rate limit):** HealthBench run `4d34194c` (2026-11-11, gpt-oss-20b, 3
conversations, grader `openai/gpt-4.1` on OpenRouter, default concurrency). 11 of 31 grader calls failed
with `Error code: 429 - Rate limit exceeded: new-account-rpm/openai/gpt-4.1 … new accounts are limited to
20 requests per minute for this model`. The tool did **not** retry them and silently scored each as
"criterion not met" (conversation 1 got 0.0 because all 10 of its grader calls failed). The run's
reported 0.648 is invalid.
- Cause: by default up to 32 conversations are graded at once, each with up to 3 grader calls at a time
  (`--max-parallel-judges` defaults to 3 in `healthbench.py`), which bursts past 20 requests/minute.
- Fix: add `-c 1 --max-parallel-judges 1` (one conversation and one grader call at a time). Slower, and
  still may hit the limit if each grader call finishes in under ~3 seconds, so always count failures.
- `GET https://openrouter.ai/api/v1/key` (free) shows spending limits but **not** this per-model
  new-account limit; its `rate_limit` field is deprecated.

**Known case 2: `-c 1 --max-parallel-judges 1` is NOT enough.** HealthBench pilot run `56b20bc8`
(2026-11-11): gpt-oss-20b (medium reasoning), 20 conversations picked with `--sample-seed 2026`, two graders
(`openai/gpt-4.1` + `openai/gpt-4.1-mini`, both on OpenRouter), `-c 1 --max-parallel-judges 1`.
- **gpt-4.1: 15 of 182 grader calls failed** with the same 20-requests/minute new-account 429, in bursts
  around 17:50–17:51 and 17:54, spread over conversations #6, #7, #14, #15, #16 (numbered 1–20 as in the
  sample table in section 6; `example_id` in the results counts from 0, so #6 = `example_id` 5).
  **gpt-4.1-mini: 0 of 182 failed.** 0 blank replies from the tested model.
- Why: grader calls came back faster (~1–1.5 s each) than in earlier runs, so even one call at a time went
  over 20/minute during conversations with many criteria. The tool has no setting to pause between calls.
- Run time 9 min 11 s (550.6 s; ~27.5 s per conversation). Cost **≈ $0.865** (key usage $0.24605 before →
  $1.11101 once billing had caught up). The reading right after the run said $1.04644 ($0.800), which was
  ~6.5 cents short; see "OpenRouter usage lags" in section 9.
- **The 15 failed gpt-4.1 criteria were re-graded separately** (not by `medarc-eval`): a script sent only
  those 15 prompts to `openai/gpt-4.1`, ~6 s apart, waiting and retrying on rejection. It builds each prompt
  and reads each reply with the tool's own code (`_format_prompt_to_judge`, `HEALTHBENCH_JUDGE_TEMPLATE`,
  `_parse_json`) and sends it through the tool's own grader object (temperature 0.5, top_p 1.0). Before
  any paid call it was checked against a local fake server: all 15 prompts were byte-identical to what the
  tool itself sends. The original `results.jsonl` was not modified (checksum verified); new verdicts are in
  `medmarks/environments/healthbench/outputs/regrades/56b20bc8__openai-gpt-4.1__regrade.jsonl`.
- **Re-grade outcome (2026-11-11 18:21–18:23):** 15 of 15 succeeded, 0 rate-limit rejections; one criterion
  (#6, criterion 8) first returned an unreadable reply and succeeded on the second try. Took ~2 min.
  Cost ≈ **$0.0466** (usage $1.11101 before → $1.15420 one minute after → $1.15758 five minutes after).
- **Final pilot results, all 182 criteria graded by both graders:** gpt-4.1 **0.507**, gpt-4.1-mini
  **0.607**; graders agreed on **81.3%** of criteria (148/182), most disagreements on `completeness`
  (21 of 79). The tool's own blended `avg_reward` (0.550) was computed with the 15 failures counted as
  "not met", so use the per-grader scores above instead.
- Note: the re-graded verdicts were produced ~35 minutes after the original run, by the same grader and
  settings. The grader uses temperature 0.5, so a few verdicts could differ from what it would have said
  in the original run; this is the same randomness as in any run.

### Scripts (`~/medbench-project/scripts/`)

Run them from `medmarks/` with `uv run python ../scripts/<name>.py …` (except where noted).

| Script | What it does | Cost |
|---|---|---|
| `hb_counts.py <healthbench.jsonl>` | Counts conversations, criteria and criteria per axis in a HealthBench data file, with expected counts in 500 and grading time at 15/min and 50/min (used 2026-11-18 on the local `healthbench-regular` copy). Run with `python3 -I` | Free |
| `sample_check.py <pilot results.jsonl>` | Draws the seed-2026 sample of 500 exactly as the tool does (`shuffle(seed=2026)`, first 500), checks its first 20 match the pilot's 20 in order, and compares themes and axes with the full data. Run from `medmarks/` with `HF_DATASETS_OFFLINE=1 HF_HUB_OFFLINE=1 .venv/bin/python ../scripts/sample_check.py …` | Free |
| `output_lengths.py <cap> <label>=<run_dir> …` | Per run: rows, largest and median output tokens (including reasoning), and how many outputs are over `<cap>`, from `results.jsonl` `token_usage`. Run with `python3 -I` | Free |
| `pace_mem.py <medmarks_dir> <server_script> <port> <server_log> <run_log> <mem_tsv> -- <medarc-eval args…>` | Starts a fake server and a `medarc-eval` run with dummy keys, and records the run's total memory (all its processes) every 0.5 s. Used 2026-11-18 for the 50/min pacing and memory check. Run with `python3 -I` | Free (with a local fake server) |
| `healthbench_test_2026-11-18.sh start \| all \| model <name> \| fake <port> <log_dir> <move_runs_to>` | HealthBench test run: all 10 pinned models, first 20 conversations of the seed-2026 sample, settings as decided 2026-11-18, one model at a time in tmux session `hbtest`; key usage before and 5 min after each model; memory every 2 s. `fake` = free dry run against a local fake server (3 conversations per model, dummy keys) | **Paid** (≈ $9.50), `fake` free |
| `healthbench_test_report.py <log_dir>` | Per model: `grader_failures.py` exit code, tested-model errors, empty replies, longest reply, runaways, 429 count and share per grader, cost (key usage change; tested-model share from tokens × price), run time, peak memory | Free |
| `key_usage.py [label] [out.jsonl]` | Reads the key's usage, limit and remaining limit (`GET /api/v1/key`); never prints the key. Run with `python3 -I` | Free |
| `gpt_oss_20b_repin_2026-11-19.sh run <akashml\|parasail> <N> <log> [--dry-run]` / `start <akashml\|parasail>` | MedQA for gpt-oss-20b on the new pin (same settings as the 2026-11-17 full run except the pin); `start` runs the full 1,273 in tmux session `medqa20b`. `BASE_URL` can point at the fake server | **Paid** (free with a fake `BASE_URL`) |
| `probe_provider.py <run_dir> <conv> <model> <provider> <quant> <reasoning_json\|-> <out.jsonl> [--dry]` | Sends one conversation from a finished run to OpenRouter pinned to one provider, rebuilt exactly as the tool sends it; records the error (incl. `metadata.raw`) or the answering provider and lengths, never the text. `--dry` shows the request shape only | **Paid** (one call) |
| `run_with_mem.py <mem_tsv> <log> <workdir> -- <command…>` | Runs a command in its own session and records its total memory (all processes) every 2 s | Free |
| `check_sample.py <seed or none> <n> <out.json>` | Lists which conversations `-n` would pick (IDs, themes, criteria counts), using the tool's own loader | Free |
| `regrade_failed.py list <run_dir>` | Lists the failed gpt-4.1 grader calls in a run and prints one full grader prompt | Free |
| `regrade_failed.py verify <run_dir> <mock_url> <capture_file>` | Runs the tool's own grading code against a local fake server (start `mock_judge_server.py <port> <capture_file>` first) and checks the rebuilt prompts are byte-identical | Free |
| `regrade_failed.py regrade <run_dir> <out_file>` | Re-sends only the failed criteria to the real grader, ~6 s apart, retrying on rejection; writes a new file, never touches the run | **Paid** |
| `healthbench_reask_2026-11-20.sh fake-test <name> <orig> <ids> <port> <log_dir>` | Copy-and-resume test on HealthBench against the fake server: deletes those conversations from a copy, resumes with the identical command + `--resume`, checks with `healthbench_resume_check.py`, deletes the copy | Free |
| `healthbench_reask_2026-11-20.sh run <name> <orig> <reask\|blank> <full_cost> <log_dir>` | Re-ask rule (up to 3 rounds, into `<run>_reask`) or blank-answer rule (once, into `<run>_blankretry`) by copy-and-resume; key reading + cost rule before, key reading 5 min after, `grader_failures.py` and the gate on the copy | **Paid** |
| `reask_estimate.py <run_dir> <reask\|blank> <full_cost> <rounds> [limit_remaining]` | Average and high cost estimate for redoing conversations; applies the re-ask cost rule (high < $5 and < half of limit_remaining) | Free |
| `healthbench_resume_check.py tree\|prep\|verify …` | Folder checksum; prepare a test copy; verify a fake resume (calls, pacing, rows, untouched rows, original unchanged) | Free |
| `analysis_2026-11-20.py --selftest` / `--real` | The pre-registered analysis (plan entry 2026-11-20): per-axis scores by the official method, main Williams test, robustness grid, secondary correlations, matched-pair bootstrap. `--selftest`: made-up data + official-code match. Run from `medmarks/` with `uv run python` | Free |
| `make_figure.py` | Scatter plot of MedQA main score against HealthBench overall (gpt-4.1) for the 10 models, every number read from `results/analysis_2026-11-20_real.txt`; saves `figures/exam_vs_conversation.png` (1600 x 1000) and fails if any label overlaps another label, a dot or the dashed line. Needs matplotlib (section 2) | Free |
| `analyze_two_judges.py <run_dir> <worker_log> [<regrade_file>]` | Per-grader failures, blank replies, per-grader scores (tool's formula and parser), agreement by axis, criteria and token averages. Run from `medmarks/environments/healthbench/` with `uv run --project ~/medbench-project/medmarks python ~/medbench-project/scripts/analyze_two_judges.py …` so it can import the tool's `healthbench` module | Free |

| `grader_failures.py <run_dir>` | End-of-run report, by conversation number (1..N). Conversation problems: tested-model error, missing/empty reply, no grading data (an error during grading, which the tool scores 0 silently), incomplete grading. Per grader: criteria with no reply or an unreadable reply. Exit 1 if any. Read-only. Run like `analyze_two_judges.py` | Free |
| `healthbench_full_2026-11-19.sh start <name>… \| model <name> \| list <name>… \| print [<name>…] \| fake <port> <log_dir> <move_to> [<name>…]` | Full HealthBench run (500 conversations; test-run settings except `-n`), one model at a time in tmux `hbfull`; $45 key check before each model; after each: 5-min wait, key reading, report, `grader_failures.py`, stop rule | **Paid** (≈ $24–32 per model); `print`, `fake` free |
| `healthbench_data_check.py <official.jsonl>` | Compares OpenAI's official HealthBench file with the data the tool loads, by `prompt_id`: ID sets, messages, criteria (text, points, tags), conversation tags, other fields, totals and axis shares, and the seed-2026 sample of 500. Counts and kinds only, no text. Run from `medmarks/` with `HF_DATASETS_OFFLINE=1 HF_HUB_OFFLINE=1 .venv/bin/python ../scripts/healthbench_data_check.py …` | Free |
| `healthbench_full_gate.py <run_dir>` | Stop rule for the full run: exit 1 on a grader-side problem (final grader failure, grading gap on a good reply, gpt-4.1 429s > 1%), 0 otherwise; tested-model errors and empty replies reported only. Run like `grader_failures.py` | Free |
| `mock_judge_server.py <port> <log> [--no-text]` | Fake server: records each request body (`--no-text`: messages as role, key names and length only), replies "not met" | Free |
| `test_grader_failures.py <run_dir> <work_dir>` | Tests `grader_failures.py` on a doctored **copy** of a run's results in `<work_dir>` (checks the real file is unchanged) | Free |
| `mock_judge_server_flaky.py <port> <log> [options]` | Fake server that can reject (429/any status, with `Retry-After`), enforce a per-minute limit, or send unreadable replies; `--help` lists options | Free |
| `test_grader_guard.py <pilot_run_dir> <work_dir>` | Tests for the grader guard against the flaky fake server, using a saved run's replies. Run from `medmarks/environments/healthbench/` with `HF_DATASETS_OFFLINE=1 HF_HUB_OFFLINE=1` | Free |
| `smoke_medqa_2026-11-16.sh <log_dir>` | Runs the 10 pinned MedQA smoke commands (first 20 questions each), one model at a time, no retries; logs start/end/exit per model. Run from anywhere | **Paid** (~$0.05) |
| `smoke_report.py <log_dir> <since_iso_utc>` | Report for those smoke runs: request errors, blank/unreadable answers (benchmark's own parser), average tokens, full-MedQA cost at pinned prices, seconds per question and full-MedQA time, scores last. Run from `medmarks/` with `HF_DATASETS_OFFLINE=1 HF_HUB_OFFLINE=1 uv run python ../scripts/smoke_report.py …` | Free |
| `smoke2_medqa_2026-11-16.sh <log_dir>` | Second smoke test: same as above for gpt-oss-20b (CoreWeave fp4) and DeepSeek V3.2 (GMICloud fp8, reasoning on) only | **Paid** (~$0.02) |
| `burst_test_graders_2026-11-18.py <out_file> [model ...]` | Sends 60 tiny requests ("Hi", `max_tokens` 16) to each grader, one launched per second, and counts 429s; saves status, error text and rate-limit headers per request. Run with `python3 -I` from the project folder | ~1 cent |

`regrade_failed.py` currently re-grades **gpt-4.1** only (the `JUDGE` constant at the top); change it to
re-grade a different grader. It picks up the guard's `failed` flags (incl. unreadable replies) when present.

---

## 9. Gotchas found while reading the code

1. **`-r` defaults to 3, not 1.** Always pass `-r 1` unless you want repeated samples.
2. **The HealthBench README's default grader (`gpt-4o-mini`) is stale.** The code uses `openai/gpt-5-mini`.
3. **Grader names must be on the built-in list** (section 6), or the run crashes.
4. **Environment name comes first:** `medarc-eval medqa --verbose` works, `medarc-eval --verbose medqa`
   doesn't.
5. **Run from inside `medmarks/`**, or the tool won't find `environments/` and `configs/`.
6. `--dry-run` is the safe way to check any command: it prints the resolved settings and exits before
   contacting any API (`medarc_verifiers/cli/_single_run.py`).
7. **HealthBench grader calls that fail are not retried and are scored as "not met"**, with no error in
   `metadata.json`. See section 8 for how to count them and the OpenRouter rate-limit fix, and section 6
   for the grader guard.
   **An error anywhere in HealthBench grading scores the whole conversation 0, also with no warning**
   (`verifiers` `rubric.py` `_call_individual_reward_func` catches it and returns 0.0). Such a row has no
   `info.judge_feedback`; `grader_failures.py` flags it.
8. **OpenRouter usage lags.** The key's `usage` (from `GET https://openrouter.ai/api/v1/key`) can be several
   cents short right after a run: after the pilot it read $1.04644, and only later $1.11101, which matched
   OpenRouter's Activity page ($1.11 total, 536 requests = every successful call so far). To get a run's
   exact cost, read the usage just before the run and again **a few minutes after** it (or check the
   Activity page), not immediately after.
9. **medarc-eval saves only "Provider returned error"** for a failed request (e.g. `429 - Provider returned
   error` in `results.jsonl`), not the provider's real reason. OpenRouter does send the reason (in the error
   body's `metadata.raw` and `provider_error_code`), but the tool drops it. To see it, send one direct request
   to OpenRouter with the same settings (done 2026-11-16, notes file Part 5).
10. **OpenRouter's uptime figures don't count refusals from an overloaded shared pool.** On 2026-11-16 DeepInfra
    (gpt-oss-20b, bf16) showed 99.6% 24 h uptime while refusing every request with `429 engine_overloaded`.
    Uptime alone can't confirm a provider will answer; a small smoke run can.
11. **A model can "finish" with exit code 0 even when every request failed.** In the full MedQA run (2026-11-17)
    Mistral Small 3.2 "answered" all 1,273 questions in 22 s, scored 0, and `medarc-eval` still exited 0: every
    request had failed with `404 No endpoints found` (the pinned provider had disappeared), and the tool records
    a failed request as a row with an `error` field instead of stopping. **Always check the error count, not the
    exit code.** `scripts/full_medqa_status.sh` now prints each model's error count (and `smoke_report.py` /
    `grader_failures.py` do for their runs).
12. ~~**Git has no global author on this laptop; set it per commit.** Use `git -c user.name=… -c user.email=… commit`
    with the identity earlier commits use. **Never suggest `git config --global`**: the email is personal, and a
    GitHub noreply address is to be set up before the repo is published. (Added 2026-11-19.)~~
    *Superseded 2026-12-17 (Current status): the repo is published with the existing email (it is the one on my
    resume), so no noreply address is needed, and this repo now has its own local identity (`git config`, not
    `--global`). Still never set a global git identity.*

---

## Glossary

- **Benchmark:** a fixed set of test questions used to compare models.
- **API (Application Programming Interface):** a way for a program to send requests to a service over the
  internet. Here, sending a question to a model and getting its answer back.
- **API key:** a secret password that identifies you to a paid API, so the provider knows whom to bill.
- **Environment variable:** a named value stored in your terminal session (e.g. `OPENROUTER_API_KEY`) that
  programs can read. It keeps secrets out of your code and files.
- **Inference provider:** a company that runs AI models on its servers and charges per use.
- **OpenAI-compatible API:** an API that accepts the same request format as OpenAI's, so tools built for
  OpenAI work with it by changing only the URL and key.
- **Base URL:** the web address a tool sends API requests to.
- **Judge / grader (LLM-as-a-judge):** an AI model that scores another model's free-text answers.
- **Rubric:** a checklist of criteria, each worth points, used to score an answer.
- **Rollout:** one attempt by the model at one question (`-r` sets how many per question).
- **Dry run:** a preview that shows what would happen without actually doing it.
- **Virtual environment (`.venv`):** a private folder of Python packages for one project, so it doesn't
  conflict with others.
- **uv:** a fast tool that installs Python and Python packages.
- **Token:** a chunk of text (roughly ¾ of a word). Providers bill by tokens in and out.
