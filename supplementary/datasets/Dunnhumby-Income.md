# Dunnhumby-Income

The data come from [The Complete Journey](https://github.com/bradleyboehmke/completejourney) by dunnhumby, the purchases of 2,469 households in grocery stores within one year. A sequence contains the baskets of a household within one year.

| | |
|:--|:--|
| Classes | Income of the household: below $35,000, $35,000 to $74,999, or $75,000 and more. |
| Number of classes | 3, the largest one has 45.4% of the sequences |
| Sequences | 801 |
| Items | 52,182 |
| Itemsets per sequence | 101.8 on average |
| Items per sequence | 1,026.6 on average |
| Utility of an item | sales value in US cents |
| File | `dunnhumby_income.zip` in the folder [datasets](../../datasets/) |

## Accuracy, precision, recall and F1

![Accuracy, precision, recall and F1 of all methods on Dunnhumby-Income](../figures/Dunnhumby-Income_quality.png)

Mean and standard deviation over the ten splits. The best mean is bold. The last two columns contain the p-values of the difference from HUS2Vec (corrected resampled t-test).

| Method | Accuracy | Precision | Recall | F1 | p, accuracy | p, F1 |
|:--|--:|--:|--:|--:|--:|--:|
| HUS2Vec | 0.453 ± 0.065 | 0.441 ± 0.081 | 0.430 ± 0.072 | 0.426 ± 0.079 |  |  |
| Sqn2Vec-SIM | 0.505 ± 0.081 | 0.498 ± 0.081 | **0.491** ± 0.082 | **0.492** ± 0.081 | 0.034 | 0.025 |
| Sqn2Vec-SEP | 0.503 ± 0.063 | 0.489 ± 0.076 | 0.478 ± 0.069 | 0.477 ± 0.073 | 0.079 | 0.110 |
| Doc2Vec | 0.497 ± 0.053 | 0.494 ± 0.062 | 0.479 ± 0.057 | 0.479 ± 0.060 | 0.103 | 0.072 |
| CoLES-128 | 0.499 ± 0.051 | 0.493 ± 0.058 | 0.470 ± 0.051 | 0.471 ± 0.054 | 0.025 | 0.070 |
| CoLES-800 | 0.495 ± 0.057 | 0.496 ± 0.075 | 0.469 ± 0.067 | 0.469 ± 0.072 | 0.213 | 0.286 |
| Random Forest | 0.509 ± 0.030 | **0.541** ± 0.095 | 0.436 ± 0.032 | 0.420 ± 0.043 | 0.061 | 0.822 |
| XGBoost | **0.524** ± 0.041 | 0.532 ± 0.051 | 0.488 ± 0.048 | **0.492** ± 0.051 | 0.035 | 0.059 |
| Linear SVM | 0.470 ± 0.072 | 0.471 ± 0.085 | 0.435 ± 0.072 | 0.439 ± 0.075 | 0.621 | 0.706 |
| HUS2Vec-Size | 0.486 ± 0.038 | 0.516 ± 0.175 | 0.391 ± 0.036 | 0.338 ± 0.043 | 0.231 | 0.014 |

## Threshold selected by the elbow method

![Number of patterns for every threshold on Dunnhumby-Income](../figures/Dunnhumby-Age_elbow.png)

The curves show how many patterns there are at every threshold. The orange point is the elbow, the point farthest from the dashed line between the two ends of the curve. It gives HUS2Vec a minimum utility of 0.159% of the total utility with 1,594 HUSPs, and Sqn2Vec a minimum support of 14.4% of the sequences with 1,156 patterns. The HUSPs also have to occur in at least 1% of the sequences. The sequences are the same as in [Dunnhumby-Age](Dunnhumby-Age.md) and [Dunnhumby-Kids](Dunnhumby-Kids.md), and so are the curves.

---

[Dunnhumby-Age](Dunnhumby-Age.md) · [All datasets](../README.md#datasets) · [Dunnhumby-Kids](Dunnhumby-Kids.md)
