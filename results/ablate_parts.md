# J2 part ablations (six sets pooled, 1,205 claims)

| Variant | Coverage | Wrong flags | Flags | Missed errors | Right when decided | Model min / 200 | Offline misses |
|---|---|---|---|---|---|---|---|
| Proposed system (P3, four tools) | 79.7% [75.8%, 83.1%] | 3.5% [1.9%, 5.2%] | 456 | 0.7% | 96.8% | 13.6 | 0 |
| No retrieval: nearest figure | 74.6% [71.1%, 77.9%] | 4.6% [2.7%, 6.5%] | 478 | 0.9% | 97.0% | 14.9 | 11 |
| Perfect retrieval (true figure, upper bound) | 81.6% [78.1%, 84.8%] | 3.0% [1.5%, 4.6%] | 470 | 0.9% | 98.1% | 13.6 | 10 |
| No re-measuring: at most 2 tool calls | 63.0% [59.2%, 66.2%] | 3.1% [1.6%, 4.9%] | 351 | 1.1% | 96.3% | 9.8 | 0 |
| No pair gate in the planner | 80.6% [76.9%, 83.9%] | 4.3% [2.6%, 6.2%] | 464 | 1.1% | 96.2% | 15.2 | 0 |
| No cap on the accept margin | 81.7% [78.3%, 84.9%] | 3.3% [1.9%, 4.9%] | 453 | 2.3% | 96.0% | 13.5 | 0 |
| Three readings per verdict instead of two | 67.6% [63.4%, 71.6%] | 2.2% [0.8%, 3.8%] | 364 | 0.5% | 97.3% | 22.6 | 0 |
