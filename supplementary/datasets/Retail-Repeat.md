# Retail-Repeat

The data come from [Online Retail II](https://doi.org/10.24432/C5CG6D), the invoices of a British online shop. A sequence contains the invoices of a customer before June 1, 2011.

| | |
|:--|:--|
| Classes | Did the customer buy again on or after this date? |
| Number of classes | 2, the largest one has 52.9% of the sequences |
| Sequences | 4,908 |
| Items | 4,224 |
| Itemsets per sequence | 5.2 on average |
| Items per sequence | 106.3 on average |
| Utility of an item | sales value in pence |
| File | `retail2_repeat.zip` in the folder [datasets](../../datasets/) |

## Accuracy, precision, recall and F1

![Accuracy, precision, recall and F1 of all methods on Retail-Repeat](../figures/Retail-Repeat_quality.png)

Mean and standard deviation over the ten splits. The best mean is bold. The last two columns contain the p-values of the difference from HUS2Vec (corrected resampled t-test).

| Method | Accuracy | Precision | Recall | F1 | p, accuracy | p, F1 |
|:--|--:|--:|--:|--:|--:|--:|
| HUS2Vec | **0.715** ± 0.015 | **0.715** ± 0.016 | **0.715** ± 0.016 | **0.715** ± 0.016 |  |  |
| Sqn2Vec-SIM | 0.658 ± 0.022 | 0.656 ± 0.022 | 0.656 ± 0.022 | 0.656 ± 0.022 | 0.002 | 0.002 |
| Sqn2Vec-SEP | 0.669 ± 0.019 | 0.668 ± 0.019 | 0.668 ± 0.019 | 0.668 ± 0.019 | 0.003 | 0.002 |
| Doc2Vec | 0.670 ± 0.020 | 0.669 ± 0.020 | 0.668 ± 0.020 | 0.669 ± 0.020 | 0.003 | 0.002 |
| CoLES-128 | 0.700 ± 0.006 | 0.699 ± 0.006 | 0.698 ± 0.006 | 0.698 ± 0.006 | 0.047 | 0.034 |
| CoLES-800 | 0.705 ± 0.019 | 0.704 ± 0.019 | 0.704 ± 0.019 | 0.704 ± 0.019 | 0.214 | 0.205 |
| Random Forest | 0.689 ± 0.015 | 0.693 ± 0.015 | 0.682 ± 0.015 | 0.682 ± 0.016 | 0.005 | 0.002 |
| XGBoost | 0.690 ± 0.019 | 0.690 ± 0.019 | 0.690 ± 0.019 | 0.689 ± 0.019 | 0.009 | 0.009 |
| Linear SVM | 0.672 ± 0.015 | 0.681 ± 0.016 | 0.677 ± 0.015 | 0.671 ± 0.015 | <0.001 | <0.001 |
| HUS2Vec-Size | 0.708 ± 0.019 | 0.708 ± 0.019 | 0.709 ± 0.019 | 0.708 ± 0.019 | 0.254 | 0.275 |

## Threshold selected by the elbow method

![Number of patterns for every threshold on Retail-Repeat](../figures/Retail-Value_elbow.png)

The curves show how many patterns there are at every threshold. The orange point is the elbow, the point farthest from the dashed line between the two ends of the curve. It gives HUS2Vec a minimum utility of 0.148% of the total utility with 840 HUSPs, and Sqn2Vec a minimum support of 3.24% of the sequences with 1,361 patterns. The HUSPs also have to occur in at least 1% of the sequences. The sequences are the same as in [Retail-Value](Retail-Value.md), and so are the curves.

---

[All datasets](../README.md#datasets) · [Retail-Value](Retail-Value.md)
