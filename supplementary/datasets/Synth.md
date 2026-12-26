# Synth

Generated sequences. Each class has three patterns of two or three itemsets, and one of them is inserted into 70% of its sequences.

| | |
|:--|:--|
| Classes | Class whose patterns were inserted. |
| Number of classes | 3, the largest one has 33.3% of the sequences |
| Sequences | 3,000 |
| Items | 300 |
| Itemsets per sequence | 8.1 on average |
| Items per sequence | 27.5 on average |
| Utility of an item | generated |
| File | `synth.zip` in the folder [datasets](../../datasets/) |

## Accuracy, precision, recall and F1

![Accuracy, precision, recall and F1 of all methods on Synth](../figures/Synth_quality.png)

Mean and standard deviation over the ten splits. The best mean is bold. The last two columns contain the p-values of the difference from HUS2Vec (corrected resampled t-test).

| Method | Accuracy | Precision | Recall | F1 | p, accuracy | p, F1 |
|:--|--:|--:|--:|--:|--:|--:|
| HUS2Vec | 0.755 ± 0.021 | 0.757 ± 0.022 | 0.755 ± 0.021 | 0.755 ± 0.021 |  |  |
| Sqn2Vec-SIM | 0.691 ± 0.022 | 0.692 ± 0.023 | 0.691 ± 0.022 | 0.691 ± 0.022 | <0.001 | <0.001 |
| Sqn2Vec-SEP | 0.695 ± 0.024 | 0.695 ± 0.025 | 0.695 ± 0.024 | 0.694 ± 0.024 | <0.001 | <0.001 |
| Doc2Vec | 0.658 ± 0.027 | 0.658 ± 0.027 | 0.658 ± 0.027 | 0.657 ± 0.027 | <0.001 | <0.001 |
| CoLES-128 | 0.739 ± 0.018 | 0.740 ± 0.019 | 0.739 ± 0.018 | 0.739 ± 0.018 | 0.100 | 0.099 |
| CoLES-800 | 0.742 ± 0.026 | 0.744 ± 0.026 | 0.742 ± 0.026 | 0.742 ± 0.026 | 0.145 | 0.142 |
| Random Forest | **0.765** ± 0.025 | **0.769** ± 0.026 | **0.765** ± 0.025 | **0.766** ± 0.026 | 0.089 | 0.085 |
| XGBoost | 0.757 ± 0.023 | 0.759 ± 0.023 | 0.757 ± 0.023 | 0.757 ± 0.023 | 0.745 | 0.761 |
| Linear SVM | 0.738 ± 0.018 | 0.739 ± 0.018 | 0.738 ± 0.018 | 0.738 ± 0.018 | 0.020 | 0.018 |
| HUS2Vec-Size | 0.363 ± 0.019 | 0.361 ± 0.021 | 0.363 ± 0.019 | 0.358 ± 0.019 | <0.001 | <0.001 |

## Threshold selected by the elbow method

![Number of patterns for every threshold on Synth](../figures/Synth_elbow.png)

The curves show how many patterns there are at every threshold. The orange point is the elbow, the point farthest from the dashed line between the two ends of the curve. It gives HUS2Vec a minimum utility of 0.156% of the total utility with 894 HUSPs, and Sqn2Vec a minimum support of 1.00% of the sequences with 805 patterns.

---

[webkb](webkb.md) · [All datasets](../README.md#datasets) · [Synth5](Synth5.md)
