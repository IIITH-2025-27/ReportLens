# K extras: why, where, and a matched comparison (six sets pooled unless stated)

## 1. What each wrong flag rests on

| Reader | Setting | Wrong flags | Both Qwen tools only | Qwen + other kind | No Qwen tool |
|---|---|---|---|---|---|
| Base Qwen3-VL-4B | main rule (5% pair gate) | 15 | 1 | 13 | 1 |
| LoRA v1 (918 charts) | main rule (5% pair gate) | 19 | 3 | 15 | 1 |
| LoRA v2, average of 7 | main rule (5% pair gate) | 13 | 0 | 12 | 1 |
| LoRA v2, longer training B (final) | main rule (5% pair gate) | 21 | 6 | 14 | 1 |
| Base Qwen3-VL-4B | stricter pair gate (3%) | 15 | 1 | 13 | 1 |
| LoRA v1 (918 charts) | stricter pair gate (3%) | 13 | 0 | 12 | 1 |
| LoRA v2, average of 7 | stricter pair gate (3%) | 13 | 0 | 12 | 1 |
| LoRA v2, longer training B (final) | stricter pair gate (3%) | 10 | 0 | 9 | 1 |
| Base Qwen3-VL-4B | Qwen tools never paired | 13 | 0 | 12 | 1 |
| LoRA v1 (918 charts) | Qwen tools never paired | 10 | 0 | 9 | 1 |
| LoRA v2, average of 7 | Qwen tools never paired | 10 | 0 | 9 | 1 |
| LoRA v2, longer training B (final) | Qwen tools never paired | 10 | 0 | 9 | 1 |

## 2. Per chart type (main rule)

| Reader | Chart type | Claims | Decided | Wrong flags |
|---|---|---|---|---|
| Base Qwen3-VL-4B | line | 542 | 64.0% | 7 of 183 |
| Base Qwen3-VL-4B | bar | 226 | 93.8% | 1 of 109 |
| Base Qwen3-VL-4B | grouped_bar | 344 | 89.2% | 7 of 163 |
| LoRA v1 (918 charts) | line | 542 | 69.7% | 11 of 207 |
| LoRA v1 (918 charts) | bar | 226 | 93.8% | 2 of 109 |
| LoRA v1 (918 charts) | grouped_bar | 344 | 89.5% | 6 of 164 |
| LoRA v2, average of 7 | line | 542 | 62.9% | 5 of 175 |
| LoRA v2, average of 7 | bar | 226 | 93.4% | 1 of 106 |
| LoRA v2, average of 7 | grouped_bar | 344 | 89.5% | 7 of 163 |
| LoRA v2, longer training B (final) | line | 542 | 71.6% | 13 of 213 |
| LoRA v2, longer training B (final) | bar | 226 | 94.7% | 1 of 109 |
| LoRA v2, longer training B (final) | grouped_bar | 344 | 88.7% | 7 of 164 |

## 3. Share of planted errors flagged, by size (main rule)

| Reader | 2% | 5% | 10% | 20% | 50% |
|---|---|---|---|---|---|
| Base Qwen3-VL-4B | 61% | 77% | 80% | 75% | 90% |
| LoRA v1 (918 charts) | 64% | 77% | 82% | 86% | 92% |
| LoRA v2, average of 7 | 54% | 74% | 79% | 76% | 90% |
| LoRA v2, longer training B (final) | 65% | 77% | 85% | 87% | 92% |

## 4. Matched comparison: margin level chosen on test + dev (wrong flags <= 5%), measured on the four later sets

| Reader | Pair rule | Level chosen | test + dev: decided / wrong-flag rate | Later sets: decided | Later sets: wrong flags | Later sets: missed |
|---|---|---|---|---|---|---|
| Base Qwen3-VL-4B | main rule (5% pair gate) | 0.90 | 79.7% / 3.7% | 83.0% | 24 of 326 (7.4%) | 2 of 379 |
| Base Qwen3-VL-4B | Qwen tools never paired | 0.90 | 78.0% / 3.2% | 81.4% | 19 of 319 (6.0%) | 2 of 379 |
| LoRA v1 (918 charts) | main rule (5% pair gate) | 0.95 | 79.5% / 2.6% | 83.7% | 15 of 324 (4.6%) | 4 of 379 |
| LoRA v1 (918 charts) | Qwen tools never paired | 0.90 | 77.8% / 1.3% | 80.3% | 12 of 306 (3.9%) | 2 of 379 |
| LoRA v2, average of 7 | main rule (5% pair gate) | 0.90 | 79.7% / 3.8% | 82.3% | 18 of 317 (5.7%) | 2 of 379 |
| LoRA v2, average of 7 | Qwen tools never paired | 0.90 | 78.0% / 1.3% | 80.2% | 13 of 307 (4.2%) | 2 of 379 |
| LoRA v2, longer training B (final) | main rule (5% pair gate) | 0.90 | 83.6% / 4.2% | 85.6% | 24 of 341 (7.0%) | 4 of 379 |
| LoRA v2, longer training B (final) | Qwen tools never paired | 0.90 | 78.5% / 1.3% | 79.9% | 12 of 306 (3.9%) | 2 of 379 |
