# K reader x setting matrix (six sets pooled, 1,205 claims)

| Reader | Checker setting | Decided | Wrong flags | Wrong-flag rate | Missed errors | Right when decided | Caught 2% errors | Model min / 200 | vs base, main rule: decided / wrong flags / missed (95% CI) |
|---|---|---|---|---|---|---|---|---|---|
| Base Qwen3-VL-4B | main rule (5% pair gate) | 79.6% | 15 of 455 | 3.3% | 4 of 569 | 96.9% | 61% | 16.3 | reference |
| LoRA v1 (918 charts) | main rule (5% pair gate) | 82.2% | 19 of 480 | 4.0% | 6 of 569 | 96.4% | 64% | 22.0 | +1.2%..+4.0% / -3..+11 / +0..+5 |
| LoRA v2, average of 7 | main rule (5% pair gate) | 79.1% | 13 of 444 | 2.9% | 5 of 569 | 97.0% | 54% | 16.7 | -1.4%..+0.3% / -7..+3 / +0..+3 |
| LoRA v2, longer training B (final) | main rule (5% pair gate) | 83.0% | 21 of 486 | 4.3% | 8 of 569 | 96.0% | 65% | 21.8 | +2.0%..+5.0% / -1..+13 / +0..+9 |
| Base Qwen3-VL-4B | stricter pair gate (3%) | 79.6% | 15 of 455 | 3.3% | 4 of 569 | 96.9% | 61% | 16.3 | +0.0%..+0.0% / +0..+0 / +0..+0 |
| LoRA v1 (918 charts) | stricter pair gate (3%) | 79.2% | 13 of 450 | 2.9% | 4 of 569 | 97.1% | 60% | 16.7 | -1.3%..+0.4% / -8..+3 / -3..+3 |
| LoRA v2, average of 7 | stricter pair gate (3%) | 78.8% | 13 of 442 | 2.9% | 5 of 569 | 96.9% | 52% | 16.5 | -1.6%..+0.2% / -7..+3 / +0..+3 |
| LoRA v2, longer training B (final) | stricter pair gate (3%) | 77.7% | 10 of 437 | 2.3% | 3 of 569 | 97.4% | 52% | 15.1 | -3.1%..-0.8% / -10..-1 / -3..+0 |
| Base Qwen3-VL-4B | Qwen tools never paired | 78.0% | 13 of 447 | 2.9% | 5 of 569 | 96.9% | 60% | 14.8 | -2.5%..-0.8% / -5..+0 / +0..+3 |
| LoRA v1 (918 charts) | Qwen tools never paired | 77.7% | 10 of 436 | 2.3% | 4 of 569 | 97.3% | 53% | 15.2 | -3.0%..-0.9% / -10..-1 / -3..+3 |
| LoRA v2, average of 7 | Qwen tools never paired | 77.3% | 10 of 431 | 2.3% | 4 of 569 | 97.3% | 49% | 14.9 | -3.5%..-1.2% / -10..-1 / +0..+0 |
| LoRA v2, longer training B (final) | Qwen tools never paired | 77.6% | 10 of 436 | 2.3% | 3 of 569 | 97.4% | 52% | 15.0 | -3.2%..-0.9% / -10..-1 / -3..+0 |
| Base Qwen3-VL-4B | main rule, flag margin 90th pct | 81.9% | 30 of 487 | 6.2% | 4 of 569 | 95.4% | 69% | 16.0 | +1.4%..+3.3% / +8..+24 / -3..+3 |
| LoRA v1 (918 charts) | main rule, flag margin 90th pct | 84.7% | 30 of 511 | 5.9% | 6 of 569 | 95.4% | 74% | 21.5 | +3.7%..+6.7% / +6..+25 / +0..+5 |
| LoRA v2, average of 7 | main rule, flag margin 90th pct | 81.4% | 24 of 474 | 5.1% | 4 of 569 | 96.0% | 66% | 16.2 | +1.0%..+2.8% / +2..+17 / -3..+3 |
| LoRA v2, longer training B (final) | main rule, flag margin 90th pct | 84.9% | 31 of 509 | 6.1% | 8 of 569 | 95.1% | 70% | 21.2 | +3.8%..+7.0% / +7..+26 / +0..+9 |
| Base Qwen3-VL-4B | main rule, flag margin 97.5th pct | 76.8% | 9 of 423 | 2.1% | 4 of 569 | 97.4% | 44% | 17.2 | -3.8%..-1.8% / -11..-2 / +0..+0 |
| LoRA v1 (918 charts) | main rule, flag margin 97.5th pct | 80.2% | 10 of 455 | 2.2% | 6 of 569 | 97.2% | 56% | 23.4 | -0.9%..+2.1% / -11..+0 / +0..+5 |
| LoRA v2, average of 7 | main rule, flag margin 97.5th pct | 76.8% | 9 of 417 | 2.2% | 5 of 569 | 97.3% | 37% | 18.2 | -4.0%..-1.4% / -12..-1 / +0..+3 |
| LoRA v2, longer training B (final) | main rule, flag margin 97.5th pct | 80.9% | 14 of 459 | 3.1% | 9 of 569 | 96.5% | 58% | 23.1 | -0.2%..+2.8% / -8..+6 / +0..+10 |
| Base Qwen3-VL-4B | never paired, 90th pct | 80.2% | 24 of 475 | 5.1% | 4 of 569 | 96.0% | 66% | 14.8 | -0.4%..+1.7% / +2..+17 / -3..+3 |
| LoRA v1 (918 charts) | never paired, 90th pct | 79.4% | 14 of 457 | 3.1% | 4 of 569 | 97.0% | 62% | 15.0 | -1.2%..+0.8% / -5..+2 / -3..+3 |
| LoRA v2, average of 7 | never paired, 90th pct | 79.4% | 15 of 458 | 3.3% | 3 of 569 | 97.0% | 63% | 14.8 | -1.3%..+0.9% / -4..+4 / -3..+0 |
| LoRA v2, longer training B (final) | never paired, 90th pct | 79.4% | 14 of 458 | 3.1% | 3 of 569 | 97.1% | 62% | 14.9 | -1.3%..+0.9% / -5..+2 / -3..+0 |
| Base Qwen3-VL-4B | never paired, 97.5th pct | 74.9% | 8 of 410 | 2.0% | 5 of 569 | 97.3% | 39% | 15.1 | -6.0%..-3.5% / -13..-3 / +0..+3 |
| LoRA v1 (918 charts) | never paired, 97.5th pct | 75.4% | 7 of 408 | 1.7% | 4 of 569 | 97.6% | 39% | 15.9 | -5.6%..-2.9% / -14..-3 / -3..+3 |
| LoRA v2, average of 7 | never paired, 97.5th pct | 73.6% | 7 of 387 | 1.8% | 4 of 569 | 97.5% | 20% | 15.5 | -7.6%..-4.4% / -14..-3 / +0..+0 |
| LoRA v2, longer training B (final) | never paired, 97.5th pct | 74.9% | 8 of 403 | 2.0% | 3 of 569 | 97.6% | 29% | 15.3 | -6.2%..-3.3% / -13..-3 / -3..+0 |
