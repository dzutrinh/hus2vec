# Instacart-Return

The data come from the Instacart Online Grocery Shopping Dataset 2017. A sequence contains the earlier orders of a user.

| | |
|:--|:--|
| Classes | Did the next order follow within seven days? |
| Number of classes | 2, the largest one has 71.1% of the sequences |
| Sequences | 10,000 |
| Items | 35,361 |
| Itemsets per sequence | 15.7 on average |
| Items per sequence | 158.7 on average |
| Utility of an item | not recorded, assigned at random |
| File | not part of this repository, see [Instacart data](../../README.md#instacart-data) |

## Accuracy, precision, recall and F1

![Accuracy, precision, recall and F1 of all methods on Instacart-Return](../figures/Instacart-Return_quality.png)

Mean and standard deviation over the ten splits. The best mean is bold. The last two columns contain the p-values of the difference from HUS2Vec (corrected resampled t-test).

| Method | Accuracy | Precision | Recall | F1 | p, accuracy | p, F1 |
|:--|--:|--:|--:|--:|--:|--:|
| HUS2Vec | 0.750 ± 0.009 | 0.705 ± 0.021 | **0.618** ± 0.013 | **0.627** ± 0.015 |  |  |
| Sqn2Vec-SIM | 0.726 ± 0.012 | 0.670 ± 0.044 | 0.557 ± 0.016 | 0.539 ± 0.023 | 0.001 | <0.001 |
| Sqn2Vec-SEP | 0.718 ± 0.006 | 0.644 ± 0.025 | 0.540 ± 0.010 | 0.511 ± 0.017 | <0.001 | <0.001 |
| Doc2Vec | 0.726 ± 0.005 | 0.667 ± 0.017 | 0.560 ± 0.007 | 0.546 ± 0.011 | <0.001 | <0.001 |
| CoLES-128 | 0.737 ± 0.012 | 0.680 ± 0.027 | 0.595 ± 0.015 | 0.598 ± 0.019 | 0.042 | 0.006 |
| CoLES-800 | 0.744 ± 0.008 | 0.700 ± 0.020 | 0.601 ± 0.011 | 0.606 ± 0.015 | 0.094 | 0.001 |
| Random Forest | 0.737 ± 0.007 | 0.677 ± 0.016 | 0.602 ± 0.011 | 0.607 ± 0.014 | 0.015 | 0.016 |
| XGBoost | 0.730 ± 0.011 | 0.664 ± 0.027 | 0.586 ± 0.013 | 0.587 ± 0.016 | 0.001 | <0.001 |
| Linear SVM | 0.718 ± 0.007 | 0.638 ± 0.014 | 0.582 ± 0.009 | 0.584 ± 0.010 | <0.001 | 0.002 |
| HUS2Vec-Size | **0.755** ± 0.007 | **0.733** ± 0.017 | 0.610 ± 0.012 | 0.616 ± 0.016 | 0.132 | 0.035 |

## Threshold selected by the elbow method

![Number of patterns for every threshold on Instacart-Return](../figures/Instacart-Return_elbow.png)

The curves show how many patterns there are at every threshold. The orange point is the elbow, the point farthest from the dashed line between the two ends of the curve. It gives HUS2Vec a minimum utility of 0.0794% of the total utility with 1,247 HUSPs, and Sqn2Vec a minimum support of 3.75% of the sequences with 996 patterns. The HUSPs also have to occur in at least 1% of the sequences. The sequences are the same as in [Instacart-Basket](Instacart-Basket.md), and so are the curves.

---

[Dunnhumby-Kids](Dunnhumby-Kids.md) · [All datasets](../README.md#datasets) · [Instacart-Basket](Instacart-Basket.md)
