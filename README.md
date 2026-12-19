# Does Passing a Medical Exam Make an AI Good at Medical Conversations?

Navneet Singh

## Summary

My goal was to find out whether AI models that do well on a USMLE-style multiple-choice exam (MedQA) also do well in open-ended medical conversations (HealthBench). I tested 10 models on both. Overall, models that did better on the exam usually did better in the conversations, but the link was loose. Some models with pretty much the same exam score performed very differently in the conversations. I also predicted the exam would line up better with how accurate the models' answers were than with how complete they were, but I found no evidence of that. With only 10 models, I could only have detected a large difference, and in these models accuracy and completeness moved together.

The full write-up is in [REPORT.md](REPORT.md).

![Scatter plot of exam score against conversation score for the 10 models](figures/exam_vs_conversation.png)

*Each dot is one model. Exam: MedQA, 1,273 questions. Conversations: 500 HealthBench conversations, main grader gpt-4.1. Made by `scripts/make_figure.py` from `results/analysis_2026-11-20_real.txt`.*

## Key findings

- **The exam loosely predicts conversation skill.** The rank match (Spearman correlation) between the exam and the conversations was 0.77 (0.76 with the second grader). The 95% range runs from 0.17 to 0.95, so the link is real but could be weak.
- **Same exam score, very different conversations.** Of the 7 pairs of models less than 2.5 points apart on the exam, 6 differed clearly in conversations. Llama 3.3 70B scored 2.1 points higher than gpt-oss-20b on the exam, but gpt-oss-20b scored 27 points higher in conversations.
- **My main prediction was not supported.** The exam matched accuracy (0.76) and completeness (0.77) almost equally (p = 0.62). In these 10 models the two rankings were almost the same list, so the test could not separate them.

## What I did

- **Models:** 10 open models: gpt-oss-120b, gpt-oss-20b, DeepSeek V3.2, DeepSeek V3 0324, Mistral Large 3, Mistral Small 3.2, Llama 3.3 70B, Llama 3.1 8B, Gemma 3 27B and Gemma 3 4B. Each ran on one fixed provider and version for both tests.
- **Test 1, the exam:** MedQA, the full test set of 1,273 USMLE-style multiple-choice questions.
- **Test 2, the conversations:** HealthBench from OpenAI. 500 of its 5,000 conversations, drawn at random with a seed fixed in advance, the same 500 for every model. Each conversation has a checklist written by doctors, and each checklist item is tagged with a skill such as accuracy or completeness.
- **Two AI graders:** gpt-4.1 as the main grader and gpt-4.1-mini as a second opinion, about 115,000 grading calls in total.
- **Cost:** about $280 in total, through OpenRouter.

I chose the question, made every design decision and checked the results. I used Claude for planning help and Claude Code, an AI coding assistant, to write the code under my direction.

## Rules before results

The analysis plan was committed in `18f8be4` (amendment `8661097`) before the results in `82ffb49`. Anyone can check the order with `git log` and see what each commit contains with `git show <commit>`. Git dates come from my own laptop, so this shows the order I worked in rather than proving it to an outside party. The plan named the exact statistical test and how an inconclusive result would be worded.

## Limits

- **Only 10 models.** The main test could only detect a large difference.
- **AI graders, not doctors.** AI graders are known to be weakest at judging completeness, and my two graders disagreed most on that skill. Two graders catch disagreement, not a mistake both make.
- **Contamination.** Both tests are public, so some models may have seen their questions during training. I did not test for this.
- **500 of 5,000 conversations,** with one answer per conversation.

## What's in this repo

- `REPORT.md`: the full write-up, with methods and all the numbers.
- `SETUP_NOTES.md`: my working diary, with every decision dated.
- `results/`: the output of the real analysis run (`analysis_2026-11-20_real.txt`).
- `figures/`: the figure above.
- `scripts/`: the run scripts, checks and analysis. The main ones are `analysis_2026-11-20.py` (the pre-registered analysis) and `make_figure.py`.
- `patches/`: two small changes to Medmarks, the tool that runs both tests (a fixed random sample for HealthBench, and pacing and retries for the graders).
- `notes/`: model selection and provider checks from the start of the project.
- `LICENSE`: MIT, for my code.

## How to rerun

1. Clone [Medmarks](https://github.com/MedARC-AI/medmarks) into this folder, check out commit `154710b` (the version I used) and apply the two patches in order with `cd medmarks` and then `git am ../patches/0001-healthbench-sample-seed.patch ../patches/0002-healthbench-grader-pacing-retries.patch`.
2. Install with `uv` as in SETUP_NOTES.md section 2.
3. Put your OpenRouter key in an environment variable in your terminal: `export OPENROUTER_API_KEY="..."`. Never write it into a file in this repo.
4. The exact commands are in SETUP_NOTES.md: sections 5 and 6 for running each test, and the scripts table in section 8 for the full runs, the analysis and the figure.

**Cost warning:** these runs call paid APIs. The full study cost about $280, mostly for grading. Start with a few questions (`-n`) to check your setup and costs first.

## Credits and licenses

- **Medmarks** ([github.com/MedARC-AI/medmarks](https://github.com/MedARC-AI/medmarks)), MIT License, Copyright (c) 2025 Sophont. It runs both tests. The files in `patches/` contain parts of its code.
- **MedQA:** CC-BY-4.0. Di Jin, Eileen Pan, Nassim Oufattole, Wei-Hung Weng, Hanyi Fang and Peter Szolovits. "What Disease does this Patient Have? A Large-scale Open Domain Question Answering Dataset from Medical Exams." 2020. [arXiv:2009.13081](https://arxiv.org/abs/2009.13081).
- **HealthBench:** MIT, OpenAI ([Arora et al., 2025](https://arxiv.org/abs/2505.08775)).
- **OpenAI simple-evals:** the conversation scores follow the official HealthBench scoring method from `healthbench_eval.py` (commit `652c89d0ca9d`), reimplemented in `scripts/analysis_2026-11-20.py`.

## License

My code is under the MIT License (see [LICENSE](LICENSE)). The datasets are not included in this repo. They belong to their authors and keep their own licenses.

See [REPORT.md](REPORT.md) for the full write-up.
