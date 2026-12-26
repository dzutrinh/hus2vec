# Dunnhumby-Spend

The data come from [The Complete Journey](https://github.com/bradleyboehmke/completejourney) by dunnhumby, the purchases of 2,469 households in grocery stores within one year. A sequence contains the baskets of a household in the first 39 weeks.

| | |
|:--|:--|
| Classes | Spending after week 39: below or above the median of $323.70. |
| Number of classes | 2, the largest one has 50.0% of the sequences |
| Sequences | 2,444 |
| Items | 58,762 |
| Itemsets per sequence | 46.6 on average |
| Items per sequence | 436.4 on average |
| Utility of an item | sales value in US cents |
| File | `dunnhumby_spend.zip` in the folder [datasets](../../datasets/) |

## Accuracy, precision, recall and F1

![Accuracy, precision, recall and F1 of all methods on Dunnhumby-Spend](../figures/Dunnhumby-Spend_quality.png)

Mean and standard deviation over the ten splits. The best mean is bold. The last two columns contain the p-values of the difference from HUS2Vec (corrected resampled t-test).

| Method | Accuracy | Precision | Recall | F1 | p, accuracy | p, F1 |
|:--|--:|--:|--:|--:|--:|--:|
| HUS2Vec | 0.829 ± 0.021 | 0.829 ± 0.021 | 0.829 ± 0.021 | 0.829 ± 0.021 |  |  |
| Sqn2Vec-SIM | 0.789 ± 0.020 | 0.789 ± 0.020 | 0.789 ± 0.020 | 0.788 ± 0.020 | <0.001 | <0.001 |
| Sqn2Vec-SEP | 0.760 ± 0.023 | 0.761 ± 0.023 | 0.760 ± 0.023 | 0.760 ± 0.023 | <0.001 | <0.001 |
| Doc2Vec | 0.795 ± 0.026 | 0.796 ± 0.026 | 0.795 ± 0.026 | 0.795 ± 0.026 | 0.014 | 0.013 |
| CoLES-128 | 0.821 ± 0.027 | 0.822 ± 0.027 | 0.821 ± 0.027 | 0.821 ± 0.027 | 0.393 | 0.388 |
| CoLES-800 | 0.823 ± 0.017 | 0.823 ± 0.017 | 0.823 ± 0.017 | 0.822 ± 0.017 | 0.500 | 0.499 |
| Random Forest | 0.816 ± 0.030 | 0.817 ± 0.029 | 0.816 ± 0.030 | 0.815 ± 0.030 | 0.077 | 0.076 |
| XGBoost | 0.800 ± 0.025 | 0.801 ± 0.025 | 0.800 ± 0.025 | 0.800 ± 0.025 | 0.036 | 0.036 |
| Linear SVM | 0.799 ± 0.012 | 0.806 ± 0.013 | 0.799 ± 0.012 | 0.798 ± 0.012 | 0.002 | 0.002 |
| HUS2Vec-Size | **0.833** ± 0.018 | **0.836** ± 0.017 | **0.833** ± 0.018 | **0.833** ± 0.018 | 0.471 | 0.500 |

## Threshold selected by the elbow method

![Number of patterns for every threshold on Dunnhumby-Spend](../figures/Dunnhumby-Spend_elbow.png)

The curves show how many patterns there are at every threshold. The orange point is the elbow, the point farthest from the dashed line between the two ends of the curve. It gives HUS2Vec a minimum utility of 0.152% of the total utility with 1,384 HUSPs, and Sqn2Vec a minimum support of 6.96% of the sequences with 1,078 patterns. The HUSPs also have to occur in at least 1% of the sequences.

---

[Retail-Value](Retail-Value.md) · [All datasets](../README.md#datasets) · [TaFeng-Repeat](TaFeng-Repeat.md)
