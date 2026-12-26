# news

The data are distributed with [Sqn2Vec](https://github.com/nphdang/Sqn2Vec). A sequence contains the words of a message in a newsgroup.

| | |
|:--|:--|
| Classes | Newsgroup. |
| Number of classes | 5, the largest one has 20.1% of the sequences |
| Sequences | 4,976 |
| Items | 27,881 |
| Itemsets per sequence | 140.1 on average |
| Items per sequence | 140.1 on average |
| Utility of an item | not recorded, assigned at random |
| File | `news.zip` in the folder [datasets](../../datasets/) |

## Accuracy, precision, recall and F1

![Accuracy, precision, recall and F1 of all methods on news](../figures/news_quality.png)

Mean and standard deviation over the ten splits. The best mean is bold. The last two columns contain the p-values of the difference from HUS2Vec (corrected resampled t-test).

| Method | Accuracy | Precision | Recall | F1 | p, accuracy | p, F1 |
|:--|--:|--:|--:|--:|--:|--:|
| HUS2Vec | **0.990** ± 0.004 | **0.990** ± 0.004 | **0.990** ± 0.004 | **0.990** ± 0.004 |  |  |
| Sqn2Vec-SIM | 0.981 ± 0.004 | 0.981 ± 0.004 | 0.981 ± 0.004 | 0.981 ± 0.004 | <0.001 | <0.001 |
| Sqn2Vec-SEP | 0.980 ± 0.005 | 0.980 ± 0.005 | 0.980 ± 0.005 | 0.980 ± 0.005 | 0.004 | 0.004 |
| Doc2Vec | 0.983 ± 0.005 | 0.983 ± 0.005 | 0.983 ± 0.005 | 0.983 ± 0.005 | 0.021 | 0.021 |
| CoLES-128 | 0.927 ± 0.012 | 0.928 ± 0.012 | 0.927 ± 0.012 | 0.927 ± 0.011 | <0.001 | <0.001 |
| CoLES-800 | 0.940 ± 0.009 | 0.941 ± 0.009 | 0.940 ± 0.009 | 0.940 ± 0.009 | <0.001 | <0.001 |
| Random Forest | 0.972 ± 0.008 | 0.973 ± 0.008 | 0.972 ± 0.008 | 0.973 ± 0.008 | <0.001 | <0.001 |
| XGBoost | 0.960 ± 0.009 | 0.962 ± 0.008 | 0.960 ± 0.009 | 0.961 ± 0.009 | <0.001 | <0.001 |
| Linear SVM | 0.967 ± 0.014 | 0.968 ± 0.013 | 0.967 ± 0.014 | 0.967 ± 0.013 | 0.002 | 0.002 |
| HUS2Vec-Size | 0.285 ± 0.016 | 0.275 ± 0.018 | 0.284 ± 0.016 | 0.265 ± 0.015 | <0.001 | <0.001 |

## Threshold selected by the elbow method

![Number of patterns for every threshold on news](../figures/news_elbow.png)

The curves show how many patterns there are at every threshold. The orange point is the elbow, the point farthest from the dashed line between the two ends of the curve. It gives HUS2Vec a minimum utility of 0.0370% of the total utility with 1,042 HUSPs, and Sqn2Vec a minimum support of 2.33% of the sequences with 1,217 patterns.

---

[context](context.md) · [All datasets](../README.md#datasets) · [pioneer](pioneer.md)
