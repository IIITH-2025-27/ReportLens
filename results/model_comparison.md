# Base model vs fine-tuned models inside the checker (run log K, 20 Nov 2026)

## 1. The question

Fine-tuning gave a better chart reader. But in one test (C10) the checker made **more** wrong flags with it, and in a
later test (C11) it made **fewer**. Both are true. They used **different checker rules**. This report puts every
reader under every rule, on the same claims, so the two results can be seen side by side.

## 2. What the numbers mean

| Measure | Meaning | Better when |
|---|---|---|
| **Decided** | share of claims the checker answered itself (accepted, flagged, or "no figure"); the rest go to the TA | higher |
| **Wrong flags** | flags on sentences that were actually correct (a false accusation) | lower |
| **Wrong-flag rate** | wrong flags ÷ all flags | lower (target ≤ 5–10%) |
| **Missed errors** | real errors the checker accepted as correct (out of 569) | lower |
| **Right when decided** | share of the checker's own answers that were right | higher |
| **Caught 2% errors** | share of the smallest planted errors (2% of the axis) that were flagged | higher |

All numbers: the six evaluation sets pooled (1,205 claims, 120 reports), unless a row says `final`.
Same claims, same figures, same parser for every row. Only the chart reader and the checker rule change.

## 3. What was compared

**Four chart readers** (only the table-reading tool `vlm_table` changes; each has its own calibration and tool profile,
fitted on the same calibration charts):

| Reader | What it is |
|---|---|
| Base | Qwen3-VL-4B, no fine-tuning |
| LoRA v1 | first fine-tuning, 918 charts on the laptop |
| LoRA avg-7 | 7 adapters trained in parallel on separate data (21,167 charts in all), averaged into one |
| LoRA B (final) | one adapter trained longer (about 6,450 charts), restarted from a checkpoint |

**Three checker rules for pairing tools** (the planner needs two tools that confirm each other):

| Rule | What it allows |
|---|---|
| Main rule (5% gate) | any two tools may confirm each other if, on the calibration charts, they agreed on the same wrong value ≤ 5% of the time. This is the rule of the main system |
| Stricter gate (3%) | the same with ≤ 3% |
| Never paired | the two Qwen-based tools (table reader and crop reader) may never confirm each other; a Qwen reading must be confirmed by OCR or DePlot |

## 4. Main result

| Reader | Rule | Decided | Wrong flags | Wrong-flag rate | Missed errors | Right when decided | `final`: decided / wrong flags |
|---|---|---|---|---|---|---|---|
| **Base** | **main rule** (current system) | **79.6%** | **15 of 455** | **3.3%** | **4** | **96.9%** | **84.9% / 5 of 89** |
| LoRA v1 | main rule | 82.2% | 19 of 480 | 4.0% | 6 | 96.4% | 86.8% / 4 of 92 |
| LoRA avg-7 | main rule | 79.1% | 13 of 444 | 2.9% | 5 | 97.0% | 83.9% / 3 of 86 |
| LoRA B | main rule (C10) | 83.0% | 21 of 486 | 4.3% | 8 | 96.0% | 86.8% / 6 of 93 |
| Base | stricter gate | 79.6% | 15 of 455 | 3.3% | 4 | 96.9% | 84.9% / 5 of 89 |
| LoRA v1 | stricter gate | 79.2% | 13 of 450 | 2.9% | 4 | 97.1% | 84.4% / 3 of 87 |
| LoRA avg-7 | stricter gate | 78.8% | 13 of 442 | 2.9% | 5 | 96.9% | 83.9% / 3 of 86 |
| LoRA B | stricter gate | 77.7% | 10 of 437 | 2.3% | 3 | 97.4% | 83.4% / 4 of 86 |
| Base | never paired | 78.0% | 13 of 447 | 2.9% | 5 | 96.9% | 83.9% / 4 of 87 |
| LoRA v1 | never paired | 77.7% | 10 of 436 | 2.3% | 4 | 97.3% | 82.9% / 3 of 85 |
| LoRA avg-7 | never paired | 77.3% | 10 of 431 | 2.3% | 4 | 97.3% | 82.9% / 3 of 85 |
| LoRA B | never paired (C11) | 77.6% | 10 of 436 | 2.3% | 3 | 97.4% | 83.4% / 4 of 86 |

**How to read it**

- **Under the main rule**, the two strongest fine-tuned readers (v1, B) decide 3 points more claims but make more wrong
  flags (19 and 21 against 15) and miss more errors. This is the C10 result.
- **Once the two Qwen tools cannot confirm each other** (stricter gate for B, or never paired), every fine-tuned reader
  makes **10 wrong flags** against 13–15 for the base model, misses 3–4 errors, and decides about 77–78%. This is the
  C11 result.
- So the wrong-flag rate did not "go down by itself". It went down because the rule changed. The rule decides whether
  the better reader is used safely.

## 5. Why: what the wrong flags rest on

| Reader | Rule | Wrong flags | … that used **both** Qwen tools |
|---|---|---|---|
| Base | main rule | 15 | 2 |
| LoRA v1 | main rule | 19 | 11 |
| LoRA avg-7 | main rule | 13 | 4 |
| LoRA B | main rule | 21 | 13 |
| any reader | stricter gate (B) / never paired | 10–13 | 0 |

Fine-tuning made the table reader agree with the crop reader more often. Both are the same Qwen model, so they also
agree on the **same wrong values** more often, just under the 5% gate, and the planner starts trusting that pair. The
avg-7 adapter stayed above the gate on most charts, so it was rarely paired, which is why it does not show the problem.

## 6. A fair head-to-head test (the proposal's main measure)

Each reader and rule may pick its flag margin (90th, 95th or 97.5th percentile) on `test` + `dev` only, as the setting
that decides the most claims with wrong flags ≤ 5%. It is then measured on the four sets that played no part in the
choice (`holdout`, `holdout2`, `holdout3`, `final`; 379 real errors).

| Reader | Rule | Margin chosen | Later sets: decided | Later sets: wrong-flag rate | Holds the 5% target? |
|---|---|---|---|---|---|
| Base | main rule | 90th | 83.0% | 7.4% (24 of 326) | no |
| Base | never paired | 90th | 81.4% | 6.0% (19 of 319) | no |
| LoRA v1 | main rule | 95th | 83.7% | 4.6% (15 of 324) | yes |
| LoRA v1 | never paired | 90th | 80.3% | 3.9% (12 of 306) | yes |
| LoRA avg-7 | main rule | 90th | 82.3% | 5.7% (18 of 317) | no |
| LoRA avg-7 | never paired | 90th | 80.2% | 4.2% (13 of 307) | yes |
| LoRA B | main rule | 90th | 85.6% | 7.0% (24 of 341) | no |
| LoRA B | never paired | 90th | 79.9% | 3.9% (12 of 306) | yes |

When each setup is tuned the same way and judged on unseen sets, **only fine-tuned readers with the Qwen pair blocked
(and v1 at its own choice) keep wrong flags under 5%**. The base model drifts to 6–7%.

## 7. Trade-off: a wider or narrower flag margin

Flag margin at the 90th / 95th / 97.5th percentile (main rule): wider margin = fewer flags = fewer wrong flags, but
fewer claims decided and fewer small errors caught.

| Reader | 90th: decided / wrong-flag rate | 95th (default) | 97.5th |
|---|---|---|---|
| Base | 81.9% / 6.2% | 79.6% / 3.3% | 76.8% / 2.1% |
| LoRA v1 | 84.7% / 5.9% | 82.2% / 4.0% | 80.2% / 2.2% |
| LoRA avg-7 | 81.4% / 5.1% | 79.1% / 2.9% | 76.8% / 2.2% |
| LoRA B | 84.9% / 6.1% | 83.0% / 4.3% | 80.9% / 3.1% |

At every margin, LoRA v1 and B decide 3–4 points more than the base model, at a similar wrong-flag rate.

## 8. Where the difference is

- **Line charts** carry the whole effect. Base decides 64.0% of line-chart claims (7 wrong flags), LoRA B 71.6% (13).
  Bar and grouped-bar charts are almost identical for every reader (89–95% decided).
- **Small errors**: under the main rule, the share of 2% errors flagged is 61% (base), 64% (v1), 54% (avg-7), 65% (B);
  of 20% errors 75%, 86%, 76%, 87%.

## 9. Conclusions

1. **Fine-tuning makes a better reader** (88% of chart values returned against 68%, half the median error).
2. **Inside the checker, the rule matters more than the reader.** With the main rule, the better reader decides more
   but makes more wrong flags (15 → 21). With the Qwen pair blocked, every fine-tuned reader makes fewer wrong flags
   than the base model (13 → 10) and misses fewer errors, at 1–2 points lower coverage than the current system.
3. **Under a fair, tuned-then-tested comparison**, fine-tuned readers with the Qwen pair blocked are the only setups
   that stay under the 5% wrong-flag target on unseen sets.
4. **The best single setup for safety**: LoRA B (or v1) with the Qwen pair blocked, 77.6% decided, 2.3% wrong flags,
   3 missed errors. **The best for coverage at about the current safety**: the current system (base, main rule),
   79.6% decided, 3.3% wrong flags.
5. The project's main lesson, measured again: two readers confirm each other only if they make different mistakes.

## 10. Caveats

- Small counts: 10 vs 15 wrong flags. The paired 95% intervals against the current system for "fine-tuned + never
  paired" are −10 to −1 wrong flags (a real reduction) and −3.2 to −0.9 points of coverage (a real cost).
- The rules and margins compared here were fixed before these runs, nothing was chosen on `final`, except that the
  never-pair idea itself came from looking at C10's wrong flags (all six sets).
- Readings: base, v1 and B replayed from saved readings; avg-7 and one B setting were completed live (0 missing
  readings in every row).
- Full tables with intervals: `results/reader_matrix.md`, `results/reader_matrix_extra.md`. Scripts:
  `scripts/reader_matrix.py`, `scripts/reader_matrix_extra.py`. Runs: `runs/reader_matrix/`.
