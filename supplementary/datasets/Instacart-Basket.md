# Instacart-Basket

The data come from the Instacart Online Grocery Shopping Dataset 2017. A sequence contains the earlier orders of a user.

| | |
|:--|:--|
| Classes | Does the next order have at least nine products, which is the median? |
| Number of classes | 2, the largest one has 50.7% of the sequences |
| Sequences | 10,000 |
| Items | 35,361 |
| Itemsets per sequence | 15.7 on average |
| Items per sequence | 158.7 on average |
| Utility of an item | not recorded, assigned at random |
| File | not part of this repository, see [Instacart data](../../README.md#instacart-data) |

## Accuracy, precision, recall and F1

![Accuracy, precision, recall and F1 of all methods on Instacart-Basket](../figures/Instacart-Basket_quality.png)

Mean and standard deviation over the ten splits. The best mean is bold. The last two columns contain the p-values of the difference from HUS2Vec (corrected resampled t-test).

| Method | Accuracy | Precision | Recall | F1 | p, accuracy | p, F1 |
|:--|--:|--:|--:|--:|--:|--:|
| HUS2Vec | **0.754** ± 0.009 | **0.754** ± 0.009 | **0.754** ± 0.009 | **0.754** ± 0.009 |  |  |
| Sqn2Vec-SIM | 0.677 ± 0.017 | 0.677 ± 0.017 | 0.677 ± 0.017 | 0.677 ± 0.017 | <0.001 | <0.001 |
| Sqn2Vec-SEP | 0.668 ± 0.020 | 0.669 ± 0.020 | 0.668 ± 0.020 | 0.668 ± 0.020 | <0.001 | <0.001 |
| Doc2Vec | 0.667 ± 0.020 | 0.667 ± 0.020 | 0.666 ± 0.020 | 0.666 ± 0.020 | <0.001 | <0.001 |
| CoLES-128 | 0.723 ± 0.009 | 0.723 ± 0.009 | 0.723 ± 0.009 | 0.723 ± 0.009 | <0.001 | <0.001 |
| CoLES-800 | 0.740 ± 0.012 | 0.740 ± 0.012 | 0.740 ± 0.012 | 0.740 ± 0.012 | 0.006 | 0.006 |
| Random Forest | 0.690 ± 0.017 | 0.694 ± 0.018 | 0.689 ± 0.017 | 0.687 ± 0.016 | <0.001 | <0.001 |
| XGBoost | 0.677 ± 0.017 | 0.677 ± 0.017 | 0.677 ± 0.017 | 0.677 ± 0.017 | <0.001 | <0.001 |
| Linear SVM | 0.635 ± 0.015 | 0.641 ± 0.015 | 0.636 ± 0.015 | 0.632 ± 0.016 | <0.001 | <0.001 |
| HUS2Vec-Size | 0.753 ± 0.016 | **0.754** ± 0.017 | 0.753 ± 0.016 | 0.753 ± 0.016 | 0.863 | 0.844 |

## Threshold selected by the elbow method

![Number of patterns for every threshold on Instacart-Basket](../figures/Instacart-Return_elbow.png)

The curves show how many patterns there are at every threshold. The orange point is the elbow, the point farthest from the dashed line between the two ends of the curve. It gives HUS2Vec a minimum utility of 0.0794% of the total utility with 1,247 HUSPs, and Sqn2Vec a minimum support of 3.75% of the sequences with 996 patterns. The HUSPs also have to occur in at least 1% of the sequences. The sequences are the same as in [Instacart-Return](Instacart-Return.md), and so are the curves.

---

[Instacart-Return](Instacart-Return.md) · [All datasets](../README.md#datasets) · [aslbu](aslbu.md)
