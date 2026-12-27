# New sequences

A model is often applied to sequences that arrive after it has been trained, for example those of new customers. To test this on the ten datasets with recorded utilities, the minimum utility, the HUSPs and the vectors were determined from the training sequences of each split only. The vector of a test sequence was then computed with the stored token vectors.

The values in parentheses are obtained when the patterns and the vectors are learned from all sequences without their classes. Random Forest, XGBoost and HUS2Vec-Size have a single value because their features are computed from each sequence alone. HUS2Vec-SEP is Sqn2Vec-SEP trained on the HUSPs, whose vectors have to be inferred for new sequences. The best value of a dataset is bold, and \* marks a significant difference from HUS2Vec on new sequences (corrected resampled t-test, p < 0.05). W/T/L is the number of datasets on which HUS2Vec is significantly better, not significantly different and significantly worse.

## Accuracy

| Dataset | HUS2Vec | HUS2Vec-SEP | HUS2Vec-Size | Random Forest | XGBoost |
|:--|:--:|:--:|:--:|:--:|:--:|
| *Classes from later purchases* | | | | | |
| Retail-Repeat | **0.713** (0.715) | 0.637\* (0.679) | 0.708 | 0.689\* | 0.690\* |
| Retail-Value | **0.626** (0.621) | 0.530\* (0.585) | 0.610 | 0.598\* | 0.597\* |
| Dunnhumby-Spend | 0.829 (0.829) | 0.502\* (0.791) | **0.833** | 0.816 | 0.800\* |
| TaFeng-Repeat | 0.659 (0.656) | 0.597\* (0.623) | **0.668** | 0.632\* | 0.622\* |
| *Classes from customer attributes* | | | | | |
| Retail-Country | **0.949** (0.952) | 0.939\* (0.944) | 0.911\* | 0.931\* | 0.946 |
| TaFeng-Age | **0.257** (0.261) | 0.252 (0.262) | 0.207\* | 0.241\* | 0.233\* |
| TaFeng-Area | **0.562** (0.579) | 0.434\* (0.439) | 0.444\* | 0.455\* | 0.505\* |
| Dunnhumby-Age | 0.334 (0.351) | 0.314 (0.349) | **0.363** | 0.358 | 0.333 |
| Dunnhumby-Income | 0.476 (0.453) | 0.475 (0.501) | 0.486 | 0.509 | **0.524** |
| Dunnhumby-Kids | 0.650 (0.663) | 0.573 (0.654) | 0.641 | **0.671** | 0.629 |
| *All ten datasets* | | | | | |
| Mean | **0.605** (0.608) | 0.525 (0.583) | 0.587 | 0.590 | 0.588 |
| W/T/L |  | **6**/4/0 | **3**/7/0 | **6**/4/0 | **6**/4/0 |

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
