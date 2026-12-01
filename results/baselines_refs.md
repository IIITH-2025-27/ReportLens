# J3 baselines from the proposal's references (held-out `final`, 205 claims, same Qwen3-VL-4B, same claims and figures)

| Baseline | Source | Decided | Wrong flags | Flags | Missed errors | Right when decided |
|---|---|---|---|---|---|---|
| B6 DePlot table + LLM | [6] Liu et al. 2023 | 100% | 25.4% | 118 | 15.4% | 77.6% |
| B6q Qwen table + LLM | variant of [6] | 100% | 31.0% | 126 | 16.3% | 72.7% |
| B7 self-ensembling (4 crop samples at T 0.7, fixed factor 2 as B5) | [5] Berkane et al. 2026 | 93.7% | 14.0% | 114 | 1.0% | 91.1% |
| B8 step-by-step reasoning, majority of 5 | [4] Verma & Mishra 2026, [7] Wang et al. 2023 | 100% | 6.9% | 72 | 35.6% | 79.5% |
| *Existing: B1 direct* | | 100% | 23.3% | 60 | 55.8% | 64.9% |
| *Existing: B5 four tools, fixed factor 2* | | 83.4% | 4.7% | | 0.0% | |
| *Proposed system (P3)* | | 84.9% | 5.6% | 89 | 1.0% | 96.6% |

B7 vs B5 isolates the readers: four samples of one model vs four different tools, same fixed-factor rule.
Script: scripts/baselines_refs.py; traces in runs/local/fin_final_all_tools/B6.jsonl, B6q, B7, B8.
