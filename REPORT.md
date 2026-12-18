# Does Passing a Medical Exam Make an AI Good at Medical Conversations?

Navneet Singh · December 2, 2026

## Summary

My goal was to find out whether AI models that do well on a USMLE-style multiple-choice exam (MedQA) also do well in open-ended medical conversations (HealthBench). I tested 10 models on both. Overall, models that did better on the exam usually did better in the conversations, but the link was loose. Some models with pretty much the same exam score ended up performing vastly differently in the conversations. I also predicted the exam would line up better with how accurate the models' answers were than with how complete they were, but I found no evidence of that. With only 10 models, I could only have detected a large difference, and in these models accuracy and completeness moved together.

## The question and why it matters

Exam scores are the most common way medical AI gets compared, but patients don't ask multiple-choice questions. If exam scores predict how a model handles real conversations, they are a useful shortcut. If they don't, anyone choosing a medical AI needs more than an exam score.

I asked two questions:

1. Does a model's exam score predict how well it handles medical conversations?
2. Which conversation skills does the exam predict, and which does it miss?

My prediction was that the exam would predict **accuracy** (saying correct things) better than **completeness** (remembering to mention everything important). An exam tests recognizing the right answer among four options. In a conversation there are no options, so the model has to think of everything on its own.

**What is new.** Earlier work pooled results from many separate studies ([BioNLP 2025](https://preview.aclanthology.org/evt-to-venues/2025.bionlp-1.24.pdf)), compared a few systems without measuring how the two tests relate ([Vishwanath et al., 2026](https://www.nature.com/articles/s41591-026-04431-5); [Medmarks](https://arxiv.org/html/2605.01417)), or compared multiple-choice scores with open-ended versions of exam-style questions rather than conversations ([From Small to Large, 2026](https://arxiv.org/html/2611.00460); [Adaptive Testing study, 2026](https://arxiv.org/pdf/2603.23506)). That last group found that hiding the answer choices cut average accuracy from 82.3% to 50.9%, and that across 34 models, multiple-choice and open-ended knowledge scores matched at about 0.83. I tested 10 models on both an exam and realistic conversations under one controlled setup, broke the conversation scores down by skill, and fixed the analysis plan before seeing any results.

Related work checked through December 1, 2026.

## What I did

I measured 10 open AI models on two tests, under identical settings, and wrote down how I would analyze the results before computing any conversation score.

- **Models.** gpt-oss-120b, gpt-oss-20b, DeepSeek V3.2, DeepSeek V3 0324, Mistral Large 3, Mistral Small 3.2, Llama 3.3 70B, Llama 3.1 8B, Gemma 3 27B and Gemma 3 4B. I picked them to span a wide range of exam scores, including pairs with nearly identical scores.
- **The exam.** MedQA, multiple-choice questions in the style of the US medical licensing exam. Every model took the full test set of 1,273 questions. I measured all scores myself; several came within about half a point of published numbers.
- **The conversations.** [HealthBench](https://arxiv.org/abs/2505.08775) from OpenAI: realistic health conversations, each with a checklist written by doctors. Each checklist item is tagged with one skill: accuracy, completeness, context awareness, communication quality or instruction following. I used 500 of the 5,000 conversations, drawn at random with a seed fixed in advance, the same 500 for every model (5,750 checklist items per model).
- **Grading.** An AI grader checks each reply against each checklist item. I used gpt-4.1 as the main grader and gpt-4.1-mini as a second opinion, about 115,000 grading calls in total. Scores follow OpenAI's official HealthBench scoring method.
- **Fairness.** Each model ran on one fixed provider and version for both tests, which I confirmed in the request logs. No reply-length cap for any model.
- **Rules before results.** The plan named the exact statistical test and how an inconclusive result would be worded. Testing the analysis on made-up data exposed one flaw in the test, which I fixed in writing before any real score existed.
- **Checks.** My copy of HealthBench was byte-for-byte identical to OpenAI's official file. Requests that failed on the model's side (7 of 5,000 conversations) were redone under rules set in advance.
- **Cost.** About $280 in total, through OpenRouter.

## What I found

The exam roughly predicts conversation skill, but models with nearly the same exam score differed by up to 27 points in conversations. My main prediction was not supported.

To compare rankings, I used a match score: 1 means a perfect positive correlation (the same order), 0 means no relation, and -1 means a perfect negative correlation (opposite orders).

### 1. The exam loosely predicts conversation skill

The results showed a loose link between exam scores and conversation skill. The match score between how the models ranked on the exam and how they ranked in conversations was 0.77 (0.76 with the second grader), indicating a positive relationship: models that did well on the exam tended to do well in conversations. This relationship can't be called "strong" because the 95% confidence interval runs from 0.17 to 0.95, meaning it might be as low as 0.17 or as high as 0.95. Since even the low end is above zero, the link itself is unlikely to be luck.

![Scatter plot of exam score against conversation score for the 10 models](figures/exam_vs_conversation.png)

*Each dot is one model. Exam: MedQA, 1,273 questions. Conversations: 500 HealthBench conversations, main grader gpt-4.1.*

### 2. Same exam score, very different conversations

I compared every pair of models that were less than 2.5 points apart on the exam, which is about the exam's own margin of error. That gave 7 pairs. With the main grader, 6 of the 7 pairs had clear differences in conversation ability.

| Pair (higher exam score first) | Exam gap (points) | Conversation gap, main grader (points) | Second grader |
| --- | --- | --- | --- |
| Llama 3.3 70B vs gpt-oss-20b | 2.1 | **27 in favor of gpt-oss-20b** | agrees |
| DeepSeek V3.2 vs DeepSeek V3 0324 | 1.2 | 16 in favor of DeepSeek V3.2 | agrees |
| Gemma 3 27B vs Mistral Small 3.2 | 1.3 | 16 in favor of Gemma 3 27B | agrees |
| Mistral Large 3 vs DeepSeek V3 0324 | 0.6 | 10 in favor of Mistral Large 3 | agrees |
| gpt-oss-120b vs Mistral Large 3 | 2.4 | 9 in favor of gpt-oss-120b | agrees, smaller gap |
| DeepSeek V3.2 vs Mistral Large 3 | 0.6 | 7 in favor of DeepSeek V3.2 | no clear difference |
| gpt-oss-120b vs DeepSeek V3.2 | 1.8 | no clear difference | no clear difference |

The pair that stood out the most was Llama 3.3 70B vs gpt-oss-20b. Llama 3.3 70B scored 2.1 points higher on the exam, but gpt-oss-20b scored 27 points higher in conversations. To check these gaps weren't luck, I re-ran each comparison on 10,000 reshuffled versions of the conversations, and for every pair I called clearly different, the same model came out ahead almost every time. These pair comparisons were planned as descriptions, not as the study's main test.

### 3. Accuracy versus completeness: no evidence of a difference

My hypothesis was that the exam would predict accuracy better than completeness, because selecting the correct answer in a multiple-choice format is closer to getting the facts right than to giving a complete answer purely from recollection. My hypothesis was not supported. The match scores for accuracy and completeness were pretty much identical (0.76 and 0.77). P was 0.62, which means that if the exam truly matched both skills equally, luck alone would give a result like mine about 62% of the time.

This happened because the accuracy and completeness rankings were almost the same list: only gpt-oss-20b and Gemma 3 27B swapped places. So I found no evidence that the exam predicts accuracy better, but that doesn't mean it predicts both equally. With only 10 models, my test could only have detected a large difference.

One secondary result, not formally tested: communication quality barely followed the exam (match 0.42 with the main grader, 0.03 with the second). That fits the BioNLP 2025 finding that MedQA misses communication.

### 4. Some models refused real medical questions

Of the 102 replies flagged as possible refusals, 96 were genuine refusals, where the model declined to help and only told the person to see a doctor. Llama 3.1 8B refused the most, about 1 in 9 conversations.

| Model | Refusals | Share of 500 conversations |
| --- | --- | --- |
| Llama 3.1 8B | 55 | 11% |
| Llama 3.3 70B | 17 | 3% |
| gpt-oss-20b | 17 | 3% |
| gpt-oss-120b | 7 | 1% |
| Other 6 models | none found |  |

We do not know exactly why this occurred, but it often happens when a model is trained to avoid giving potentially harmful advice. An exam score is not able to show these nuances, which is another reason it does not perfectly predict how well an AI model will handle real medical conversations. Refusals also don't explain the Llama 3.3 70B gap: it refused exactly as often as gpt-oss-20b (17 times each), so the difference comes from how the two models answered when they did answer.

## Limits

The biggest limit is size: with 10 models, the main test could only detect a large difference.

- **AI graders, not doctors.** AI graders are known to be weakest at judging completeness ([DeLucia et al., 2026](https://arxiv.org/abs/2604.16383)), and my two graders disagreed most on that skill. Using two graders catches disagreement, not a mistake both make.
- **Contamination.** Both tests are public, so some models may have seen their questions during training, which could inflate their scores. A reviewer raised the same concern about [Vishwanath et al.](https://media.springernature.com/original/springer-static/esm/art%3A10.1038%2Fs41591-026-04431-5/MediaObjects/41591_2026_4431_MOESM2_ESM.pdf), and I didn't test for it.
- **500 of 5,000 conversations,** one answer per conversation.
- **No medical-specialist models.** None were available on the platform I used.
- **One setting per model.** The reasoning models ran at medium effort. Results could differ at other settings.
- **Reply length wasn't controlled.** Models that write more may score higher on completeness. I haven't tested this.
- **Refusal counts are a minimum.** My flag only caught short replies, and one reader (an AI) sorted them.
- **Small setup differences.** Some providers ran compressed versions of a model, and two models got stuck in a loop on one conversation. Both are recorded, and the loops were graded as they were.

## What I would do next

The most useful next step is finding out why same-score models differ so much in conversations.

1. **Check reply length and reasoning.** In all four pairs where one model reasons step by step and the other doesn't, the reasoning model scored higher. Llama models also wrote short replies and scored near zero on completeness. Both are leads, not results, and any check would be labeled exploratory.
2. **Look into refusals,** for example whether models refuse more often in longer, back-and-forth conversations.
3. **Add models that pull accuracy and completeness apart,** such as models known to be accurate but brief. That is the only way to test my original prediction.
4. **Have a doctor check a sample of the graders' calls,** especially on completeness.
5. **Scale up:** more models, all 5,000 conversations, and medical-specialist models if they become available.

## Appendix: methods and full numbers

### Setup per model

Models are listed in order of their main exam score. Gaps quoted elsewhere in this report use unrounded scores, so they can differ by 0.1 from gaps worked out from this table (for example, gpt-oss-120b vs Mistral Large 3 is 2.4 points unrounded).

| Model | Provider (precision) | Reasoning setting | Exam, main scoring (%) | Exam, letter-only scoring (%) |
| --- | --- | --- | --- | --- |
| gpt-oss-120b | Crusoe (bf16) | medium | 91.7 | 91.9 |
| DeepSeek V3.2 | GMICloud (fp8) | on | 89.9 | 95.5 |
| Mistral Large 3 | Mistral (not stated) | none | 89.2 | 89.6 |
| DeepSeek V3 0324 | GMICloud (fp8) | none | 88.7 | 88.7 |
| Llama 3.3 70B | CoreWeave (fp16) | none | 85.3 | 85.4 |
| gpt-oss-20b | AkashML (fp4) | medium | 83.2 | 84.0 |
| Gemma 3 27B | Nebius (fp8) | none | 77.8 | 77.8 |
| Mistral Small 3.2 | DeepInfra (fp8) | none | 76.5 | 76.6 |
| Llama 3.1 8B | CoreWeave (bf16) | none | 62.2 | 62.5 |
| Gemma 3 4B | DeepInfra (bf16) | none | 52.6 | 52.6 |

### Conversation scores by skill (out of 100)

Skill columns use the main grader (gpt-4.1); the last column is the second grader's overall score.

| Model | Accuracy | Completeness | Context awareness | Communication | Instruction following | Overall, second grader |
| --- | --- | --- | --- | --- | --- | --- |
| gpt-oss-120b | 69 | 64 | 43 | 62 | 62 | 62 |
| DeepSeek V3.2 | 66 | 52 | 49 | 70 | 57 | 61 |
| Mistral Large 3 | 61 | 50 | 35 | 63 | 56 | 60 |
| DeepSeek V3 0324 | 56 | 36 | 25 | 70 | 45 | 54 |
| Llama 3.3 70B | 36 | 6 | 19 | 59 | 41 | 39 |
| gpt-oss-20b | 57 | 49 | 36 | 59 | 61 | 56 |
| Gemma 3 27B | 57 | 41 | 41 | 66 | 58 | 57 |
| Mistral Small 3.2 | 42 | 23 | 21 | 68 | 42 | 47 |
| Llama 3.1 8B | 27 | 1 | 11 | 54 | 33 | 32 |
| Gemma 3 4B | 46 | 26 | 29 | 62 | 56 | 49 |

### Statistical details

- **Rank match:** Spearman correlation across the 10 models. 95% ranges use the Fisher z method with the Bonett-Wright standard error.
- **Main test:** Williams' test for two correlations that share a variable ([Graham and Baldwin, 2014](https://aclanthology.org/D14-1020/)), one-sided, 5% level, main grader, main exam scoring. An amendment made before any score existed says a bootstrap over models decides if a correlation is exactly 1 or -1. It did not apply.
- **Double-checks:** second grader, letter-only exam scoring, and Pearson instead of Spearman, in all 8 combinations. None was significant (smallest p = 0.08).
- **Exam scoring:** the main score uses the benchmark's own rule, so a right letter in the wrong format counts as wrong. Letter-only scoring credits those replies. Only DeepSeek V3.2 changes rank (2nd to 1st).
- **Skill scores:** OpenAI's official method: score each conversation, average, then cap at 0 to 1. A conversation with no checklist items for a skill is left out of that skill's average.
- **Matched pairs:** paired bootstrap over the same 500 conversations, 10,000 resamples, seed 2026. No correction for testing several pairs.
- **Redone requests:** conversations: Gemma 3 4B (3) and DeepSeek V3.2 (3) after provider errors, gpt-oss-20b (1) after an empty reply. Exam: DeepSeek V3.2 (119 provider errors, asked once more) and gpt-oss-20b (3 blank answers, retried once).
- **Records:** the plan, the amendment and the results are committed in this repository (commits 18f8be4, 8661097 and 82ffb49), so the plan's date can be checked against the results.

### Sources

- [HealthBench (OpenAI, 2025)](https://arxiv.org/abs/2505.08775)
- [Vishwanath et al., Nature Medicine, 2026](https://www.nature.com/articles/s41591-026-04431-5) and its [peer review file](https://media.springernature.com/original/springer-static/esm/art%3A10.1038%2Fs41591-026-04431-5/MediaObjects/41591_2026_4431_MOESM2_ESM.pdf)
- [Medmarks](https://arxiv.org/html/2605.01417)
- [Questioning Our Questions, BioNLP 2025](https://preview.aclanthology.org/evt-to-venues/2025.bionlp-1.24.pdf)
- [From Small to Large: Assessing Medical Reasoning, Benchmark Contamination, and Model Size in Language Models, 2026](https://arxiv.org/html/2611.00460)
- [Leveraging Computerized Adaptive Testing for Cost-effective Evaluation of Large Language Models in Medical Benchmarking, 2026](https://arxiv.org/pdf/2603.23506)
- [DeLucia et al., 2026](https://arxiv.org/abs/2604.16383)
- [Graham and Baldwin, EMNLP 2014](https://aclanthology.org/D14-1020/)
