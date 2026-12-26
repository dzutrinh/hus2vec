# Retail-Value

The data come from [Online Retail II](https://doi.org/10.24432/C5CG6D), the invoices of a British online shop. A sequence contains the invoices of a customer before June 1, 2011.

| | |
|:--|:--|
| Classes | Later spending of the customer: none, low or high, where low and high are separated by the median of £650.30. |
| Number of classes | 3, the largest one has 47.1% of the sequences |
| Sequences | 4,908 |
| Items | 4,224 |
| Itemsets per sequence | 5.2 on average |
| Items per sequence | 106.3 on average |
| Utility of an item | sales value in pence |
| File | `retail2_value.zip` in the folder [datasets](../../datasets/) |

## Accuracy, precision, recall and F1

![Accuracy, precision, recall and F1 of all methods on Retail-Value](../figures/Retail-Value_quality.png)

Mean and standard deviation over the ten splits. The best mean is bold. The last two columns contain the p-values of the difference from HUS2Vec (corrected resampled t-test).

| Method | Accuracy | Precision | Recall | F1 | p, accuracy | p, F1 |
|:--|--:|--:|--:|--:|--:|--:|
| HUS2Vec | 0.621 ± 0.015 | 0.581 ± 0.022 | 0.573 ± 0.017 | 0.565 ± 0.020 |  |  |
| Sqn2Vec-SIM | 0.568 ± 0.011 | 0.513 ± 0.032 | 0.499 ± 0.013 | 0.470 ± 0.017 | <0.001 | <0.001 |
| Sqn2Vec-SEP | 0.567 ± 0.017 | 0.508 ± 0.048 | 0.494 ± 0.018 | 0.453 ± 0.021 | <0.001 | <0.001 |
| Doc2Vec | 0.566 ± 0.014 | 0.509 ± 0.022 | 0.497 ± 0.015 | 0.457 ± 0.015 | <0.001 | <0.001 |
| CoLES-128 | 0.619 ± 0.022 | 0.588 ± 0.032 | 0.571 ± 0.022 | 0.567 ± 0.024 | 0.853 | 0.826 |
| CoLES-800 | **0.633** ± 0.017 | **0.604** ± 0.022 | **0.586** ± 0.015 | **0.582** ± 0.015 | 0.033 | 0.061 |
| Random Forest | 0.598 ± 0.021 | 0.552 ± 0.023 | 0.549 ± 0.019 | 0.542 ± 0.020 | 0.024 | 0.066 |
| XGBoost | 0.597 ± 0.016 | 0.546 ± 0.016 | 0.545 ± 0.012 | 0.533 ± 0.011 | 0.002 | <0.001 |
| Linear SVM | 0.587 ± 0.011 | 0.540 ± 0.022 | 0.516 ± 0.011 | 0.503 ± 0.014 | <0.001 | <0.001 |
| HUS2Vec-Size | 0.610 ± 0.014 | 0.565 ± 0.123 | 0.541 ± 0.013 | 0.469 ± 0.012 | 0.150 | <0.001 |

## Threshold selected by the elbow method

![Number of patterns for every threshold on Retail-Value](../figures/Retail-Value_elbow.png)

The curves show how many patterns there are at every threshold. The orange point is the elbow, the point farthest from the dashed line between the two ends of the curve. It gives HUS2Vec a minimum utility of 0.148% of the total utility with 840 HUSPs, and Sqn2Vec a minimum support of 3.24% of the sequences with 1,361 patterns. The HUSPs also have to occur in at least 1% of the sequences. The sequences are the same as in [Retail-Repeat](Retail-Repeat.md), and so are the curves.

---

[Retail-Repeat](Retail-Repeat.md) · [All datasets](../README.md#datasets) · [Dunnhumby-Spend](Dunnhumby-Spend.md)
