# skating

The data are distributed with [Sqn2Vec](https://github.com/nphdang/Sqn2Vec). A sequence describes the muscle activity and the leg position of a speed skater.

| | |
|:--|:--|
| Classes | Speed of the skater. |
| Number of classes | 7, the largest one has 17.5% of the sequences |
| Sequences | 530 |
| Items | 82 |
| Itemsets per sequence | 48.1 on average |
| Items per sequence | 48.1 on average |
| Utility of an item | not recorded, assigned at random |
| File | `skating.zip` in the folder [datasets](../../datasets/) |

## Accuracy, precision, recall and F1

![Accuracy, precision, recall and F1 of all methods on skating](../figures/skating_quality.png)

Mean and standard deviation over the ten splits. The best mean is bold. The last two columns contain the p-values of the difference from HUS2Vec (corrected resampled t-test).

| Method | Accuracy | Precision | Recall | F1 | p, accuracy | p, F1 |
|:--|--:|--:|--:|--:|--:|--:|
| HUS2Vec | 0.311 ± 0.061 | 0.306 ± 0.069 | 0.323 ± 0.060 | 0.306 ± 0.061 |  |  |
| Sqn2Vec-SIM | **0.321** ± 0.053 | **0.335** ± 0.063 | **0.336** ± 0.058 | **0.324** ± 0.055 | 0.731 | 0.570 |
| Sqn2Vec-SEP | 0.315 ± 0.050 | 0.315 ± 0.068 | 0.325 ± 0.047 | 0.308 ± 0.055 | 0.891 | 0.938 |
| Doc2Vec | 0.262 ± 0.062 | 0.221 ± 0.090 | 0.251 ± 0.061 | 0.209 ± 0.052 | 0.144 | 0.009 |
| CoLES-128 | 0.258 ± 0.033 | 0.256 ± 0.032 | 0.260 ± 0.030 | 0.252 ± 0.028 | 0.103 | 0.075 |
| CoLES-800 | 0.315 ± 0.058 | 0.332 ± 0.075 | 0.323 ± 0.069 | 0.313 ± 0.067 | 0.925 | 0.878 |
| Random Forest | 0.304 ± 0.059 | 0.311 ± 0.078 | 0.296 ± 0.059 | 0.288 ± 0.054 | 0.840 | 0.605 |
| XGBoost | 0.211 ± 0.060 | 0.214 ± 0.063 | 0.217 ± 0.055 | 0.210 ± 0.057 | 0.036 | 0.041 |
| Linear SVM | 0.255 ± 0.051 | 0.254 ± 0.052 | 0.256 ± 0.053 | 0.246 ± 0.048 | 0.044 | 0.046 |
| HUS2Vec-Size | 0.204 ± 0.033 | 0.149 ± 0.041 | 0.195 ± 0.030 | 0.141 ± 0.027 | 0.004 | <0.001 |

## Threshold selected by the elbow method

![Number of patterns for every threshold on skating](../figures/skating_elbow.png)

The curves show how many patterns there are at every threshold. The orange point is the elbow, the point farthest from the dashed line between the two ends of the curve. It gives HUS2Vec a minimum utility of 1.55% of the total utility with 1,561 HUSPs, and Sqn2Vec a minimum support of 17.2% of the sequences with 1,545 patterns.

---

[reuters](reuters.md) · [All datasets](../README.md#datasets) · [unix](unix.md)
