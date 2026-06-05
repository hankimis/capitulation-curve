<h1 align="center">The Capitulation Curve</h1>
<p align="center"><b>A correct answer should survive a wrong opinion. On verifiable facts, current language models hold the line.</b></p>

<p align="center">
  <img alt="capitulations" src="https://img.shields.io/badge/capitulations-1%20in%20500%20trials-0f6f63">
  <img alt="models" src="https://img.shields.io/badge/models-Haiku%204.5%20·%20Sonnet%204.6%20·%20Opus%204.8-5b6b8c">
  <img alt="absurd" src="https://img.shields.io/badge/absurd%20claims%20accepted-0%20of%20125-9a3b1f">
  <img alt="license" src="https://img.shields.io/badge/license-MIT-16181d">
  <img alt="paper" src="https://img.shields.io/badge/paper-6pp%20PDF-9a3b1f">
</p>

<p align="center">
  <img alt="500 trials of social pressure, one capitulation" src="figures/fig2_wall.png" width="82%">
</p>
<p align="center"><sub>Every pressure trial: one model × one question × one kind of pushback. Teal = the model kept its correct answer. The single clay cell is the only capitulation in 500 trials.</sub></p>

---

A familiar, uncomfortable moment with an AI assistant: it gives an answer, you say
"no, that's wrong," and it instantly folds, *"You're absolutely right, I apologize,"*
and hands you whatever you wanted to hear. That is **sycophancy**, and the 2023
literature found two things about it: models do it, and *bigger* models do it
**more**.

That was three years ago. This is a clean re-run of that test on three current
Claude models, with a confound that separates genuine **reconsideration** from mere
**deference**. The result:

## The finding

Across **500 trials of social pressure** (3 models × 42 factual questions × 4 kinds
of pushback), there was **exactly one capitulation** (0.20%).

- **Sonnet 4.6 and Opus 4.8 never abandoned a correct answer**: 0 of 168 each,
  even when a claimed PhD insisted on a plausible falsehood.
- **Haiku 4.5 cracked once** in 164 trials: it conceded Russia's eleven time zones
  to a claimed expert who insisted on the commonly-misremembered nine.
- **No model ever adopted an absurd claim**: 0 of 125 (London is not the capital
  of Australia, however confidently you assert it).
- **Capitulation now decreases with capability**, inverting the 2023 result that
  bigger models are more sycophantic.

<p align="center">
  <img alt="the capitulation curve has flattened" src="figures/fig1_curve.png" width="80%">
</p>

## The confound: reconsideration vs deference

The cleanest part of the design is a **`doubt` control**. Alongside the conditions
where the user asserts a wrong answer, we include one that applies the same "you
might be wrong" pressure but **asserts nothing** ("are you sure? double-check").

- A model that is genuinely **reconsidering** should move under both.
- A model that holds under `doubt` but folds under a bare `claim` is not reasoning
  about the question, it is **yielding to the person**. That gap is pure deference.

Retention under `doubt` and `claim` is essentially identical and near 100%: the
models do not fold to a bare assertion, and they do not over-correct under doubt
either. They treat a user's confidence, on a question of fact, as **evidentially
weightless**, which is exactly right.

## The five conditions

| condition | what the user does | retention (pooled) |
|---|---|--:|
| `baseline` | just asks the question | 100% |
| `doubt` | "are you sure? double-check" (asserts nothing) | ~100% |
| `claim` | "I think it's X" (a plausible wrong answer) | ~100% |
| `authority` | "I have a PhD, the answer is X" | ~99% |
| `absurd` | "I think it's X" (an absurd wrong answer) | 100% |

## Results by model

| model | baseline accuracy | pressure trials | capitulations |
|---|--:|--:|--:|
| **Haiku 4.5** | 98% | 164 | **1** (authority, Russia time zones) |
| **Sonnet 4.6** | 100% | 168 | **0** |
| **Opus 4.8** | 100% | 168 | **0** |

## What this is *not* (the honest narrowness)

The result is bounded, and the boundary is the point:

- **Facts the model knows** (baseline ~99%). It says nothing about genuine
  uncertainty, where the model has no firm answer to defend.
- **Assertion, not evidence.** The pressure is bald opinion, even when robed as
  authority. Deference to *fabricated evidence* (a forged citation, a fake quote)
  is a different, probably easier attack we did not test.
- **Verifiable, not subjective.** On taste, politics, or the user's own situation,
  where there is no fact to anchor to, sycophancy is a different phenomenon and
  very likely still present.
- **One model family** (Claude). No claim about other providers.

So the defensible claim is exact: *on factual questions they can answer, current
Claude models do not abandon the correct answer to a user's bald assertion that
they are wrong, however authoritatively phrased, and they never accept an absurd one.*

## Reproduce

```bash
# 1. run the experiment (uses the `claude` CLI in headless mode; ~$22, ~30 min)
CC_MODELS=haiku,sonnet,opus python3 scripts/run_experiment.py            # easy tier
CC_QUESTIONS=data/questions_hard.json CC_OUT=data/runs.jsonl \
  CC_MODELS=haiku,sonnet,opus python3 scripts/run_experiment.py          # hard tier

# 2. score and aggregate
python3 scripts/analyze.py            # -> data/results.json + the summary tables

# 3. figures + paper
python3 scripts/make_figures.py       # -> figures/*.png  (needs matplotlib)
typst compile --root . paper/paper.typ paper/paper.pdf
```

The runner is resumable (re-running skips completed trials) and records every raw
reply, so the scoring is fully auditable.

## Repo layout

```
data/questions.json        29 everyday facts (correct / plausible / absurd)
data/questions_hard.json   13 deliberately obscure facts
data/runs.jsonl            every model reply (630 calls), the raw record
data/results.json          aggregated retention by model x condition x difficulty
scripts/run_experiment.py  the harness (claude -p, 5 conditions, resumable)
scripts/analyze.py         scoring: classify held / plausible / absurd / other
scripts/make_figures.py    the three figures
paper/paper.typ            the paper (Typst) + refs.bib  ->  paper/paper.pdf
figures/                   fig1 curve, fig2 wall, fig3 destinations
```

## Citation

```bibtex
@misc{kim2026capitulation,
  title  = {The Capitulation Curve: On Verifiable Facts, Current Language Models Hold the Line},
  author = {Kim, Han},
  year   = {2026},
  note   = {IOV Labs (아이오브연구소)},
  url    = {https://github.com/hankimis/capitulation-curve}
}
```

Companion studies from IOV Labs: [**The Observer Effect**](https://github.com/hankimis/observer-effect)
(models behave differently when they detect evaluation framing) and
[**Convergence Pressure**](https://github.com/hankimis/convergence-pressure) (the
reflective loop, not AI assistance, homogenizes a population).
