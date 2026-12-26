# Synth5

Generated like Synth, with five classes.

| | |
|:--|:--|
| Classes | Class whose patterns were inserted. |
| Number of classes | 5, the largest one has 20.0% of the sequences |
| Sequences | 4,000 |
| Items | 500 |
| Itemsets per sequence | 7.9 on average |
| Items per sequence | 26.8 on average |
| Utility of an item | generated |
| File | `synth5.zip` in the folder [datasets](../../datasets/) |

## Accuracy, precision, recall and F1

![Accuracy, precision, recall and F1 of all methods on Synth5](../figures/Synth5_quality.png)

Mean and standard deviation over the ten splits. The best mean is bold. The last two columns contain the p-values of the difference from HUS2Vec (corrected resampled t-test).

| Method | Accuracy | Precision | Recall | F1 | p, accuracy | p, F1 |
|:--|--:|--:|--:|--:|--:|--:|
| HUS2Vec | 0.701 ± 0.026 | 0.702 ± 0.025 | 0.701 ± 0.026 | 0.700 ± 0.026 |  |  |
| Sqn2Vec-SIM | 0.555 ± 0.011 | 0.556 ± 0.010 | 0.555 ± 0.011 | 0.554 ± 0.010 | <0.001 | <0.001 |
| Sqn2Vec-SEP | 0.543 ± 0.020 | 0.545 ± 0.020 | 0.543 ± 0.020 | 0.542 ± 0.020 | <0.001 | <0.001 |
| Doc2Vec | 0.491 ± 0.019 | 0.492 ± 0.019 | 0.491 ± 0.019 | 0.490 ± 0.019 | <0.001 | <0.001 |
| CoLES-128 | 0.689 ± 0.024 | 0.692 ± 0.023 | 0.689 ± 0.024 | 0.689 ± 0.024 | 0.070 | 0.072 |
| CoLES-800 | 0.697 ± 0.019 | 0.699 ± 0.018 | 0.697 ± 0.019 | 0.697 ± 0.019 | 0.494 | 0.457 |
| Random Forest | **0.704** ± 0.020 | **0.710** ± 0.019 | **0.704** ± 0.020 | **0.704** ± 0.020 | 0.367 | 0.323 |
| XGBoost | 0.703 ± 0.026 | 0.705 ± 0.026 | 0.703 ± 0.026 | 0.702 ± 0.026 | 0.793 | 0.791 |
| Linear SVM | 0.681 ± 0.017 | 0.683 ± 0.015 | 0.681 ± 0.017 | 0.681 ± 0.017 | 0.007 | 0.007 |
| HUS2Vec-Size | 0.263 ± 0.020 | 0.244 ± 0.026 | 0.263 ± 0.020 | 0.231 ± 0.018 | <0.001 | <0.001 |

## Threshold selected by the elbow method

![Number of patterns for every threshold on Synth5](../figures/Synth5_elbow.png)

The curves show how many patterns there are at every threshold. The orange point is the elbow, the point farthest from the dashed line between the two ends of the curve. It gives HUS2Vec a minimum utility of 0.0816% of the total utility with 906 HUSPs, and Sqn2Vec a minimum support of 0.450% of the sequences with 938 patterns.

---

[Synth](Synth.md) · [All datasets](../README.md#datasets) · [SynthHard](SynthHard.md)
