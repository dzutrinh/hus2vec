# webkb

The data are distributed with [Sqn2Vec](https://github.com/nphdang/Sqn2Vec). A sequence contains the words of a web page of a computer science department.

| | |
|:--|:--|
| Classes | Type of the page. |
| Number of classes | 4, the largest one has 39.1% of the sequences |
| Sequences | 4,199 |
| Items | 7,770 |
| Itemsets per sequence | 133.4 on average |
| Items per sequence | 133.4 on average |
| Utility of an item | not recorded, assigned at random |
| File | `webkb.zip` in the folder [datasets](../../datasets/) |

## Accuracy, precision, recall and F1

![Accuracy, precision, recall and F1 of all methods on webkb](../figures/webkb_quality.png)

Mean and standard deviation over the ten splits. The best mean is bold. The last two columns contain the p-values of the difference from HUS2Vec (corrected resampled t-test).

| Method | Accuracy | Precision | Recall | F1 | p, accuracy | p, F1 |
|:--|--:|--:|--:|--:|--:|--:|
| HUS2Vec | **0.936** ± 0.012 | **0.940** ± 0.011 | **0.925** ± 0.015 | **0.931** ± 0.012 |  |  |
| Sqn2Vec-SIM | 0.915 ± 0.019 | 0.913 ± 0.023 | 0.897 ± 0.026 | 0.903 ± 0.024 | 0.010 | 0.010 |
| Sqn2Vec-SEP | 0.896 ± 0.016 | 0.894 ± 0.018 | 0.876 ± 0.019 | 0.884 ± 0.019 | <0.001 | <0.001 |
| Doc2Vec | 0.899 ± 0.013 | 0.896 ± 0.017 | 0.883 ± 0.015 | 0.888 ± 0.015 | <0.001 | <0.001 |
| CoLES-128 | 0.783 ± 0.020 | 0.768 ± 0.023 | 0.736 ± 0.025 | 0.748 ± 0.025 | <0.001 | <0.001 |
| CoLES-800 | 0.821 ± 0.017 | 0.815 ± 0.021 | 0.781 ± 0.020 | 0.794 ± 0.021 | <0.001 | <0.001 |
| Random Forest | 0.887 ± 0.015 | 0.906 ± 0.013 | 0.839 ± 0.022 | 0.860 ± 0.020 | <0.001 | <0.001 |
| XGBoost | 0.911 ± 0.013 | 0.913 ± 0.013 | 0.891 ± 0.014 | 0.901 ± 0.013 | <0.001 | 0.001 |
| Linear SVM | 0.863 ± 0.020 | 0.866 ± 0.022 | 0.831 ± 0.021 | 0.845 ± 0.021 | <0.001 | <0.001 |
| HUS2Vec-Size | 0.439 ± 0.023 | 0.297 ± 0.027 | 0.315 ± 0.020 | 0.276 ± 0.023 | <0.001 | <0.001 |

## Threshold selected by the elbow method

![Number of patterns for every threshold on webkb](../figures/webkb_elbow.png)

The curves show how many patterns there are at every threshold. The orange point is the elbow, the point farthest from the dashed line between the two ends of the curve. It gives HUS2Vec a minimum utility of 0.0420% of the total utility with 1,260 HUSPs, and Sqn2Vec a minimum support of 2.38% of the sequences with 1,486 patterns.

---

[unix](unix.md) · [All datasets](../README.md#datasets) · [Synth](Synth.md)
