# Parts of HUS2Vec

HUS2Vec combines three learned vectors of a sequence with features that are computed from the utilities. The vectors belong to the items ($f_s^I$), the levels of their utility ($f_s^V$) and the HUSPs ($f_s^P$). The computed parts are the utility profile $U(s)$, one feature for each HUSP in $H(s)$ and one for each item in $T(s)$. On this page, single parts are left out or replaced. All versions use the same ten splits and a linear SVM with C = 0.1.

## Versions of HUS2Vec

Every cell contains the mean accuracy and the mean F1. The number of datasets is given in parentheses. Later purchases and Attributes are the two groups of datasets with recorded utilities, and Others are the twelve datasets with assigned utilities and the four synthetic ones. The complete method is bold where it is the best version. W/T/L is the number of datasets on which its accuracy is significantly higher, not significantly different and significantly lower than that of the version in the row (corrected resampled t-test, p < 0.05).

In the last three rows, the HUSPs are replaced by the patterns of Sqn2Vec, all utilities are set to 1 after the HUSPs have been mined, or both.

| Representation | All (26), accuracy / F1 | W/T/L | Later purchases (4) | Attributes (6) | Others (16) |
|:--|:--:|:--:|:--:|:--:|:--:|
| HUS2Vec | **0.698** / 0.645 |  | 0.705 / 0.685 | 0.543 / 0.406 | 0.755 / 0.725 |
| without $f_s^V$ | 0.693 / 0.642 | **1**/25/0 | 0.705 / 0.685 | 0.521 / 0.394 | 0.755 / 0.725 |
| without $f_s^I$, $f_s^V$, $f_s^P$ | 0.687 / 0.626 | **9**/17/0 | 0.709 / 0.689 | 0.513 / 0.349 | 0.747 / 0.715 |
| only $f_s^I$, $f_s^V$, $f_s^P$ | 0.687 / 0.624 | **9**/17/0 | 0.680 / 0.641 | 0.542 / 0.393 | 0.744 / 0.707 |
| $f_s^I$, $f_s^P$ trained by PV-DBOW | 0.697 / 0.644 | **1**/25/0 | 0.707 / 0.686 | 0.542 / 0.407 | 0.753 / 0.723 |
| without $U(s)$ | 0.691 / 0.632 | **6**/20/0 | 0.679 / 0.646 | 0.544 / 0.400 | 0.748 / 0.715 |
| only $U(s)$ | 0.522 / 0.424 | **16**/9/1 | 0.709 / 0.689 | 0.492 / 0.273 | 0.486 / 0.414 |
| without $H(s)$ and $T(s)$ | 0.695 / 0.640 | 2/22/2 | 0.713 / 0.692 | 0.542 / 0.402 | 0.748 / 0.716 |
| without patterns | 0.676 / 0.619 | **4**/22/0 | 0.703 / 0.683 | 0.554 / 0.417 | 0.714 / 0.679 |
| Sqn2Vec patterns | 0.698 / 0.647 | **1**/25/0 | 0.699 / 0.679 | 0.546 / 0.420 | 0.755 / 0.724 |
| HUSPs, utilities = 1 | 0.694 / 0.642 | **2**/24/0 | 0.702 / 0.681 | 0.522 / 0.394 | 0.756 / 0.725 |
| Sqn2Vec patterns, utilities = 1 | 0.694 / 0.644 | **4**/21/1 | 0.693 / 0.672 | 0.527 / 0.410 | 0.757 / 0.725 |

The next table names the datasets on which the difference is significant, with the difference in percentage points.

| Representation | HUS2Vec more accurate | HUS2Vec less accurate |
|:--|:--|:--|
| without $f_s^V$ | TaFeng-Area (13.4) | none |
| without $f_s^I$, $f_s^V$, $f_s^P$ | TaFeng-Area (13.0), aslbu (3.7), news (2.0), aslgt (1.7), TaFeng-Age (1.5), reuters (1.4), webkb (1.1), unix (1.0), Retail-Country (0.9) | none |
| only $f_s^I$, $f_s^V$, $f_s^P$ | Instacart-Basket (6.1), SynthOrder (3.3), TaFeng-Repeat (3.2), Instacart-Return (2.5), Dunnhumby-Spend (2.3), Retail-Value (2.2), Retail-Repeat (2.1), Retail-Country (0.7), webkb (0.5) | none |
| $f_s^I$, $f_s^P$ trained by PV-DBOW | news (0.4) | none |
| without $U(s)$ | Instacart-Basket (6.9), TaFeng-Repeat (3.2), Retail-Value (2.5), Instacart-Return (2.5), Retail-Repeat (2.4), Dunnhumby-Spend (2.3) | none |
| only $U(s)$ | news (64.2), aslgt (46.3), webkb (44.0), reuters (40.2), SynthOrder (37.5), Synth5 (36.3), Synth (35.6), pioneer (26.3), unix (25.0), aslbu (24.2), context (20.8), SynthHard (19.8), TaFeng-Area (13.8), skating (6.6), TaFeng-Age (5.6), Retail-Country (4.1) | TaFeng-Repeat (1.2) |
| without $H(s)$ and $T(s)$ | SynthOrder (4.8), aslgt (1.2) | Retail-Value (1.3), TaFeng-Repeat (0.6) |
| without patterns | SynthOrder (39.5), aslgt (8.8), Synth5 (1.5), webkb (1.3) | none |
| Sqn2Vec patterns | TaFeng-Age (1.2) | none |
| HUSPs, utilities = 1 | TaFeng-Area (13.3), Retail-Country (0.6) | none |
| Sqn2Vec patterns, utilities = 1 | TaFeng-Area (14.3), Retail-Value (1.9), Retail-Repeat (1.3), SynthOrder (1.0) | Dunnhumby-Income (4.3) |

## Vector of the utility levels

The vector $f_s^V$ is only used if it increases the accuracy on five folds of the training data, so the decision can differ between the ten splits. The table contains the datasets on which it was used at least once. On the other 14 datasets, it was not used in any split. The difference in accuracy is significant only on TaFeng-Area.

| Dataset | Splits with $f_s^V$ | Accuracy of HUS2Vec | Accuracy without $f_s^V$ |
|:--|--:|--:|--:|
| [TaFeng-Area](datasets/TaFeng-Area.md) | 10 of 10 | 0.579 | 0.446\* |
| [Retail-Country](datasets/Retail-Country.md) | 6 of 10 | 0.952 | 0.950 |
| [Dunnhumby-Kids](datasets/Dunnhumby-Kids.md) | 4 of 10 | 0.663 | 0.658 |
| [Retail-Repeat](datasets/Retail-Repeat.md) | 3 of 10 | 0.715 | 0.715 |
| [Dunnhumby-Income](datasets/Dunnhumby-Income.md) | 3 of 10 | 0.453 | 0.462 |
| [Retail-Value](datasets/Retail-Value.md) | 2 of 10 | 0.621 | 0.621 |
| [context](datasets/context.md) | 2 of 10 | 0.925 | 0.929 |
| [Dunnhumby-Spend](datasets/Dunnhumby-Spend.md) | 1 of 10 | 0.829 | 0.829 |
| [Dunnhumby-Age](datasets/Dunnhumby-Age.md) | 1 of 10 | 0.351 | 0.350 |
| [aslbu](datasets/aslbu.md) | 1 of 10 | 0.651 | 0.651 |
| [auslan2](datasets/auslan2.md) | 1 of 10 | 0.300 | 0.300 |
| [Synth5](datasets/Synth5.md) | 1 of 10 | 0.701 | 0.701 |

### Later customers of TaFeng-Area

Customers from different areas sometimes paid different prices for the same product on the same day. Random splits place customers who shopped on the same days in both the training and the test data. Two further tests show how much of the gain depends on this. The classifiers were trained on the customers whose last visit was before a given day and tested on those whose first visit was on this day or later. For comparison, the same customers were divided at random into parts of the same sizes, and the accuracies of four such splits were averaged. As in the other experiments, the vectors were learned from all sequences without their classes. The number of HUSPs was limited to 1,000, and $f_s^V$ was used without the test on five folds.

| Day | Customers divided | Training customers | Test customers | Share of the largest class | HUS2Vec with $f_s^V$ | HUS2Vec without $f_s^V$ | Gain, percentage points | Random Forest | XGBoost |
|:--|:--|--:|--:|--:|--:|--:|--:|--:|--:|
| January 1, 2001 | by the day | 730 | 864 | 0.433 | 0.381 | 0.359 | +2.2 | 0.413 | 0.339 |
|  | at random | 730 | 864 |  | 0.461 | 0.382 | +7.8 | 0.392 |  |
| January 16, 2001 | by the day | 1,259 | 436 | 0.447 | 0.381 | 0.339 | +4.1 | 0.417 | 0.344 |
|  | at random | 1,259 | 436 |  | 0.492 | 0.366 | +12.6 | 0.402 |  |

On later customers, $f_s^V$ adds 2.2 and 4.1 percentage points, compared with 7.8 and 12.6 points on random splits. The area of the later customers is hard to predict, and none of the methods is better than always predicting the largest class. XGBoost was not trained on the random splits.

## Sqn2Vec trained on the HUSPs

Sqn2Vec learns the vector of a sequence from its items and patterns without the utilities. If its own patterns are replaced by the HUSPs, the utilities only decide which patterns are used. The table contains the means over the 26 datasets. All settings are the same for both kinds of patterns. The mean accuracy changes by at most 0.3 percentage points, computed before rounding.

| Method | Accuracy, own patterns | Accuracy, HUSPs | F1, own patterns | F1, HUSPs |
|:--|--:|--:|--:|--:|
| Sqn2Vec-SIM | 0.659 | 0.657 | 0.604 | 0.600 |
| Sqn2Vec-SEP | 0.650 | 0.654 | 0.584 | 0.587 |
