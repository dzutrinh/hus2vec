# Retail-Country

The data come from [Online Retail II](https://doi.org/10.24432/C5CG6D), the invoices of a British online shop. A sequence contains all invoices of a customer.

| | |
|:--|:--|
| Classes | Country of the customer: the United Kingdom or another country. |
| Number of classes | 2, the largest one has 91.1% of the sequences |
| Sequences | 5,852 |
| Items | 4,619 |
| Itemsets per sequence | 6.3 on average |
| Items per sequence | 130.9 on average |
| Utility of an item | sales value in pence |
| File | `retail2_country.zip` in the folder [datasets](../../datasets/) |

## Accuracy, precision, recall and F1

![Accuracy, precision, recall and F1 of all methods on Retail-Country](../figures/Retail-Country_quality.png)

Mean and standard deviation over the ten splits. The best mean is bold. The last two columns contain the p-values of the difference from HUS2Vec (corrected resampled t-test).

| Method | Accuracy | Precision | Recall | F1 | p, accuracy | p, F1 |
|:--|--:|--:|--:|--:|--:|--:|
| HUS2Vec | **0.952** ± 0.009 | **0.940** ± 0.027 | **0.749** ± 0.046 | **0.811** ± 0.044 |  |  |
| Sqn2Vec-SIM | 0.946 ± 0.007 | 0.910 ± 0.031 | 0.728 ± 0.039 | 0.786 ± 0.038 | 0.056 | 0.123 |
| Sqn2Vec-SEP | 0.941 ± 0.006 | 0.890 ± 0.034 | 0.708 ± 0.032 | 0.764 ± 0.031 | 0.006 | 0.007 |
| Doc2Vec | 0.944 ± 0.007 | 0.907 ± 0.043 | 0.720 ± 0.028 | 0.779 ± 0.030 | 0.033 | 0.047 |
| CoLES-128 | 0.945 ± 0.004 | 0.913 ± 0.028 | 0.721 ± 0.022 | 0.781 ± 0.020 | 0.065 | 0.075 |
| CoLES-800 | 0.946 ± 0.007 | 0.917 ± 0.044 | 0.724 ± 0.026 | 0.784 ± 0.028 | 0.073 | 0.071 |
| Random Forest | 0.931 ± 0.005 | 0.932 ± 0.026 | 0.623 ± 0.034 | 0.675 ± 0.044 | <0.001 | <0.001 |
| XGBoost | 0.946 ± 0.005 | 0.915 ± 0.027 | 0.727 ± 0.028 | 0.786 ± 0.024 | 0.042 | 0.056 |
| Linear SVM | 0.926 ± 0.007 | 0.837 ± 0.050 | 0.625 ± 0.035 | 0.670 ± 0.046 | <0.001 | <0.001 |
| HUS2Vec-Size | 0.911 ± 0.001 | 0.456 ± 0.000 | 0.500 ± 0.000 | 0.477 ± 0.000 | <0.001 | <0.001 |

## Threshold selected by the elbow method

![Number of patterns for every threshold on Retail-Country](../figures/Retail-Country_elbow.png)

The curves show how many patterns there are at every threshold. The orange point is the elbow, the point farthest from the dashed line between the two ends of the curve. It gives HUS2Vec a minimum utility of 0.129% of the total utility with 1,092 HUSPs, and Sqn2Vec a minimum support of 3.59% of the sequences with 1,265 patterns. The HUSPs also have to occur in at least 1% of the sequences.

---

[TaFeng-Repeat](TaFeng-Repeat.md) · [All datasets](../README.md#datasets) · [TaFeng-Age](TaFeng-Age.md)
