# Sources, tests and random seeds

This page contains the details of the tests in the paper. On a single dataset, two methods are compared by the corrected resampled t-test over the ten splits. Over several datasets, their means on the datasets are compared by the Wilcoxon signed-rank test. The p-values of the nine methods that are compared with HUS2Vec are adjusted by Holm's method. The significance level is 0.05. All differences are given in percentage points, and a positive difference means that HUS2Vec has the higher value.

## Sources of the datasets

Some datasets were built from the same source and are therefore not independent. The 26 datasets come from 15 sources. The last column contains the seven datasets on which HUS2Vec was developed.

|  | Source | Datasets | Used for development |
|:--|:--|:--|:--|
| 1 | [Online Retail II](https://doi.org/10.24432/C5CG6D) | [Retail-Repeat](datasets/Retail-Repeat.md), [Retail-Value](datasets/Retail-Value.md), [Retail-Country](datasets/Retail-Country.md) | Retail-Value |
| 2 | [The Complete Journey](https://github.com/bradleyboehmke/completejourney) (dunnhumby) | [Dunnhumby-Spend](datasets/Dunnhumby-Spend.md), [Dunnhumby-Age](datasets/Dunnhumby-Age.md), [Dunnhumby-Income](datasets/Dunnhumby-Income.md), [Dunnhumby-Kids](datasets/Dunnhumby-Kids.md) |  |
| 3 | [Ta-Feng](https://doi.org/10.1023/B:MACH.0000035471.28235.6d) | [TaFeng-Repeat](datasets/TaFeng-Repeat.md), [TaFeng-Age](datasets/TaFeng-Age.md), [TaFeng-Area](datasets/TaFeng-Area.md) | TaFeng-Area |
| 4 | Instacart Online Grocery Shopping Dataset 2017 | [Instacart-Return](datasets/Instacart-Return.md), [Instacart-Basket](datasets/Instacart-Basket.md) |  |
| 5 | aslbu, distributed with [Sqn2Vec](https://github.com/nphdang/Sqn2Vec) | [aslbu](datasets/aslbu.md) | aslbu |
| 6 | aslgt, distributed with [Sqn2Vec](https://github.com/nphdang/Sqn2Vec) | [aslgt](datasets/aslgt.md) |  |
| 7 | auslan2, distributed with [Sqn2Vec](https://github.com/nphdang/Sqn2Vec) | [auslan2](datasets/auslan2.md) |  |
| 8 | context, distributed with [Sqn2Vec](https://github.com/nphdang/Sqn2Vec) | [context](datasets/context.md) |  |
| 9 | news, distributed with [Sqn2Vec](https://github.com/nphdang/Sqn2Vec) | [news](datasets/news.md) |  |
| 10 | pioneer, distributed with [Sqn2Vec](https://github.com/nphdang/Sqn2Vec) | [pioneer](datasets/pioneer.md) |  |
| 11 | reuters, distributed with [Sqn2Vec](https://github.com/nphdang/Sqn2Vec) | [reuters](datasets/reuters.md) | reuters |
| 12 | skating, distributed with [Sqn2Vec](https://github.com/nphdang/Sqn2Vec) | [skating](datasets/skating.md) |  |
| 13 | unix, distributed with [Sqn2Vec](https://github.com/nphdang/Sqn2Vec) | [unix](datasets/unix.md) | unix |
| 14 | webkb, distributed with [Sqn2Vec](https://github.com/nphdang/Sqn2Vec) | [webkb](datasets/webkb.md) |  |
| 15 | Generator of synthetic sequences | [Synth](datasets/Synth.md), [Synth5](datasets/Synth5.md), [SynthHard](datasets/SynthHard.md), [SynthOrder](datasets/SynthOrder.md) | Synth5, SynthOrder |

## Tests over the datasets

The difference is the mean of HUS2Vec minus the mean of the other method over the 26 datasets. The next two columns contain the p-value of the Wilcoxon test before and after the correction. The adjusted p-values are also given for the 15 sources, where the datasets of a source are replaced by their mean, and for the 19 datasets that remain without the seven development datasets. Finally, each of the 15 sources was left out once. The last two columns contain the smallest difference and the largest adjusted p-value of these 15 tests. HUS2Vec is significantly better than each of the nine methods in all tests.

### Accuracy

| Method | Difference | p | p, adjusted | 15 sources | Without the development datasets | One source left out: smallest difference | One source left out: largest p |
|:--|--:|--:|--:|--:|--:|--:|--:|
| Sqn2Vec-SIM | +3.9 | <0.001 | <0.001 | 0.009 | 0.014 | +2.5 | 0.004 |
| Sqn2Vec-SEP | +4.8 | <0.001 | <0.001 | 0.002 | 0.012 | +3.4 | 0.003 |
| Doc2Vec | +7.8 | <0.001 | <0.001 | <0.001 | 0.011 | +5.6 | 0.003 |
| CoLES-128 | +5.2 | <0.001 | <0.001 | <0.001 | 0.003 | +4.4 | <0.001 |
| CoLES-800 | +4.0 | <0.001 | <0.001 | 0.009 | 0.014 | +3.0 | 0.004 |
| Random Forest | +3.2 | 0.002 | 0.002 | 0.009 | 0.029 | +2.0 | 0.010 |
| XGBoost | +4.2 | <0.001 | <0.001 | 0.003 | 0.014 | +3.1 | 0.002 |
| Linear SVM | +5.3 | <0.001 | <0.001 | 0.009 | 0.009 | +4.2 | 0.003 |
| HUS2Vec-Size | +20.8 | <0.001 | <0.001 | 0.002 | 0.014 | +18.1 | 0.003 |

### F1

| Method | Difference | p | p, adjusted | 15 sources | Without the development datasets | One source left out: smallest difference | One source left out: largest p |
|:--|--:|--:|--:|--:|--:|--:|--:|
| Sqn2Vec-SIM | +4.1 | 0.001 | 0.001 | 0.010 | 0.032 | +2.8 | 0.011 |
| Sqn2Vec-SEP | +6.1 | <0.001 | <0.001 | 0.004 | 0.012 | +5.0 | 0.004 |
| Doc2Vec | +9.6 | <0.001 | <0.001 | 0.004 | 0.012 | +7.7 | 0.004 |
| CoLES-128 | +5.2 | <0.001 | <0.001 | <0.001 | 0.001 | +4.4 | <0.001 |
| CoLES-800 | +4.2 | <0.001 | <0.001 | 0.006 | 0.008 | +3.3 | 0.002 |
| Random Forest | +4.2 | <0.001 | <0.001 | 0.010 | 0.008 | +3.3 | 0.005 |
| XGBoost | +4.6 | <0.001 | <0.001 | 0.002 | 0.010 | +3.5 | 0.002 |
| Linear SVM | +5.6 | <0.001 | <0.001 | 0.010 | 0.001 | +4.5 | <0.001 |
| HUS2Vec-Size | +28.5 | <0.001 | <0.001 | <0.001 | <0.001 | +26.5 | <0.001 |

### Random Forest and XGBoost with the utility profile

The two classifiers were also trained on their own features together with the utility profile U(s), which HUS2Vec contains. These two tests form a separate group, and their p-values are adjusted for two tests.

| Method | Accuracy, 26 datasets | Accuracy, without the development datasets | F1, 26 datasets | F1, without the development datasets |
|:--|--:|--:|--:|--:|
| Random Forest with U(s) | +2.9 (p = 0.026) | +1.0 (p = 0.208) | +4.4 (p < 0.001) | +3.3 (p = 0.002) |
| XGBoost with U(s) | +3.0 (p = 0.026) | +1.3 (p = 0.208) | +3.2 (p = 0.008) | +1.9 (p = 0.055) |

## Differences on the single datasets

The tables contain the difference between HUS2Vec and the other method and, after ±, half the width of its 95% confidence interval according to the corrected resampled t-test. Significant differences, whose interval does not contain 0, are marked with \*. The chart shows the intervals for the three other methods with the highest mean accuracy.

![Difference in accuracy with 95% confidence intervals](figures/difference_intervals.png)

The triangles at the right edge stand for SynthOrder, where the difference from Random Forest and CoLES-800 is larger than 25 percentage points.

### Accuracy

| Dataset | Sqn2Vec-SIM | Sqn2Vec-SEP | Doc2Vec | CoLES-128 | CoLES-800 | Random Forest | XGBoost | Linear SVM | HUS2Vec-Size |
|:--|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| *Recorded utilities, classes from later purchases* |  |  |  |  |  |  |  |  |  |
| [Retail-Repeat](datasets/Retail-Repeat.md) | +5.8 ± 3.1\* | +4.6 ± 2.5\* | +4.5 ± 2.5\* | +1.6 ± 1.5\* | +1.0 ± 1.8 | +2.7 ± 1.6\* | +2.5 ± 1.7\* | +4.4 ± 1.6\* | +0.7 ± 1.3 |
| [Retail-Value](datasets/Retail-Value.md) | +5.3 ± 2.1\* | +5.4 ± 1.8\* | +5.4 ± 1.4\* | +0.1 ± 1.7 | −1.2 ± 1.1\* | +2.3 ± 1.9\* | +2.4 ± 1.2\* | +3.4 ± 1.4\* | +1.0 ± 1.5 |
| [Dunnhumby-Spend](datasets/Dunnhumby-Spend.md) | +4.0 ± 1.8\* | +6.9 ± 3.0\* | +3.3 ± 2.5\* | +0.8 ± 2.0 | +0.6 ± 2.0 | +1.3 ± 1.5 | +2.9 ± 2.6\* | +3.0 ± 1.6\* | −0.5 ± 1.4 |
| [TaFeng-Repeat](datasets/TaFeng-Repeat.md) | +3.0 ± 1.4\* | +3.2 ± 1.3\* | +3.4 ± 1.4\* | +3.5 ± 1.3\* | +2.5 ± 1.4\* | +2.4 ± 1.2\* | +3.4 ± 1.3\* | +7.3 ± 2.2\* | −1.2 ± 0.9\* |
| *Recorded utilities, classes from customer attributes* |  |  |  |  |  |  |  |  |  |
| [Retail-Country](datasets/Retail-Country.md) | +0.6 ± 0.6 | +1.1 ± 0.7\* | +0.8 ± 0.7\* | +0.7 ± 0.8 | +0.6 ± 0.7 | +2.1 ± 0.8\* | +0.6 ± 0.6\* | +2.6 ± 0.8\* | +4.1 ± 1.0\* |
| [TaFeng-Age](datasets/TaFeng-Age.md) | +0.8 ± 1.2 | +0.7 ± 1.3 | 0.0 ± 1.0 | +3.7 ± 2.0\* | +3.4 ± 1.9\* | +2.0 ± 1.3\* | +2.8 ± 1.6\* | +4.5 ± 0.8\* | +5.4 ± 1.1\* |
| [TaFeng-Area](datasets/TaFeng-Area.md) | +14.4 ± 1.1\* | +14.2 ± 1.4\* | +14.0 ± 1.0\* | +14.9 ± 1.6\* | +15.1 ± 1.8\* | +12.4 ± 0.9\* | +7.5 ± 0.7\* | +18.1 ± 1.7\* | +13.5 ± 1.1\* |
| [Dunnhumby-Age](datasets/Dunnhumby-Age.md) | +2.1 ± 6.7 | +1.5 ± 6.7 | +2.6 ± 6.7 | +1.8 ± 4.7 | +2.1 ± 4.5 | −0.6 ± 3.1 | +1.9 ± 4.2 | +1.4 ± 7.9 | −1.1 ± 5.0 |
| [Dunnhumby-Income](datasets/Dunnhumby-Income.md) | −5.2 ± 4.7\* | −4.9 ± 5.6 | −4.4 ± 5.5 | −4.6 ± 3.8\* | −4.2 ± 7.0 | −5.6 ± 5.9 | −7.1 ± 6.5\* | −1.6 ± 7.3 | −3.3 ± 5.8 |
| [Dunnhumby-Kids](datasets/Dunnhumby-Kids.md) | −1.4 ± 6.1 | −1.3 ± 5.8 | −0.9 ± 6.0 | +3.4 ± 2.4\* | −0.1 ± 4.9 | −0.9 ± 3.2 | +3.4 ± 4.1 | +1.6 ± 3.6 | +2.1 ± 4.5 |
| *Assigned utilities* |  |  |  |  |  |  |  |  |  |
| [Instacart-Return](datasets/Instacart-Return.md) | +2.4 ± 1.1\* | +3.2 ± 1.3\* | +2.4 ± 0.9\* | +1.3 ± 1.3\* | +0.6 ± 0.7 | +1.3 ± 1.0\* | +2.0 ± 1.0\* | +3.2 ± 1.5\* | −0.5 ± 0.7 |
| [Instacart-Basket](datasets/Instacart-Basket.md) | +7.7 ± 1.6\* | +8.6 ± 1.8\* | +8.7 ± 1.8\* | +3.1 ± 1.2\* | +1.4 ± 0.9\* | +6.4 ± 1.4\* | +7.7 ± 1.6\* | +11.9 ± 1.6\* | +0.1 ± 1.0 |
| [aslbu](datasets/aslbu.md) | +3.5 ± 4.7 | +4.7 ± 7.1 | +23.7 ± 7.3\* | +6.7 ± 9.6 | +4.4 ± 5.7 | +3.3 ± 7.5 | +8.4 ± 6.9\* | +1.6 ± 5.4 | +24.4 ± 6.3\* |
| [aslgt](datasets/aslgt.md) | +2.7 ± 1.5\* | +2.4 ± 0.8\* | +13.4 ± 2.8\* | +8.2 ± 1.8\* | +5.8 ± 1.0\* | +5.8 ± 1.9\* | +9.0 ± 1.9\* | +8.0 ± 1.8\* | +57.6 ± 1.4\* |
| [auslan2](datasets/auslan2.md) | 0.0 ± 4.9 | −0.5 ± 3.8 | +12.5 ± 6.6\* | +5.0 ± 8.1 | +3.0 ± 9.9 | +2.0 ± 11.5 | +2.5 ± 10.5 | −0.5 ± 8.3 | +10.5 ± 3.0\* |
| [context](datasets/context.md) | +2.1 ± 11.4 | +7.1 ± 11.4 | +1.3 ± 6.8 | +0.8 ± 5.7 | −1.3 ± 5.4 | −1.3 ± 3.6 | −0.4 ± 4.8 | −1.7 ± 5.5 | +24.6 ± 9.5\* |
| [news](datasets/news.md) | +1.0 ± 0.4\* | +1.0 ± 0.6\* | +0.7 ± 0.6\* | +6.3 ± 1.2\* | +5.0 ± 1.1\* | +1.8 ± 0.6\* | +3.0 ± 0.6\* | +2.3 ± 1.2\* | +70.6 ± 1.5\* |
| [pioneer](datasets/pioneer.md) | +3.1 ± 3.4 | +10.6 ± 6.9\* | +21.3 ± 5.5\* | +6.9 ± 4.8\* | +8.8 ± 5.5\* | −0.6 ± 2.1 | −0.6 ± 2.1 | 0.0 ± 0.0 | +36.3 ± 4.1\* |
| [reuters](datasets/reuters.md) | +0.8 ± 1.1 | +0.7 ± 1.7 | +0.5 ± 1.6 | +9.3 ± 3.0\* | +5.2 ± 2.7\* | +1.0 ± 1.4 | +2.1 ± 2.3 | +1.3 ± 2.6 | +51.6 ± 3.8\* |
| [skating](datasets/skating.md) | −0.9 ± 6.0 | −0.4 ± 6.0 | +4.9 ± 6.9 | +5.3 ± 6.6 | −0.4 ± 8.9 | +0.8 ± 8.2 | +10.0 ± 9.2\* | +5.7 ± 5.5\* | +10.8 ± 6.3\* |
| [unix](datasets/unix.md) | +1.4 ± 1.0\* | +2.6 ± 0.8\* | +2.0 ± 0.9\* | +2.0 ± 0.8\* | +2.3 ± 1.0\* | +0.9 ± 0.9\* | +1.1 ± 0.8\* | +7.6 ± 0.5\* | +41.3 ± 1.8\* |
| [webkb](datasets/webkb.md) | +2.1 ± 1.5\* | +4.0 ± 1.6\* | +3.7 ± 1.0\* | +15.3 ± 1.7\* | +11.5 ± 2.2\* | +4.9 ± 1.0\* | +2.6 ± 1.2\* | +7.3 ± 1.7\* | +49.7 ± 2.2\* |
| *Synthetic data* |  |  |  |  |  |  |  |  |  |
| [Synth](datasets/Synth.md) | +6.4 ± 1.6\* | +6.0 ± 1.4\* | +9.7 ± 2.0\* | +1.6 ± 2.0 | +1.3 ± 1.8 | −1.0 ± 1.2 | −0.2 ± 1.3 | +1.7 ± 1.3\* | +39.2 ± 2.9\* |
| [Synth5](datasets/Synth5.md) | +14.6 ± 2.2\* | +15.7 ± 3.3\* | +21.0 ± 2.7\* | +1.2 ± 1.3 | +0.4 ± 1.1 | −0.4 ± 0.9 | −0.2 ± 1.7 | +2.0 ± 1.3\* | +43.8 ± 3.4\* |
| [SynthHard](datasets/SynthHard.md) | +7.9 ± 3.6\* | +7.8 ± 3.4\* | +9.6 ± 3.3\* | +1.8 ± 3.5 | +2.0 ± 1.8\* | −0.3 ± 2.9 | +0.5 ± 2.9 | +1.9 ± 2.2 | +21.9 ± 4.4\* |
| [SynthOrder](datasets/SynthOrder.md) | +17.6 ± 3.6\* | +20.3 ± 4.0\* | +38.2 ± 4.3\* | +33.2 ± 3.4\* | +34.5 ± 3.9\* | +39.3 ± 5.4\* | +41.0 ± 4.4\* | +40.7 ± 5.1\* | +38.2 ± 4.9\* |

### F1

| Dataset | Sqn2Vec-SIM | Sqn2Vec-SEP | Doc2Vec | CoLES-128 | CoLES-800 | Random Forest | XGBoost | Linear SVM | HUS2Vec-Size |
|:--|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| *Recorded utilities, classes from later purchases* |  |  |  |  |  |  |  |  |  |
| [Retail-Repeat](datasets/Retail-Repeat.md) | +5.9 ± 3.1\* | +4.7 ± 2.5\* | +4.6 ± 2.5\* | +1.6 ± 1.5\* | +1.1 ± 1.8 | +3.3 ± 1.7\* | +2.5 ± 1.7\* | +4.4 ± 1.6\* | +0.7 ± 1.3 |
| [Retail-Value](datasets/Retail-Value.md) | +9.4 ± 2.7\* | +11.2 ± 2.4\* | +10.7 ± 2.1\* | −0.2 ± 2.4 | −1.7 ± 1.8 | +2.2 ± 2.4 | +3.2 ± 1.4\* | +6.2 ± 1.7\* | +9.5 ± 2.4\* |
| [Dunnhumby-Spend](datasets/Dunnhumby-Spend.md) | +4.0 ± 1.9\* | +6.9 ± 3.0\* | +3.3 ± 2.4\* | +0.8 ± 2.0 | +0.6 ± 2.0 | +1.3 ± 1.5 | +2.9 ± 2.7\* | +3.1 ± 1.6\* | −0.4 ± 1.4 |
| [TaFeng-Repeat](datasets/TaFeng-Repeat.md) | +8.1 ± 1.8\* | +9.5 ± 1.6\* | +8.3 ± 1.5\* | +5.4 ± 1.6\* | +3.9 ± 1.5\* | +6.6 ± 1.6\* | +6.2 ± 1.6\* | +7.6 ± 2.0\* | −1.6 ± 1.0\* |
| *Recorded utilities, classes from customer attributes* |  |  |  |  |  |  |  |  |  |
| [Retail-Country](datasets/Retail-Country.md) | +2.5 ± 3.3 | +4.7 ± 3.1\* | +3.2 ± 3.2\* | +3.0 ± 3.4 | +2.7 ± 3.0 | +13.6 ± 4.0\* | +2.5 ± 2.6 | +14.1 ± 4.5\* | +33.4 ± 4.5\* |
| [TaFeng-Age](datasets/TaFeng-Age.md) | +3.2 ± 1.3\* | +3.3 ± 1.1\* | +2.7 ± 1.2\* | +5.3 ± 1.9\* | +6.0 ± 1.9\* | +4.9 ± 1.5\* | +3.8 ± 1.4\* | +2.4 ± 1.0\* | +11.6 ± 1.1\* |
| [TaFeng-Area](datasets/TaFeng-Area.md) | +9.4 ± 0.9\* | +9.2 ± 0.9\* | +9.2 ± 1.0\* | +7.5 ± 1.2\* | +7.6 ± 1.2\* | +5.7 ± 0.9\* | +4.3 ± 0.5\* | +5.6 ± 1.2\* | +9.0 ± 1.1\* |
| [Dunnhumby-Age](datasets/Dunnhumby-Age.md) | −6.8 ± 6.7\* | −5.1 ± 8.2 | −7.1 ± 7.1 | −0.1 ± 4.8 | +1.5 ± 4.5 | +7.9 ± 4.8\* | +4.2 ± 4.1\* | +1.9 ± 6.8 | +12.2 ± 4.4\* |
| [Dunnhumby-Income](datasets/Dunnhumby-Income.md) | −6.5 ± 5.5\* | −5.1 ± 6.5 | −5.3 ± 5.9 | −4.5 ± 4.9 | −4.3 ± 8.5 | +0.6 ± 5.9 | −6.6 ± 6.9 | −1.3 ± 7.5 | +8.9 ± 6.6\* |
| [Dunnhumby-Kids](datasets/Dunnhumby-Kids.md) | −5.3 ± 6.6 | −4.3 ± 6.5 | −4.5 ± 6.7 | +4.8 ± 2.9\* | +1.8 ± 6.6 | −1.5 ± 5.1 | +5.4 ± 5.4 | +3.1 ± 5.7 | +19.0 ± 7.0\* |
| *Assigned utilities* |  |  |  |  |  |  |  |  |  |
| [Instacart-Return](datasets/Instacart-Return.md) | +8.8 ± 1.8\* | +11.7 ± 2.3\* | +8.1 ± 1.3\* | +2.9 ± 1.8\* | +2.1 ± 1.1\* | +2.0 ± 1.5\* | +4.0 ± 1.3\* | +4.3 ± 2.2\* | +1.1 ± 1.1\* |
| [Instacart-Basket](datasets/Instacart-Basket.md) | +7.7 ± 1.6\* | +8.6 ± 1.8\* | +8.7 ± 1.8\* | +3.1 ± 1.2\* | +1.4 ± 0.9\* | +6.7 ± 1.4\* | +7.7 ± 1.6\* | +12.2 ± 1.6\* | +0.1 ± 1.0 |
| [aslbu](datasets/aslbu.md) | +4.8 ± 2.9\* | +6.9 ± 4.8\* | +27.7 ± 4.8\* | −0.1 ± 13.4 | +4.3 ± 4.1\* | −1.8 ± 8.7 | +5.0 ± 6.4 | −2.1 ± 9.8 | +26.2 ± 5.4\* |
| [aslgt](datasets/aslgt.md) | +2.4 ± 1.9\* | +1.5 ± 1.5\* | +16.3 ± 3.1\* | +12.6 ± 3.5\* | +7.8 ± 3.3\* | +8.4 ± 2.6\* | +13.3 ± 3.4\* | +11.5 ± 3.2\* | +78.0 ± 2.3\* |
| [auslan2](datasets/auslan2.md) | +2.0 ± 5.0 | +3.4 ± 2.9\* | +18.7 ± 4.5\* | +5.1 ± 8.1 | +2.3 ± 10.6 | +1.7 ± 10.9 | +1.3 ± 9.6 | −1.2 ± 7.3 | +13.4 ± 2.4\* |
| [context](datasets/context.md) | +2.8 ± 12.5 | +7.8 ± 12.5 | +1.2 ± 6.9 | +0.7 ± 5.9 | −1.2 ± 5.3 | −1.2 ± 3.6 | −0.3 ± 5.2 | −1.5 ± 5.5 | +27.4 ± 12.3\* |
| [news](datasets/news.md) | +1.0 ± 0.5\* | +1.0 ± 0.6\* | +0.7 ± 0.6\* | +6.3 ± 1.2\* | +5.0 ± 1.1\* | +1.8 ± 0.6\* | +3.0 ± 0.6\* | +2.3 ± 1.2\* | +72.5 ± 1.4\* |
| [pioneer](datasets/pioneer.md) | +4.0 ± 4.7 | +24.6 ± 17.8\* | +46.2 ± 7.3\* | +6.9 ± 5.0\* | +9.5 ± 6.7\* | −0.6 ± 2.1 | −0.6 ± 2.1 | +0.5 ± 1.7 | +69.7 ± 9.3\* |
| [reuters](datasets/reuters.md) | +0.8 ± 1.1 | +0.7 ± 1.7 | +0.5 ± 1.6 | +9.3 ± 3.0\* | +5.2 ± 2.7\* | +1.0 ± 1.4 | +2.1 ± 2.3 | +1.3 ± 2.6 | +56.2 ± 4.8\* |
| [skating](datasets/skating.md) | −1.7 ± 6.7 | −0.2 ± 5.6 | +9.7 ± 6.6\* | +5.4 ± 6.1 | −0.7 ± 10.1 | +1.8 ± 7.7 | +9.6 ± 9.1\* | +6.1 ± 5.9\* | +16.5 ± 6.0\* |
| [unix](datasets/unix.md) | +1.8 ± 1.3\* | +3.6 ± 1.2\* | +2.8 ± 1.5\* | +2.7 ± 0.9\* | +3.0 ± 1.4\* | +1.3 ± 1.4 | +1.3 ± 1.2\* | +10.3 ± 1.0\* | +63.0 ± 1.8\* |
| [webkb](datasets/webkb.md) | +2.8 ± 1.9\* | +4.7 ± 1.9\* | +4.3 ± 1.0\* | +18.3 ± 2.0\* | +13.7 ± 2.8\* | +7.1 ± 1.4\* | +3.0 ± 1.5\* | +8.6 ± 2.0\* | +65.5 ± 2.3\* |
| *Synthetic data* |  |  |  |  |  |  |  |  |  |
| [Synth](datasets/Synth.md) | +6.4 ± 1.6\* | +6.1 ± 1.4\* | +9.8 ± 2.0\* | +1.6 ± 2.0 | +1.3 ± 1.8 | −1.1 ± 1.2 | −0.2 ± 1.3 | +1.7 ± 1.3\* | +39.7 ± 3.0\* |
| [Synth5](datasets/Synth5.md) | +14.6 ± 2.2\* | +15.8 ± 3.3\* | +21.1 ± 2.6\* | +1.1 ± 1.3 | +0.4 ± 1.1 | −0.4 ± 0.9 | −0.2 ± 1.7 | +2.0 ± 1.3\* | +47.0 ± 3.5\* |
| [SynthHard](datasets/SynthHard.md) | +7.9 ± 3.6\* | +7.9 ± 3.5\* | +9.7 ± 3.4\* | +1.8 ± 3.6 | +2.0 ± 1.9\* | −0.4 ± 2.9 | +0.4 ± 2.9 | +1.9 ± 2.2 | +23.7 ± 4.4\* |
| [SynthOrder](datasets/SynthOrder.md) | +17.7 ± 3.5\* | +20.4 ± 4.0\* | +38.3 ± 4.4\* | +33.2 ± 3.3\* | +34.5 ± 3.9\* | +39.4 ± 5.4\* | +40.9 ± 4.4\* | +40.7 ± 5.1\* | +38.3 ± 5.0\* |

## Random seeds

The ten splits are drawn with the seeds 1 to 10 and are the same for all methods. The vectors in the paper were trained with seed 1. For HUS2Vec, the training was repeated with the seeds 2 and 3. The splits, the patterns and the assigned utilities did not change, and the other methods were trained with one seed.

| Dataset | Accuracy, seed 1 | Accuracy, seed 2 | Accuracy, seed 3 | F1, seed 1 | F1, seed 2 | F1, seed 3 |
|:--|--:|--:|--:|--:|--:|--:|
| *Recorded utilities, classes from later purchases* |  |  |  |  |  |  |
| [Retail-Repeat](datasets/Retail-Repeat.md) | 0.715 | 0.710 | 0.709 | 0.715 | 0.709 | 0.708 |
| [Retail-Value](datasets/Retail-Value.md) | 0.621 | 0.620 | 0.624 | 0.565 | 0.566 | 0.568 |
| [Dunnhumby-Spend](datasets/Dunnhumby-Spend.md) | 0.829 | 0.823 | 0.824 | 0.829 | 0.822 | 0.824 |
| [TaFeng-Repeat](datasets/TaFeng-Repeat.md) | 0.656 | 0.657 | 0.658 | 0.631 | 0.632 | 0.634 |
| *Recorded utilities, classes from customer attributes* |  |  |  |  |  |  |
| [Retail-Country](datasets/Retail-Country.md) | 0.952 | 0.952 | 0.951 | 0.811 | 0.812 | 0.808 |
| [TaFeng-Age](datasets/TaFeng-Age.md) | 0.261 | 0.262 | 0.261 | 0.183 | 0.186 | 0.185 |
| [TaFeng-Area](datasets/TaFeng-Area.md) | 0.579 | 0.582 | 0.582 | 0.214 | 0.215 | 0.217 |
| [Dunnhumby-Age](datasets/Dunnhumby-Age.md) | 0.351 | 0.340 | 0.340 | 0.212 | 0.187 | 0.205 |
| [Dunnhumby-Income](datasets/Dunnhumby-Income.md) | 0.453 | 0.458 | 0.466 | 0.426 | 0.431 | 0.439 |
| [Dunnhumby-Kids](datasets/Dunnhumby-Kids.md) | 0.663 | 0.670 | 0.665 | 0.590 | 0.598 | 0.592 |
| *Assigned utilities* |  |  |  |  |  |  |
| [Instacart-Return](datasets/Instacart-Return.md) | 0.750 | 0.748 | 0.751 | 0.627 | 0.625 | 0.628 |
| [Instacart-Basket](datasets/Instacart-Basket.md) | 0.754 | 0.752 | 0.753 | 0.754 | 0.752 | 0.753 |
| [aslbu](datasets/aslbu.md) | 0.651 | 0.647 | 0.642 | 0.402 | 0.400 | 0.388 |
| [aslgt](datasets/aslgt.md) | 0.850 | 0.849 | 0.849 | 0.816 | 0.814 | 0.815 |
| [auslan2](datasets/auslan2.md) | 0.300 | 0.285 | 0.300 | 0.260 | 0.244 | 0.259 |
| [context](datasets/context.md) | 0.925 | 0.921 | 0.929 | 0.922 | 0.918 | 0.926 |
| [news](datasets/news.md) | 0.990 | 0.990 | 0.989 | 0.990 | 0.990 | 0.989 |
| [pioneer](datasets/pioneer.md) | 0.994 | 0.994 | 0.994 | 0.994 | 0.994 | 0.994 |
| [reuters](datasets/reuters.md) | 0.978 | 0.980 | 0.979 | 0.978 | 0.980 | 0.979 |
| [skating](datasets/skating.md) | 0.311 | 0.306 | 0.313 | 0.306 | 0.301 | 0.309 |
| [unix](datasets/unix.md) | 0.932 | 0.932 | 0.932 | 0.917 | 0.917 | 0.916 |
| [webkb](datasets/webkb.md) | 0.936 | 0.936 | 0.937 | 0.931 | 0.931 | 0.932 |
| *Synthetic data* |  |  |  |  |  |  |
| [Synth](datasets/Synth.md) | 0.755 | 0.757 | 0.754 | 0.755 | 0.757 | 0.754 |
| [Synth5](datasets/Synth5.md) | 0.701 | 0.701 | 0.700 | 0.700 | 0.700 | 0.699 |
| [SynthHard](datasets/SynthHard.md) | 0.524 | 0.523 | 0.521 | 0.523 | 0.522 | 0.520 |
| [SynthOrder](datasets/SynthOrder.md) | 0.727 | 0.723 | 0.724 | 0.727 | 0.723 | 0.724 |
| Mean | 0.698 | 0.697 | 0.698 | 0.645 | 0.643 | 0.645 |

No difference between seed 1 and another seed is significant on any dataset. The next table shows how the seed influences the comparison with the other methods. It contains the largest adjusted p-value of each group of tests. In the last column, the results of the three seeds are averaged first.

| Tests | Seed 1 | Seed 2 | Seed 3 | Mean of the three seeds |
|:--|--:|--:|--:|--:|
| Nine methods, 26 datasets, accuracy | 0.002 | 0.006 | 0.002 | 0.003 |
| Nine methods, without the development datasets, accuracy | 0.029 | 0.087 | 0.036 | 0.045 |
| Nine methods, 26 datasets, F1 | 0.001 | 0.002 | <0.001 | 0.001 |
| Nine methods, without the development datasets, F1 | 0.032 | 0.055 | 0.029 | 0.040 |
| Random Forest and XGBoost with U(s), 26 datasets, accuracy | 0.026 | 0.076 | 0.044 | 0.041 |
| Random Forest and XGBoost with U(s), 26 datasets, F1 | 0.008 | 0.071 | 0.008 | 0.015 |

## HUSPs on new sequences

This comparison shows whether patterns with a high utility keep it on sequences that were not used for mining. In each split, the HUSPs and the patterns of Sqn2Vec were mined from the training sequences. The same number of both was then measured on the test sequences, namely the HUSPs with the highest utility and the patterns of Sqn2Vec with the highest support. The ratio is the median utility of the HUSPs divided by that of the patterns of Sqn2Vec. All values are means over the ten splits.

| Dataset | Patterns of each kind | Ratio, training sequences | Ratio, test sequences | Range over the splits, test sequences |
|:--|--:|--:|--:|--:|
| [Retail-Repeat](datasets/Retail-Repeat.md) | 894 | 2.5 | 1.9 | 1.2 to 2.7 |
| [Retail-Value](datasets/Retail-Value.md) | 929 | 2.5 | 1.8 | 1.2 to 2.5 |
| [Dunnhumby-Spend](datasets/Dunnhumby-Spend.md) | 1,058 | 7.6 | 7.4 | 6.6 to 9.1 |
| [TaFeng-Repeat](datasets/TaFeng-Repeat.md) | 39 | 1.9 | 1.9 | 1.7 to 2.2 |
| [Retail-Country](datasets/Retail-Country.md) | 1,130 | 2.5 | 2.1 | 1.6 to 2.8 |
| [TaFeng-Age](datasets/TaFeng-Age.md) | 90 | 1.8 | 1.8 | 1.7 to 2.1 |
| [TaFeng-Area](datasets/TaFeng-Area.md) | 89 | 1.8 | 1.8 | 1.7 to 1.9 |
| [Dunnhumby-Age](datasets/Dunnhumby-Age.md) | 1,156 | 8.5 | 7.8 | 5.0 to 9.9 |
| [Dunnhumby-Income](datasets/Dunnhumby-Income.md) | 1,173 | 8.5 | 8.6 | 6.0 to 11.2 |
| [Dunnhumby-Kids](datasets/Dunnhumby-Kids.md) | 1,146 | 8.4 | 9.3 | 7.7 to 11.9 |

The ratio on the test sequences is larger than 1 in all 100 splits.
