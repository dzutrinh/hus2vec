# aslbu

The data are distributed with [Sqn2Vec](https://github.com/nphdang/Sqn2Vec). A sequence is an annotated video of American Sign Language.

| | |
|:--|:--|
| Classes | Type of the utterance. |
| Number of classes | 7, the largest one has 37.3% of the sequences |
| Sequences | 424 |
| Items | 250 |
| Itemsets per sequence | 13.0 on average |
| Items per sequence | 13.0 on average |
| Utility of an item | not recorded, assigned at random |
| File | `aslbu.zip` in the folder [datasets](../../datasets/) |

## Accuracy, precision, recall and F1

![Accuracy, precision, recall and F1 of all methods on aslbu](../figures/aslbu_quality.png)

Mean and standard deviation over the ten splits. The best mean is bold. The last two columns contain the p-values of the difference from HUS2Vec (corrected resampled t-test).

| Method | Accuracy | Precision | Recall | F1 | p, accuracy | p, F1 |
|:--|--:|--:|--:|--:|--:|--:|
| HUS2Vec | **0.651** ± 0.065 | 0.435 ± 0.089 | 0.421 ± 0.037 | 0.402 ± 0.042 |  |  |
| Sqn2Vec-SIM | 0.616 ± 0.043 | 0.356 ± 0.053 | 0.385 ± 0.031 | 0.354 ± 0.029 | 0.130 | 0.005 |
| Sqn2Vec-SEP | 0.605 ± 0.056 | 0.335 ± 0.071 | 0.360 ± 0.048 | 0.333 ± 0.053 | 0.173 | 0.010 |
| Doc2Vec | 0.414 ± 0.024 | 0.181 ± 0.046 | 0.171 ± 0.016 | 0.125 ± 0.025 | <0.001 | <0.001 |
| CoLES-128 | 0.584 ± 0.073 | 0.400 ± 0.144 | 0.421 ± 0.129 | 0.403 ± 0.133 | 0.148 | 0.986 |
| CoLES-800 | 0.607 ± 0.051 | 0.381 ± 0.069 | 0.375 ± 0.034 | 0.359 ± 0.036 | 0.116 | 0.039 |
| Random Forest | 0.619 ± 0.054 | **0.448** ± 0.105 | 0.434 ± 0.087 | 0.420 ± 0.084 | 0.351 | 0.650 |
| XGBoost | 0.567 ± 0.052 | 0.366 ± 0.055 | 0.362 ± 0.056 | 0.353 ± 0.052 | 0.022 | 0.111 |
| Linear SVM | 0.635 ± 0.076 | 0.436 ± 0.131 | **0.443** ± 0.099 | **0.423** ± 0.105 | 0.509 | 0.646 |
| HUS2Vec-Size | 0.407 ± 0.033 | 0.121 ± 0.029 | 0.194 ± 0.028 | 0.141 ± 0.024 | <0.001 | <0.001 |

## Threshold selected by the elbow method

![Number of patterns for every threshold on aslbu](../figures/aslbu_elbow.png)

The curves show how many patterns there are at every threshold. The orange point is the elbow, the point farthest from the dashed line between the two ends of the curve. It gives HUS2Vec a minimum utility of 0.339% of the total utility with 955 HUSPs, and Sqn2Vec a minimum support of 1.65% of the sequences with 855 patterns.

---

[Instacart-Basket](Instacart-Basket.md) · [All datasets](../README.md#datasets) · [aslgt](aslgt.md)
