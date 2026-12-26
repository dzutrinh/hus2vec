# context

The data are distributed with [Sqn2Vec](https://github.com/nphdang/Sqn2Vec). A sequence contains the sensor data of a mobile device carried by a person.

| | |
|:--|:--|
| Classes | Situation of the person. |
| Number of classes | 5, the largest one has 20.8% of the sequences |
| Sequences | 240 |
| Items | 94 |
| Itemsets per sequence | 88.4 on average |
| Items per sequence | 88.4 on average |
| Utility of an item | not recorded, assigned at random |
| File | `context.zip` in the folder [datasets](../../datasets/) |

## Accuracy, precision, recall and F1

![Accuracy, precision, recall and F1 of all methods on context](../figures/context_quality.png)

Mean and standard deviation over the ten splits. The best mean is bold. The last two columns contain the p-values of the difference from HUS2Vec (corrected resampled t-test).

| Method | Accuracy | Precision | Recall | F1 | p, accuracy | p, F1 |
|:--|--:|--:|--:|--:|--:|--:|
| HUS2Vec | 0.925 ± 0.058 | 0.928 ± 0.061 | 0.922 ± 0.062 | 0.922 ± 0.062 |  |  |
| Sqn2Vec-SIM | 0.904 ± 0.079 | 0.919 ± 0.070 | 0.898 ± 0.085 | 0.894 ± 0.086 | 0.689 | 0.622 |
| Sqn2Vec-SEP | 0.854 ± 0.079 | 0.852 ± 0.088 | 0.846 ± 0.085 | 0.844 ± 0.086 | 0.193 | 0.194 |
| Doc2Vec | 0.913 ± 0.036 | 0.926 ± 0.035 | 0.910 ± 0.037 | 0.910 ± 0.038 | 0.687 | 0.701 |
| CoLES-128 | 0.917 ± 0.062 | 0.925 ± 0.060 | 0.915 ± 0.065 | 0.914 ± 0.065 | 0.748 | 0.779 |
| CoLES-800 | 0.938 ± 0.035 | **0.952** ± 0.027 | 0.934 ± 0.037 | 0.934 ± 0.037 | 0.615 | 0.609 |
| Random Forest | 0.938 ± 0.049 | 0.949 ± 0.040 | 0.934 ± 0.050 | 0.934 ± 0.051 | 0.448 | 0.451 |
| XGBoost | 0.929 ± 0.052 | 0.940 ± 0.046 | 0.926 ± 0.054 | 0.925 ± 0.055 | 0.848 | 0.889 |
| Linear SVM | **0.942** ± 0.035 | 0.951 ± 0.032 | **0.937** ± 0.035 | **0.937** ± 0.038 | 0.509 | 0.553 |
| HUS2Vec-Size | 0.679 ± 0.104 | 0.712 ± 0.169 | 0.685 ± 0.103 | 0.648 ± 0.130 | <0.001 | <0.001 |

## Threshold selected by the elbow method

![Number of patterns for every threshold on context](../figures/context_elbow.png)

The curves show how many patterns there are at every threshold. The orange point is the elbow, the point farthest from the dashed line between the two ends of the curve. It gives HUS2Vec a minimum utility of 3.50% of the total utility with 833 HUSPs, and Sqn2Vec a minimum support of 49.2% of the sequences with 1,469 patterns.

---

[auslan2](auslan2.md) · [All datasets](../README.md#datasets) · [news](news.md)
