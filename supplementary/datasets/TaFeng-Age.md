# TaFeng-Age

The data come from [Ta-Feng](https://doi.org/10.1023/B:MACH.0000035471.28235.6d), the purchases in a Taiwanese grocery store. A sequence contains the shopping days of a customer.

| | |
|:--|:--|
| Classes | Age group of the customer. |
| Number of classes | 10, the largest one has 20.7% of the sequences |
| Sequences | 13,802 |
| Items | 22,693 |
| Itemsets per sequence | 6.6 on average |
| Items per sequence | 43.5 on average |
| Utility of an item | sales price in New Taiwan dollars |
| File | `tafeng_age.zip` in the folder [datasets](../../datasets/) |

## Accuracy, precision, recall and F1

![Accuracy, precision, recall and F1 of all methods on TaFeng-Age](../figures/TaFeng-Age_quality.png)

Mean and standard deviation over the ten splits. The best mean is bold. The last two columns contain the p-values of the difference from HUS2Vec (corrected resampled t-test).

| Method | Accuracy | Precision | Recall | F1 | p, accuracy | p, F1 |
|:--|--:|--:|--:|--:|--:|--:|
| HUS2Vec | **0.261** ± 0.011 | **0.226** ± 0.048 | **0.185** ± 0.011 | **0.183** ± 0.012 |  |  |
| Sqn2Vec-SIM | 0.253 ± 0.007 | 0.189 ± 0.025 | 0.163 ± 0.005 | 0.152 ± 0.006 | 0.156 | <0.001 |
| Sqn2Vec-SEP | 0.254 ± 0.010 | 0.199 ± 0.022 | 0.161 ± 0.008 | 0.150 ± 0.009 | 0.246 | <0.001 |
| Doc2Vec | **0.261** ± 0.008 | 0.192 ± 0.017 | 0.167 ± 0.007 | 0.156 ± 0.007 | 1.000 | <0.001 |
| CoLES-128 | 0.224 ± 0.012 | 0.168 ± 0.031 | 0.139 ± 0.008 | 0.130 ± 0.009 | 0.003 | <0.001 |
| CoLES-800 | 0.227 ± 0.011 | 0.176 ± 0.047 | 0.136 ± 0.009 | 0.123 ± 0.010 | 0.003 | <0.001 |
| Random Forest | 0.241 ± 0.005 | 0.199 ± 0.032 | 0.147 ± 0.003 | 0.134 ± 0.005 | 0.007 | <0.001 |
| XGBoost | 0.233 ± 0.009 | 0.201 ± 0.017 | 0.150 ± 0.006 | 0.146 ± 0.008 | 0.003 | <0.001 |
| Linear SVM | 0.216 ± 0.009 | 0.173 ± 0.014 | 0.158 ± 0.009 | 0.159 ± 0.010 | <0.001 | <0.001 |
| HUS2Vec-Size | 0.207 ± 0.007 | 0.086 ± 0.036 | 0.109 ± 0.005 | 0.067 ± 0.005 | <0.001 | <0.001 |

## Threshold selected by the elbow method

![Number of patterns for every threshold on TaFeng-Age](../figures/TaFeng-Age_elbow.png)

The curves show how many patterns there are at every threshold. The orange point is the elbow, the point farthest from the dashed line between the two ends of the curve. It gives HUS2Vec a minimum utility of 0.0671% of the total utility with 90 HUSPs, and Sqn2Vec a minimum support of 0.775% of the sequences with 1,254 patterns. The HUSPs also have to occur in at least 1% of the sequences.

---

[Retail-Country](Retail-Country.md) · [All datasets](../README.md#datasets) · [TaFeng-Area](TaFeng-Area.md)
