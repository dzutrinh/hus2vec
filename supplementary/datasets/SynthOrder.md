# SynthOrder

Generated like Synth, but the patterns of the three classes consist of the same itemsets and differ only in their order.

| | |
|:--|:--|
| Classes | Class whose patterns were inserted. |
| Number of classes | 3, the largest one has 33.3% of the sequences |
| Sequences | 3,000 |
| Items | 300 |
| Itemsets per sequence | 8.1 on average |
| Items per sequence | 27.3 on average |
| Utility of an item | generated |
| File | `synthorder.zip` in the folder [datasets](../../datasets/) |

## Accuracy, precision, recall and F1

![Accuracy, precision, recall and F1 of all methods on SynthOrder](../figures/SynthOrder_quality.png)

Mean and standard deviation over the ten splits. The best mean is bold. The last two columns contain the p-values of the difference from HUS2Vec (corrected resampled t-test).

| Method | Accuracy | Precision | Recall | F1 | p, accuracy | p, F1 |
|:--|--:|--:|--:|--:|--:|--:|
| HUS2Vec | **0.727** ± 0.029 | **0.729** ± 0.029 | **0.727** ± 0.029 | **0.727** ± 0.029 |  |  |
| Sqn2Vec-SIM | 0.551 ± 0.022 | 0.551 ± 0.022 | 0.551 ± 0.022 | 0.549 ± 0.022 | <0.001 | <0.001 |
| Sqn2Vec-SEP | 0.524 ± 0.028 | 0.524 ± 0.028 | 0.524 ± 0.028 | 0.523 ± 0.028 | <0.001 | <0.001 |
| Doc2Vec | 0.345 ± 0.026 | 0.345 ± 0.026 | 0.345 ± 0.026 | 0.344 ± 0.026 | <0.001 | <0.001 |
| CoLES-128 | 0.395 ± 0.023 | 0.395 ± 0.022 | 0.395 ± 0.023 | 0.394 ± 0.023 | <0.001 | <0.001 |
| CoLES-800 | 0.382 ± 0.020 | 0.383 ± 0.021 | 0.382 ± 0.020 | 0.382 ± 0.020 | <0.001 | <0.001 |
| Random Forest | 0.334 ± 0.032 | 0.334 ± 0.032 | 0.334 ± 0.032 | 0.333 ± 0.032 | <0.001 | <0.001 |
| XGBoost | 0.317 ± 0.026 | 0.318 ± 0.026 | 0.317 ± 0.026 | 0.317 ± 0.026 | <0.001 | <0.001 |
| Linear SVM | 0.320 ± 0.031 | 0.320 ± 0.031 | 0.320 ± 0.031 | 0.320 ± 0.031 | <0.001 | <0.001 |
| HUS2Vec-Size | 0.345 ± 0.025 | 0.346 ± 0.025 | 0.345 ± 0.025 | 0.344 ± 0.025 | <0.001 | <0.001 |

## Threshold selected by the elbow method

![Number of patterns for every threshold on SynthOrder](../figures/SynthOrder_elbow.png)

The curves show how many patterns there are at every threshold. The orange point is the elbow, the point farthest from the dashed line between the two ends of the curve. It gives HUS2Vec a minimum utility of 0.192% of the total utility with 614 HUSPs, and Sqn2Vec a minimum support of 1.30% of the sequences with 567 patterns.

---

[SynthHard](SynthHard.md) · [All datasets](../README.md#datasets)
