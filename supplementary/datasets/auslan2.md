# auslan2

The data are distributed with [Sqn2Vec](https://github.com/nphdang/Sqn2Vec). A sequence contains movements of the hands in Australian Sign Language.

| | |
|:--|:--|
| Classes | Word that is signed. |
| Number of classes | 10, the largest one has 10.0% of the sequences |
| Sequences | 200 |
| Items | 16 |
| Itemsets per sequence | 5.5 on average |
| Items per sequence | 5.5 on average |
| Utility of an item | not recorded, assigned at random |
| File | `auslan2.zip` in the folder [datasets](../../datasets/) |

## Accuracy, precision, recall and F1

![Accuracy, precision, recall and F1 of all methods on auslan2](../figures/auslan2_quality.png)

Mean and standard deviation over the ten splits. The best mean is bold. The last two columns contain the p-values of the difference from HUS2Vec (corrected resampled t-test).

| Method | Accuracy | Precision | Recall | F1 | p, accuracy | p, F1 |
|:--|--:|--:|--:|--:|--:|--:|
| HUS2Vec | 0.300 ± 0.058 | 0.256 ± 0.047 | 0.300 ± 0.058 | 0.260 ± 0.043 |  |  |
| Sqn2Vec-SIM | 0.300 ± 0.078 | 0.229 ± 0.079 | 0.300 ± 0.078 | 0.240 ± 0.070 | 1.000 | 0.386 |
| Sqn2Vec-SEP | **0.305** ± 0.069 | 0.204 ± 0.046 | **0.305** ± 0.069 | 0.226 ± 0.047 | 0.775 | 0.028 |
| Doc2Vec | 0.175 ± 0.049 | 0.052 ± 0.038 | 0.175 ± 0.049 | 0.073 ± 0.033 | 0.002 | <0.001 |
| CoLES-128 | 0.250 ± 0.105 | 0.203 ± 0.120 | 0.250 ± 0.105 | 0.209 ± 0.099 | 0.197 | 0.185 |
| CoLES-800 | 0.270 ± 0.106 | 0.246 ± 0.152 | 0.270 ± 0.106 | 0.237 ± 0.116 | 0.509 | 0.635 |
| Random Forest | 0.280 ± 0.130 | 0.243 ± 0.143 | 0.280 ± 0.130 | 0.243 ± 0.123 | 0.704 | 0.726 |
| XGBoost | 0.275 ± 0.121 | 0.258 ± 0.124 | 0.275 ± 0.121 | 0.247 ± 0.105 | 0.602 | 0.759 |
| Linear SVM | **0.305** ± 0.096 | **0.277** ± 0.100 | **0.305** ± 0.096 | **0.272** ± 0.084 | 0.894 | 0.719 |
| HUS2Vec-Size | 0.195 ± 0.060 | 0.112 ± 0.060 | 0.195 ± 0.060 | 0.126 ± 0.050 | <0.001 | <0.001 |

## Threshold selected by the elbow method

![Number of patterns for every threshold on auslan2](../figures/auslan2_elbow.png)

The curves show how many patterns there are at every threshold. The orange point is the elbow, the point farthest from the dashed line between the two ends of the curve. It gives HUS2Vec a minimum utility of 1.58% of the total utility with 2,354 HUSPs, and Sqn2Vec a minimum support of 4.00% of the sequences with 883 patterns.

---

[aslgt](aslgt.md) · [All datasets](../README.md#datasets) · [context](context.md)
