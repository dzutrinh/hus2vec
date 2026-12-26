# Dunnhumby-Kids

The data come from [The Complete Journey](https://github.com/bradleyboehmke/completejourney) by dunnhumby, the purchases of 2,469 households in grocery stores within one year. A sequence contains the baskets of a household within one year.

| | |
|:--|:--|
| Classes | Households with and without children. |
| Number of classes | 2, the largest one has 64.0% of the sequences |
| Sequences | 801 |
| Items | 52,182 |
| Itemsets per sequence | 101.8 on average |
| Items per sequence | 1,026.6 on average |
| Utility of an item | sales value in US cents |
| File | `dunnhumby_kids.zip` in the folder [datasets](../../datasets/) |

## Accuracy, precision, recall and F1

![Accuracy, precision, recall and F1 of all methods on Dunnhumby-Kids](../figures/Dunnhumby-Kids_quality.png)

Mean and standard deviation over the ten splits. The best mean is bold. The last two columns contain the p-values of the difference from HUS2Vec (corrected resampled t-test).

| Method | Accuracy | Precision | Recall | F1 | p, accuracy | p, F1 |
|:--|--:|--:|--:|--:|--:|--:|
| HUS2Vec | 0.663 ± 0.041 | 0.625 ± 0.064 | 0.592 ± 0.046 | 0.590 ± 0.055 |  |  |
| Sqn2Vec-SIM | **0.676** ± 0.063 | **0.650** ± 0.077 | **0.640** ± 0.065 | **0.643** ± 0.068 | 0.621 | 0.106 |
| Sqn2Vec-SEP | 0.675 ± 0.049 | 0.645 ± 0.062 | 0.630 ± 0.053 | 0.632 ± 0.055 | 0.636 | 0.169 |
| Doc2Vec | 0.671 ± 0.051 | 0.641 ± 0.059 | 0.634 ± 0.058 | 0.635 ± 0.060 | 0.748 | 0.165 |
| CoLES-128 | 0.629 ± 0.038 | 0.574 ± 0.061 | 0.552 ± 0.042 | 0.542 ± 0.050 | 0.011 | 0.005 |
| CoLES-800 | 0.664 ± 0.037 | 0.630 ± 0.079 | 0.582 ± 0.042 | 0.572 ± 0.055 | 0.955 | 0.560 |
| Random Forest | 0.671 ± 0.055 | 0.636 ± 0.077 | 0.605 ± 0.063 | 0.605 ± 0.071 | 0.557 | 0.528 |
| XGBoost | 0.629 ± 0.043 | 0.576 ± 0.071 | 0.548 ± 0.045 | 0.536 ± 0.051 | 0.093 | 0.053 |
| Linear SVM | 0.646 ± 0.032 | 0.609 ± 0.062 | 0.567 ± 0.027 | 0.558 ± 0.030 | 0.337 | 0.248 |
| HUS2Vec-Size | 0.641 ± 0.008 | 0.420 ± 0.213 | 0.505 ± 0.012 | 0.400 ± 0.024 | 0.318 | <0.001 |

## Threshold selected by the elbow method

![Number of patterns for every threshold on Dunnhumby-Kids](../figures/Dunnhumby-Age_elbow.png)

The curves show how many patterns there are at every threshold. The orange point is the elbow, the point farthest from the dashed line between the two ends of the curve. It gives HUS2Vec a minimum utility of 0.159% of the total utility with 1,594 HUSPs, and Sqn2Vec a minimum support of 14.4% of the sequences with 1,156 patterns. The HUSPs also have to occur in at least 1% of the sequences. The sequences are the same as in [Dunnhumby-Age](Dunnhumby-Age.md) and [Dunnhumby-Income](Dunnhumby-Income.md), and so are the curves.

---

[Dunnhumby-Income](Dunnhumby-Income.md) · [All datasets](../README.md#datasets) · [Instacart-Return](Instacart-Return.md)
