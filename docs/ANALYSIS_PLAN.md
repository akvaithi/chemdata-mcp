# Pre-registered analysis plan

Written 2026-11-17, before any final run. Applies to `bench/questions/final_v1.yaml`
(194 questions, set SHA-256 recorded in `final_v1.manifest.json`). Changes after the final
runs start are listed at the end with a date and a reason; nothing is silently revised.

## Runs

| Run | Backend | Models | Arms | Questions | Repeats | Purpose |
|---|---|---|---|---|---|---|
| R1 (paid) | Claude API | Opus 5.5, Haiku 5.5 | A, B, C, D | core split (30) | 1 | Token, cost and latency claims |
| R1b (paid, exploratory) | Claude API | Opus 5.5, Haiku 5.5 | P, Q, C | 2 textbook questions: TB-12 (double interpolation), TB-19 (turbine, several look-ups) | 3 | Time and tokens: reading a PDF vs the MCP |
| R2 | Claude subscription (headless Claude Code) | Opus 5.5 | A, B, C, D (+ P, Q on textbook) | all 194 | 1 | Accuracy at scale |
| R3 | Local Ollama | Gemma 4 (7.5B) | A, C | all except textbook | 1 | Open-model, local-only claim |

Server version and git commit are recorded in every run record; the server is frozen for R1-R3.
Effort `high` throughout. Web search capped at 8 uses per question (as in all pilots).
R1 and R1b share a $40 budget, enforced per run: R1 `--max-usd 35` (conservative estimate $28
before prompt caching), R1b `--max-usd 5` (estimate $2.50). R1 runs first.

## Primary outcomes (decided now)

1. **Accuracy**: share of questions passing the per-question tolerance, by arm, overall and by tier.
2. **Error size**: median and 90th-percentile relative error over answered numeric questions, by arm and tier.
3. **Confident wrong answers**: a value outside tolerance with `abstain: false`, or any value on a trap.
4. **Cost per question (R1 only)**: list-price USD from API usage, including web-search fees; plus
   input/output/cache tokens and tool calls.
5. **Latency (R1, R3)**: wall-clock seconds per question. R2 latency is reported but labelled as
   including Claude Code overhead.

## Primary comparisons

- C vs B (MCP vs web), on the same questions: paired.
- C vs A (does the MCP help at all), and for R3, Gemma C vs Opus B ("free local model + tools vs
  frontier model + web").

## Statistics

- Accuracy differences between two arms on the same questions: **McNemar's exact test** on the
  discordant pairs, with the difference in accuracy and a 95% CI from a **paired bootstrap**
  (10,000 resamples of questions, seed 20261117).
- Error size: paired bootstrap of the difference in median relative error.
- Cost and latency: medians with bootstrap 95% CIs; ratios reported as ratios of means.
- Multiple comparisons: the two primary comparisons above are the confirmatory ones; everything
  else (tiers, subsets, the textbook-PDF arms P and Q) is reported as exploratory, without p-values.

## Pre-declared splits (reported separately, never merged away)

- `verified` true vs false (reference checked against a primary source).
- `mcp_overlap` true vs false (the MCP's own sources produce the reference). The headline claim
  must hold on `mcp_overlap: false` (the measured-mixture tier) to be stated without qualification.
- Source set (hard_v1, hard_v2, mixtures_v1, textbook_v1, ThermoQA).

## Exclusions and failures

- Runs that fail for infrastructure reasons (rate limit, usage limit, timeout, MCP not loaded) are
  excluded from accuracy and re-run once; persistent failures are reported as a count per arm.
- A missing ANSWER line counts as wrong (it is a model failure, not infrastructure).
- No question is removed after R1 starts. A reference later found wrong is corrected in a new set
  version, and results are reported on both versions.

## What would falsify the headline

The paper claims "domain MCP tools beat web search for engineering property data" only if C beats
B on accuracy with McNemar p < 0.05 **or** matches it (accuracy CI within ±5 points) at lower cost
and latency, and the same direction holds on `mcp_overlap: false`. Otherwise the paper reports
the result as it is (for example: "web search matches structured tools on accuracy; tools are
faster and cheaper; neither is reliable for associating mixtures").

## Changes after registration

- 2026-11-17: an optional run on TAMU AI Chat's API (Claude Opus 5) was added and then removed
  the same day, before any benchmark run on it; it is not part of the study. R1 budget set to a
  hard $40 cap.
- 2026-11-17: the textbook-PDF arms (P, Q) are dropped from R1 and from the primary comparisons.
  With 4 core questions they could not support a claim; the textbook test stays as an exploratory
  example (R2, accuracy only). Decided before any final run.
- 2026-11-17: added R1b, one paid run of the 20 textbook questions on arms P, Q and C, as an
  exploratory demonstration (no confirmatory claim). Budget split: R1 $30 cap, R1b $10 cap.
- 2026-11-17: R1b narrowed to two questions (TB-12, TB-19), 3 repeats for a stable timing, mainly for
  latency and tokens. Caps now R1 $35, R1b $5.
- 2026-12-16: R1 and R1b (the paid API runs) are dropped; the paper reports accuracy only, with
  no token or cost claims. Decided after R3 had finished and R2 was half complete (90 of 194
  questions per arm), on budget grounds, not on any result. The primary comparisons (C vs B, C vs
  A) and tests are unchanged; the headline condition becomes accuracy alone: C beats B with
  McNemar p < 0.05, or matches it (CI within ±5 points), and the same direction holds on
  `mcp_overlap: false`. Latency is reported as secondary (R3 local; R2 includes Claude Code
  overhead). R2 resumed on 2026-12-16 with Claude Code 2.1.346, which also adds the account's
  email to the model's context; it is unrelated to the questions and is noted as a harness change.
