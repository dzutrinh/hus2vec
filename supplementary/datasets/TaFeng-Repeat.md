# TaFeng-Repeat

The data come from [Ta-Feng](https://doi.org/10.1023/B:MACH.0000035471.28235.6d), the purchases in a Taiwanese grocery store. A sequence contains the shopping days of a customer before February 1, 2001.

| | |
|:--|:--|
| Classes | Did the customer come back on or after this date? |
| Number of classes | 2, the largest one has 61.0% of the sequences |
| Sequences | 16,734 |
| Items | 21,940 |
| Itemsets per sequence | 4.6 on average |
| Items per sequence | 31.0 on average |
| Utility of an item | sales price in New Taiwan dollars |
| File | `tafeng_repeat.zip` in the folder [datasets](../../datasets/) |

## Accuracy, precision, recall and F1

![Accuracy, precision, recall and F1 of all methods on TaFeng-Repeat](../figures/TaFeng-Repeat_quality.png)

Mean and standard deviation over the ten splits. The best mean is bold. The last two columns contain the p-values of the difference from HUS2Vec (corrected resampled t-test).

| Method | Accuracy | Precision | Recall | F1 | p, accuracy | p, F1 |
|:--|--:|--:|--:|--:|--:|--:|
| HUS2Vec | 0.656 ± 0.013 | 0.635 ± 0.015 | 0.629 ± 0.015 | 0.631 ± 0.015 |  |  |
| Sqn2Vec-SIM | 0.625 ± 0.008 | 0.593 ± 0.012 | 0.562 ± 0.008 | 0.549 ± 0.010 | 0.001 | <0.001 |
| Sqn2Vec-SEP | 0.624 ± 0.007 | 0.592 ± 0.012 | 0.555 ± 0.007 | 0.536 ± 0.008 | <0.001 | <0.001 |
| Doc2Vec | 0.622 ± 0.010 | 0.588 ± 0.016 | 0.560 ± 0.010 | 0.548 ± 0.011 | <0.001 | <0.001 |
| CoLES-128 | 0.621 ± 0.011 | 0.591 ± 0.014 | 0.578 ± 0.013 | 0.577 ± 0.014 | <0.001 | <0.001 |
| CoLES-800 | 0.631 ± 0.012 | 0.604 ± 0.014 | 0.592 ± 0.013 | 0.592 ± 0.013 | 0.003 | <0.001 |
| Random Forest | 0.632 ± 0.006 | 0.602 ± 0.008 | 0.574 ± 0.007 | 0.565 ± 0.009 | 0.002 | <0.001 |
| XGBoost | 0.622 ± 0.006 | 0.590 ± 0.008 | 0.573 ± 0.007 | 0.569 ± 0.008 | <0.001 | <0.001 |
| Linear SVM | 0.583 ± 0.018 | 0.556 ± 0.018 | 0.554 ± 0.017 | 0.555 ± 0.018 | <0.001 | <0.001 |
| HUS2Vec-Size | **0.668** ± 0.009 | **0.649** ± 0.010 | **0.646** ± 0.010 | **0.647** ± 0.010 | 0.012 | 0.007 |

## Threshold selected by the elbow method

![Number of patterns for every threshold on TaFeng-Repeat](../figures/TaFeng-Repeat_elbow.png)

The curves show how many patterns there are at every threshold. The orange point is the elbow, the point farthest from the dashed line between the two ends of the curve. It gives HUS2Vec a minimum utility of 0.102% of the total utility with 38 HUSPs, and Sqn2Vec a minimum support of 0.550% of the sequences with 1,214 patterns. The HUSPs also have to occur in at least 1% of the sequences.

---

[Dunnhumby-Spend](Dunnhumby-Spend.md) · [All datasets](../README.md#datasets) · [Retail-Country](Retail-Country.md)
