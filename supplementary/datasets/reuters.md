# reuters

The data are distributed with [Sqn2Vec](https://github.com/nphdang/Sqn2Vec). A sequence contains the words of a newswire article.

| | |
|:--|:--|
| Classes | Topic of the article. |
| Number of classes | 4, the largest one has 25.0% of the sequences |
| Sequences | 1,010 |
| Items | 6,380 |
| Itemsets per sequence | 93.8 on average |
| Items per sequence | 93.8 on average |
| Utility of an item | not recorded, assigned at random |
| File | `reuters.zip` in the folder [datasets](../../datasets/) |

## Accuracy, precision, recall and F1

![Accuracy, precision, recall and F1 of all methods on reuters](../figures/reuters_quality.png)

Mean and standard deviation over the ten splits. The best mean is bold. The last two columns contain the p-values of the difference from HUS2Vec (corrected resampled t-test).

| Method | Accuracy | Precision | Recall | F1 | p, accuracy | p, F1 |
|:--|--:|--:|--:|--:|--:|--:|
| HUS2Vec | **0.978** ± 0.010 | **0.979** ± 0.010 | **0.978** ± 0.010 | **0.978** ± 0.010 |  |  |
| Sqn2Vec-SIM | 0.970 ± 0.011 | 0.971 ± 0.010 | 0.970 ± 0.011 | 0.970 ± 0.010 | 0.126 | 0.124 |
| Sqn2Vec-SEP | 0.971 ± 0.013 | 0.972 ± 0.012 | 0.971 ± 0.013 | 0.971 ± 0.013 | 0.376 | 0.377 |
| Doc2Vec | 0.973 ± 0.012 | 0.973 ± 0.011 | 0.973 ± 0.012 | 0.973 ± 0.012 | 0.509 | 0.509 |
| CoLES-128 | 0.885 ± 0.026 | 0.890 ± 0.025 | 0.885 ± 0.026 | 0.885 ± 0.026 | <0.001 | <0.001 |
| CoLES-800 | 0.926 ± 0.027 | 0.930 ± 0.026 | 0.926 ± 0.027 | 0.926 ± 0.027 | 0.002 | 0.002 |
| Random Forest | 0.968 ± 0.014 | 0.970 ± 0.013 | 0.968 ± 0.014 | 0.968 ± 0.014 | 0.137 | 0.139 |
| XGBoost | 0.957 ± 0.019 | 0.959 ± 0.019 | 0.957 ± 0.019 | 0.957 ± 0.019 | 0.071 | 0.073 |
| Linear SVM | 0.965 ± 0.021 | 0.967 ± 0.020 | 0.965 ± 0.021 | 0.965 ± 0.021 | 0.286 | 0.286 |
| HUS2Vec-Size | 0.462 ± 0.036 | 0.459 ± 0.066 | 0.462 ± 0.036 | 0.416 ± 0.045 | <0.001 | <0.001 |

## Threshold selected by the elbow method

![Number of patterns for every threshold on reuters](../figures/reuters_elbow.png)

The curves show how many patterns there are at every threshold. The orange point is the elbow, the point farthest from the dashed line between the two ends of the curve. It gives HUS2Vec a minimum utility of 0.107% of the total utility with 1,591 HUSPs, and Sqn2Vec a minimum support of 3.56% of the sequences with 890 patterns.

---

[pioneer](pioneer.md) · [All datasets](../README.md#datasets) · [skating](skating.md)
