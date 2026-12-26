# pioneer

The data are distributed with [Sqn2Vec](https://github.com/nphdang/Sqn2Vec). A sequence contains the sensor data of a mobile robot.

| | |
|:--|:--|
| Classes | Kind of the movement. |
| Number of classes | 3, the largest one has 63.8% of the sequences |
| Sequences | 160 |
| Items | 178 |
| Itemsets per sequence | 40.1 on average |
| Items per sequence | 40.1 on average |
| Utility of an item | not recorded, assigned at random |
| File | `pioneer.zip` in the folder [datasets](../../datasets/) |

## Accuracy, precision, recall and F1

![Accuracy, precision, recall and F1 of all methods on pioneer](../figures/pioneer_quality.png)

Mean and standard deviation over the ten splits. The best mean is bold. The last two columns contain the p-values of the difference from HUS2Vec (corrected resampled t-test).

| Method | Accuracy | Precision | Recall | F1 | p, accuracy | p, F1 |
|:--|--:|--:|--:|--:|--:|--:|
| HUS2Vec | 0.994 ± 0.020 | 0.997 ± 0.010 | 0.992 ± 0.026 | 0.994 ± 0.020 |  |  |
| Sqn2Vec-SIM | 0.963 ± 0.044 | 0.982 ± 0.020 | 0.942 ± 0.069 | 0.954 ± 0.055 | 0.069 | 0.091 |
| Sqn2Vec-SEP | 0.888 ± 0.077 | 0.785 ± 0.201 | 0.742 ± 0.164 | 0.748 ± 0.180 | 0.007 | 0.012 |
| Doc2Vec | 0.781 ± 0.061 | 0.581 ± 0.018 | 0.542 ± 0.081 | 0.531 ± 0.080 | <0.001 | <0.001 |
| CoLES-128 | 0.925 ± 0.057 | 0.947 ± 0.054 | 0.915 ± 0.065 | 0.924 ± 0.059 | 0.010 | 0.012 |
| CoLES-800 | 0.906 ± 0.061 | 0.922 ± 0.064 | 0.900 ± 0.077 | 0.898 ± 0.076 | 0.006 | 0.010 |
| Random Forest | **1.000** ± 0.000 | **1.000** ± 0.000 | **1.000** ± 0.000 | **1.000** ± 0.000 | 0.509 | 0.509 |
| XGBoost | **1.000** ± 0.000 | **1.000** ± 0.000 | **1.000** ± 0.000 | **1.000** ± 0.000 | 0.509 | 0.509 |
| Linear SVM | 0.994 ± 0.020 | 0.989 ± 0.035 | 0.992 ± 0.026 | 0.989 ± 0.036 | 1.000 | 0.509 |
| HUS2Vec-Size | 0.631 ± 0.035 | 0.262 ± 0.120 | 0.363 ± 0.073 | 0.297 ± 0.090 | <0.001 | <0.001 |

## Threshold selected by the elbow method

![Number of patterns for every threshold on pioneer](../figures/pioneer_elbow.png)

The curves show how many patterns there are at every threshold. The orange point is the elbow, the point farthest from the dashed line between the two ends of the curve. It gives HUS2Vec a minimum utility of 0.400% of the total utility with 996 HUSPs, and Sqn2Vec a minimum support of 5.63% of the sequences with 721 patterns.

---

[news](news.md) · [All datasets](../README.md#datasets) · [reuters](reuters.md)
