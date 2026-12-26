# Dunnhumby-Age

The data come from [The Complete Journey](https://github.com/bradleyboehmke/completejourney) by dunnhumby, the purchases of 2,469 households in grocery stores within one year. A sequence contains the baskets of a household within one year.

| | |
|:--|:--|
| Classes | Age group of the household. |
| Number of classes | 6, the largest one has 36.0% of the sequences |
| Sequences | 801 |
| Items | 52,182 |
| Itemsets per sequence | 101.8 on average |
| Items per sequence | 1,026.6 on average |
| Utility of an item | sales value in US cents |
| File | `dunnhumby_age.zip` in the folder [datasets](../../datasets/) |

## Accuracy, precision, recall and F1

![Accuracy, precision, recall and F1 of all methods on Dunnhumby-Age](../figures/Dunnhumby-Age_quality.png)

Mean and standard deviation over the ten splits. The best mean is bold. The last two columns contain the p-values of the difference from HUS2Vec (corrected resampled t-test).

| Method | Accuracy | Precision | Recall | F1 | p, accuracy | p, F1 |
|:--|--:|--:|--:|--:|--:|--:|
| HUS2Vec | 0.351 ± 0.045 | 0.231 ± 0.057 | 0.222 ± 0.039 | 0.212 ± 0.042 |  |  |
| Sqn2Vec-SIM | 0.330 ± 0.040 | **0.286** ± 0.031 | 0.286 ± 0.034 | 0.280 ± 0.031 | 0.488 | 0.047 |
| Sqn2Vec-SEP | 0.336 ± 0.045 | 0.268 ± 0.065 | 0.266 ± 0.060 | 0.263 ± 0.060 | 0.625 | 0.193 |
| Doc2Vec | 0.325 ± 0.056 | **0.286** ± 0.055 | **0.289** ± 0.062 | **0.283** ± 0.057 | 0.400 | 0.050 |
| CoLES-128 | 0.334 ± 0.034 | 0.256 ± 0.090 | 0.218 ± 0.021 | 0.213 ± 0.027 | 0.423 | 0.968 |
| CoLES-800 | 0.330 ± 0.036 | 0.214 ± 0.050 | 0.208 ± 0.035 | 0.197 ± 0.040 | 0.318 | 0.474 |
| Random Forest | 0.358 ± 0.037 | 0.137 ± 0.054 | 0.180 ± 0.021 | 0.133 ± 0.023 | 0.663 | 0.005 |
| XGBoost | 0.333 ± 0.036 | 0.201 ± 0.052 | 0.189 ± 0.018 | 0.170 ± 0.015 | 0.335 | 0.046 |
| Linear SVM | 0.338 ± 0.044 | 0.230 ± 0.064 | 0.205 ± 0.035 | 0.193 ± 0.039 | 0.701 | 0.551 |
| HUS2Vec-Size | **0.363** ± 0.006 | 0.077 ± 0.053 | 0.167 ± 0.003 | 0.090 ± 0.006 | 0.622 | <0.001 |

## Threshold selected by the elbow method

![Number of patterns for every threshold on Dunnhumby-Age](../figures/Dunnhumby-Age_elbow.png)

The curves show how many patterns there are at every threshold. The orange point is the elbow, the point farthest from the dashed line between the two ends of the curve. It gives HUS2Vec a minimum utility of 0.159% of the total utility with 1,594 HUSPs, and Sqn2Vec a minimum support of 14.4% of the sequences with 1,156 patterns. The HUSPs also have to occur in at least 1% of the sequences. The sequences are the same as in [Dunnhumby-Income](Dunnhumby-Income.md) and [Dunnhumby-Kids](Dunnhumby-Kids.md), and so are the curves.

---

[TaFeng-Area](TaFeng-Area.md) · [All datasets](../README.md#datasets) · [Dunnhumby-Income](Dunnhumby-Income.md)
