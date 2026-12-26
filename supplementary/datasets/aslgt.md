# aslgt

The data are distributed with [Sqn2Vec](https://github.com/nphdang/Sqn2Vec). A sequence contains features of a video of American Sign Language.

| | |
|:--|:--|
| Classes | Word that is signed. |
| Number of classes | 40, the largest one has 19.5% of the sequences |
| Sequences | 3,464 |
| Items | 94 |
| Itemsets per sequence | 43.7 on average |
| Items per sequence | 43.7 on average |
| Utility of an item | not recorded, assigned at random |
| File | `aslgt.zip` in the folder [datasets](../../datasets/) |

## Accuracy, precision, recall and F1

![Accuracy, precision, recall and F1 of all methods on aslgt](../figures/aslgt_quality.png)

Mean and standard deviation over the ten splits. The best mean is bold. The last two columns contain the p-values of the difference from HUS2Vec (corrected resampled t-test).

| Method | Accuracy | Precision | Recall | F1 | p, accuracy | p, F1 |
|:--|--:|--:|--:|--:|--:|--:|
| HUS2Vec | **0.850** ± 0.010 | **0.879** ± 0.027 | **0.803** ± 0.021 | **0.816** ± 0.020 |  |  |
| Sqn2Vec-SIM | 0.823 ± 0.014 | 0.836 ± 0.030 | 0.790 ± 0.022 | 0.792 ± 0.024 | 0.004 | 0.021 |
| Sqn2Vec-SEP | 0.826 ± 0.011 | 0.855 ± 0.035 | 0.794 ± 0.020 | 0.800 ± 0.023 | <0.001 | 0.049 |
| Doc2Vec | 0.716 ± 0.025 | 0.710 ± 0.032 | 0.650 ± 0.034 | 0.653 ± 0.029 | <0.001 | <0.001 |
| CoLES-128 | 0.768 ± 0.017 | 0.759 ± 0.042 | 0.675 ± 0.047 | 0.690 ± 0.046 | <0.001 | <0.001 |
| CoLES-800 | 0.792 ± 0.015 | 0.800 ± 0.038 | 0.725 ± 0.041 | 0.738 ± 0.038 | <0.001 | <0.001 |
| Random Forest | 0.792 ± 0.019 | 0.809 ± 0.043 | 0.708 ± 0.031 | 0.731 ± 0.034 | <0.001 | <0.001 |
| XGBoost | 0.760 ± 0.015 | 0.736 ± 0.036 | 0.675 ± 0.036 | 0.683 ± 0.034 | <0.001 | <0.001 |
| Linear SVM | 0.770 ± 0.017 | 0.757 ± 0.037 | 0.696 ± 0.029 | 0.701 ± 0.028 | <0.001 | <0.001 |
| HUS2Vec-Size | 0.274 ± 0.008 | 0.033 ± 0.011 | 0.052 ± 0.005 | 0.035 ± 0.005 | <0.001 | <0.001 |

## Threshold selected by the elbow method

![Number of patterns for every threshold on aslgt](../figures/aslgt_elbow.png)

The curves show how many patterns there are at every threshold. The orange point is the elbow, the point farthest from the dashed line between the two ends of the curve. It gives HUS2Vec a minimum utility of 0.291% of the total utility with 1,456 HUSPs, and Sqn2Vec a minimum support of 4.71% of the sequences with 1,208 patterns.

---

[aslbu](aslbu.md) · [All datasets](../README.md#datasets) · [auslan2](auslan2.md)
