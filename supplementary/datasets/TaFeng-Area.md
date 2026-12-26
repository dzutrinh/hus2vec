# TaFeng-Area

The data come from [Ta-Feng](https://doi.org/10.1023/B:MACH.0000035471.28235.6d), the purchases in a Taiwanese grocery store. A sequence contains the shopping days of a customer.

| | |
|:--|:--|
| Classes | Area in which the customer lives. |
| Number of classes | 7, the largest one has 43.4% of the sequences |
| Sequences | 13,468 |
| Items | 22,596 |
| Itemsets per sequence | 6.6 on average |
| Items per sequence | 43.6 on average |
| Utility of an item | sales price in New Taiwan dollars |
| File | `tafeng_area.zip` in the folder [datasets](../../datasets/) |

## Accuracy, precision, recall and F1

![Accuracy, precision, recall and F1 of all methods on TaFeng-Area](../figures/TaFeng-Area_quality.png)

Mean and standard deviation over the ten splits. The best mean is bold. The last two columns contain the p-values of the difference from HUS2Vec (corrected resampled t-test).

| Method | Accuracy | Precision | Recall | F1 | p, accuracy | p, F1 |
|:--|--:|--:|--:|--:|--:|--:|
| HUS2Vec | **0.579** ± 0.012 | 0.309 ± 0.066 | **0.228** ± 0.006 | **0.214** ± 0.009 |  |  |
| Sqn2Vec-SIM | 0.436 ± 0.008 | 0.144 ± 0.061 | 0.151 ± 0.003 | 0.120 ± 0.004 | <0.001 | <0.001 |
| Sqn2Vec-SEP | 0.438 ± 0.010 | 0.146 ± 0.063 | 0.152 ± 0.004 | 0.122 ± 0.005 | <0.001 | <0.001 |
| Doc2Vec | 0.440 ± 0.009 | 0.147 ± 0.063 | 0.152 ± 0.003 | 0.121 ± 0.004 | <0.001 | <0.001 |
| CoLES-128 | 0.431 ± 0.010 | 0.255 ± 0.127 | 0.158 ± 0.005 | 0.139 ± 0.008 | <0.001 | <0.001 |
| CoLES-800 | 0.429 ± 0.013 | 0.282 ± 0.120 | 0.157 ± 0.006 | 0.138 ± 0.008 | <0.001 | <0.001 |
| Random Forest | 0.455 ± 0.008 | **0.404** ± 0.167 | 0.172 ± 0.008 | 0.157 ± 0.015 | <0.001 | <0.001 |
| XGBoost | 0.505 ± 0.008 | 0.304 ± 0.069 | 0.188 ± 0.005 | 0.171 ± 0.009 | <0.001 | <0.001 |
| Linear SVM | 0.399 ± 0.010 | 0.181 ± 0.026 | 0.163 ± 0.006 | 0.158 ± 0.008 | <0.001 | <0.001 |
| HUS2Vec-Size | 0.444 ± 0.008 | 0.256 ± 0.005 | 0.155 ± 0.003 | 0.124 ± 0.004 | <0.001 | <0.001 |

## Threshold selected by the elbow method

![Number of patterns for every threshold on TaFeng-Area](../figures/TaFeng-Area_elbow.png)

The curves show how many patterns there are at every threshold. The orange point is the elbow, the point farthest from the dashed line between the two ends of the curve. It gives HUS2Vec a minimum utility of 0.0676% of the total utility with 91 HUSPs, and Sqn2Vec a minimum support of 0.780% of the sequences with 1,248 patterns. The HUSPs also have to occur in at least 1% of the sequences.

---

[TaFeng-Age](TaFeng-Age.md) · [All datasets](../README.md#datasets) · [Dunnhumby-Age](Dunnhumby-Age.md)
