# SynthHard

Generated like Synth, but only 50% of the sequences contain a pattern of their class, and 20% contain a pattern of another class.

| | |
|:--|:--|
| Classes | Class whose patterns were inserted. |
| Number of classes | 4, the largest one has 25.0% of the sequences |
| Sequences | 3,000 |
| Items | 300 |
| Itemsets per sequence | 7.9 on average |
| Items per sequence | 26.7 on average |
| Utility of an item | generated |
| File | `synthhard.zip` in the folder [datasets](../../datasets/) |

## Accuracy, precision, recall and F1

![Accuracy, precision, recall and F1 of all methods on SynthHard](../figures/SynthHard_quality.png)

Mean and standard deviation over the ten splits. The best mean is bold. The last two columns contain the p-values of the difference from HUS2Vec (corrected resampled t-test).

| Method | Accuracy | Precision | Recall | F1 | p, accuracy | p, F1 |
|:--|--:|--:|--:|--:|--:|--:|
| HUS2Vec | 0.524 ± 0.035 | 0.524 ± 0.036 | 0.524 ± 0.035 | 0.523 ± 0.035 |  |  |
| Sqn2Vec-SIM | 0.445 ± 0.024 | 0.445 ± 0.023 | 0.445 ± 0.024 | 0.444 ± 0.023 | <0.001 | <0.001 |
| Sqn2Vec-SEP | 0.445 ± 0.024 | 0.445 ± 0.024 | 0.445 ± 0.024 | 0.444 ± 0.024 | <0.001 | <0.001 |
| Doc2Vec | 0.428 ± 0.032 | 0.427 ± 0.031 | 0.428 ± 0.032 | 0.426 ± 0.032 | <0.001 | <0.001 |
| CoLES-128 | 0.505 ± 0.033 | 0.507 ± 0.034 | 0.505 ± 0.033 | 0.505 ± 0.033 | 0.273 | 0.290 |
| CoLES-800 | 0.503 ± 0.031 | 0.505 ± 0.031 | 0.503 ± 0.031 | 0.503 ± 0.031 | 0.033 | 0.039 |
| Random Forest | **0.527** ± 0.034 | **0.532** ± 0.034 | **0.527** ± 0.034 | **0.527** ± 0.034 | 0.802 | 0.771 |
| XGBoost | 0.519 ± 0.035 | 0.520 ± 0.035 | 0.519 ± 0.035 | 0.519 ± 0.035 | 0.722 | 0.733 |
| Linear SVM | 0.505 ± 0.025 | 0.505 ± 0.025 | 0.505 ± 0.025 | 0.504 ± 0.024 | 0.082 | 0.073 |
| HUS2Vec-Size | 0.304 ± 0.027 | 0.307 ± 0.038 | 0.304 ± 0.027 | 0.286 ± 0.028 | <0.001 | <0.001 |

## Threshold selected by the elbow method

![Number of patterns for every threshold on SynthHard](../figures/SynthHard_elbow.png)

The curves show how many patterns there are at every threshold. The orange point is the elbow, the point farthest from the dashed line between the two ends of the curve. It gives HUS2Vec a minimum utility of 0.144% of the total utility with 872 HUSPs, and Sqn2Vec a minimum support of 0.867% of the sequences with 750 patterns.

---

[Synth5](Synth5.md) · [All datasets](../README.md#datasets) · [SynthOrder](SynthOrder.md)
