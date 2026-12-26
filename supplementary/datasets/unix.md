# unix

The data are distributed with [Sqn2Vec](https://github.com/nphdang/Sqn2Vec). A sequence contains the commands of a shell session.

| | |
|:--|:--|
| Classes | Account of the user. |
| Number of classes | 4, the largest one has 44.3% of the sequences |
| Sequences | 5,472 |
| Items | 1,697 |
| Itemsets per sequence | 32.3 on average |
| Items per sequence | 32.3 on average |
| Utility of an item | not recorded, assigned at random |
| File | `unix.zip` in the folder [datasets](../../datasets/) |

## Accuracy, precision, recall and F1

![Accuracy, precision, recall and F1 of all methods on unix](../figures/unix_quality.png)

Mean and standard deviation over the ten splits. The best mean is bold. The last two columns contain the p-values of the difference from HUS2Vec (corrected resampled t-test).

| Method | Accuracy | Precision | Recall | F1 | p, accuracy | p, F1 |
|:--|--:|--:|--:|--:|--:|--:|
| HUS2Vec | **0.932** ± 0.011 | **0.937** ± 0.014 | **0.901** ± 0.019 | **0.917** ± 0.016 |  |  |
| Sqn2Vec-SIM | 0.919 ± 0.012 | 0.919 ± 0.018 | 0.883 ± 0.019 | 0.899 ± 0.017 | 0.015 | 0.014 |
| Sqn2Vec-SEP | 0.907 ± 0.013 | 0.911 ± 0.015 | 0.859 ± 0.023 | 0.881 ± 0.020 | <0.001 | <0.001 |
| Doc2Vec | 0.912 ± 0.012 | 0.913 ± 0.017 | 0.871 ± 0.025 | 0.889 ± 0.020 | <0.001 | 0.002 |
| CoLES-128 | 0.912 ± 0.013 | 0.913 ± 0.012 | 0.872 ± 0.019 | 0.890 ± 0.016 | <0.001 | <0.001 |
| CoLES-800 | 0.909 ± 0.012 | 0.912 ± 0.013 | 0.868 ± 0.019 | 0.887 ± 0.017 | <0.001 | <0.001 |
| Random Forest | 0.923 ± 0.009 | 0.926 ± 0.010 | 0.887 ± 0.017 | 0.904 ± 0.014 | 0.035 | 0.067 |
| XGBoost | 0.922 ± 0.010 | 0.922 ± 0.011 | 0.889 ± 0.017 | 0.904 ± 0.015 | 0.011 | 0.039 |
| Linear SVM | 0.856 ± 0.013 | 0.869 ± 0.014 | 0.781 ± 0.021 | 0.814 ± 0.018 | <0.001 | <0.001 |
| HUS2Vec-Size | 0.519 ± 0.014 | 0.269 ± 0.009 | 0.333 ± 0.011 | 0.287 ± 0.010 | <0.001 | <0.001 |

## Threshold selected by the elbow method

![Number of patterns for every threshold on unix](../figures/unix_elbow.png)

The curves show how many patterns there are at every threshold. The orange point is the elbow, the point farthest from the dashed line between the two ends of the curve. It gives HUS2Vec a minimum utility of 0.707% of the total utility with 1,661 HUSPs, and Sqn2Vec a minimum support of 4.77% of the sequences with 1,597 patterns.

---

[skating](skating.md) · [All datasets](../README.md#datasets) · [webkb](webkb.md)
