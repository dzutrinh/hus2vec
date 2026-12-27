# Supplementary material

This folder contains the detailed results of the paper on HUS2Vec for each of the 26 datasets. The paper only reports the most important ones. Every dataset has a page with the accuracy, precision, recall and F1 of all methods and the curves from which the thresholds were selected.

| Page | Content |
|:--|:--|
| [Results](results.md) | Accuracy, precision, recall and F1 of all methods on all datasets |
| [Parts](parts.md) | Versions of HUS2Vec without single parts, use of the utility levels, Sqn2Vec trained on the HUSPs |
| [New sequences](new_sequences.md) | Accuracy on sequences that were not used for training, HUSPs on these sequences |
| [Thresholds](elbow.md) | Minimum utility of HUS2Vec and minimum support of Sqn2Vec, selected by the elbow method, comparison with a limit of 1,000 patterns |
| [Statistics](statistics.md) | Sources of the datasets, adjusted p-values, confidence intervals, results with other random seeds |
| [Datasets](#datasets) | One page per dataset |

## Overview

The first table contains the means over the 26 datasets. W/T/L is the number of datasets on which the accuracy of HUS2Vec is significantly higher, not significantly different and significantly lower than that of the other method (corrected resampled t-test, p < 0.05).

| Method | Accuracy | Precision | Recall | F1 | W/T/L |
|:--|:--:|:--:|:--:|:--:|:--:|
| HUS2Vec | **0.698** | **0.667** | **0.646** | **0.645** |  |
| Sqn2Vec-SIM | 0.659 | 0.625 | 0.609 | 0.604 | **15**/10/1 |
| Sqn2Vec-SEP | 0.650 | 0.607 | 0.590 | 0.584 | **17**/9/0 |
| Doc2Vec | 0.621 | 0.574 | 0.558 | 0.549 | **19**/7/0 |
| CoLES-128 | 0.647 | 0.619 | 0.593 | 0.593 | **14**/11/1 |
| CoLES-800 | 0.658 | 0.633 | 0.603 | 0.603 | **12**/13/1 |
| Random Forest | 0.667 | 0.645 | 0.605 | 0.603 | **13**/13/0 |
| XGBoost | 0.657 | 0.626 | 0.600 | 0.600 | **16**/9/1 |
| Linear SVM | 0.645 | 0.613 | 0.590 | 0.589 | **17**/9/0 |
| HUS2Vec-Size | 0.490 | 0.385 | 0.395 | 0.360 | **17**/8/1 |

![Difference in accuracy between HUS2Vec and the other methods](figures/difference_accuracy.png)

Every point is one of the 26 datasets. Points to the right of the dashed line are datasets on which HUS2Vec is more accurate than the other method. A triangle at the right edge stands for a difference of more than 25 percentage points. The triangles belong to SynthOrder and, for HUS2Vec-Size, to 9 datasets.

## Datasets

The last column compares HUS2Vec with the nine other methods on this dataset. It contains the number of methods that are significantly less accurate than HUS2Vec, not significantly different and significantly more accurate.

| Dataset | Sequences | Items | Classes | Accuracy of HUS2Vec | F1 of HUS2Vec | Less accurate / same / more accurate methods |
|:--|--:|--:|--:|--:|--:|--:|
| *Recorded utilities, classes from later purchases* |  |  |  |  |  |  |
| [Retail-Repeat](datasets/Retail-Repeat.md) | 4,908 | 4,224 | 2 | 0.715 | 0.715 | 7/2/0 |
| [Retail-Value](datasets/Retail-Value.md) | 4,908 | 4,224 | 3 | 0.621 | 0.565 | 6/2/1 |
| [Dunnhumby-Spend](datasets/Dunnhumby-Spend.md) | 2,444 | 58,762 | 2 | 0.829 | 0.829 | 5/4/0 |
| [TaFeng-Repeat](datasets/TaFeng-Repeat.md) | 16,734 | 21,940 | 2 | 0.656 | 0.631 | 8/0/1 |
| *Recorded utilities, classes from customer attributes* |  |  |  |  |  |  |
| [Retail-Country](datasets/Retail-Country.md) | 5,852 | 4,619 | 2 | 0.952 | 0.811 | 6/3/0 |
| [TaFeng-Age](datasets/TaFeng-Age.md) | 13,802 | 22,693 | 10 | 0.261 | 0.183 | 6/3/0 |
| [TaFeng-Area](datasets/TaFeng-Area.md) | 13,468 | 22,596 | 7 | 0.579 | 0.214 | 9/0/0 |
| [Dunnhumby-Age](datasets/Dunnhumby-Age.md) | 801 | 52,182 | 6 | 0.351 | 0.212 | 0/9/0 |
| [Dunnhumby-Income](datasets/Dunnhumby-Income.md) | 801 | 52,182 | 3 | 0.453 | 0.426 | 0/6/3 |
| [Dunnhumby-Kids](datasets/Dunnhumby-Kids.md) | 801 | 52,182 | 2 | 0.663 | 0.590 | 1/8/0 |
| *Assigned utilities* |  |  |  |  |  |  |
| [Instacart-Return](datasets/Instacart-Return.md) | 10,000 | 35,361 | 2 | 0.750 | 0.627 | 7/2/0 |
| [Instacart-Basket](datasets/Instacart-Basket.md) | 10,000 | 35,361 | 2 | 0.754 | 0.754 | 8/1/0 |
| [aslbu](datasets/aslbu.md) | 424 | 250 | 7 | 0.651 | 0.402 | 3/6/0 |
| [aslgt](datasets/aslgt.md) | 3,464 | 94 | 40 | 0.850 | 0.816 | 9/0/0 |
| [auslan2](datasets/auslan2.md) | 200 | 16 | 10 | 0.300 | 0.260 | 2/7/0 |
| [context](datasets/context.md) | 240 | 94 | 5 | 0.925 | 0.922 | 1/8/0 |
| [news](datasets/news.md) | 4,976 | 27,881 | 5 | 0.990 | 0.990 | 9/0/0 |
| [pioneer](datasets/pioneer.md) | 160 | 178 | 3 | 0.994 | 0.994 | 5/4/0 |
| [reuters](datasets/reuters.md) | 1,010 | 6,380 | 4 | 0.978 | 0.978 | 3/6/0 |
| [skating](datasets/skating.md) | 530 | 82 | 7 | 0.311 | 0.306 | 3/6/0 |
| [unix](datasets/unix.md) | 5,472 | 1,697 | 4 | 0.932 | 0.917 | 9/0/0 |
| [webkb](datasets/webkb.md) | 4,199 | 7,770 | 4 | 0.936 | 0.931 | 9/0/0 |
| *Synthetic data* |  |  |  |  |  |  |
| [Synth](datasets/Synth.md) | 3,000 | 300 | 3 | 0.755 | 0.755 | 5/4/0 |
| [Synth5](datasets/Synth5.md) | 4,000 | 500 | 5 | 0.701 | 0.700 | 5/4/0 |
| [SynthHard](datasets/SynthHard.md) | 3,000 | 300 | 4 | 0.524 | 0.523 | 5/4/0 |
| [SynthOrder](datasets/SynthOrder.md) | 3,000 | 300 | 3 | 0.727 | 0.727 | 9/0/0 |

## Methods

All methods use the same ten stratified splits into 90% training and 10% test data. The settings are the same for all datasets, apart from the minimum support of the HUSPs, which is 1% of the sequences for the twelve purchase datasets and 0 for the others.

| Method | Input and settings | Classifier |
|:--|:--|:--|
| HUS2Vec | HUSPs and items with their utilities, vectors with 128 dimensions for each of the three kinds of tokens, 50 epochs. In the code it is called HUS2Vec-F. | Linear SVM, C = 0.1 |
| Sqn2Vec-SIM, Sqn2Vec-SEP | Items and sequential patterns without utilities, 128 dimensions, 50 epochs, trained with gensim | Linear SVM, C = 0.1 |
| Doc2Vec | Items without utilities, 128 dimensions, 50 epochs (PV-DBOW), trained with gensim | Linear SVM, C = 0.1 |
| CoLES-128, CoLES-800 | Items with their utilities, our implementation in PyTorch with 128 and 800 dimensions, 50 epochs but at least 2,000 steps. CoLES-128 was trained on the CPU, CoLES-800 on the GPU. | XGBoost |
| Random Forest | Number of occurrences and total utility of every item in a sequence | 500 trees |
| XGBoost | The same features | 300 trees with a depth of at most 6, learning rate 0.1, 80% of the rows and columns per tree |
| Linear SVM | The same features, divided by their largest value | C = 0.1 |
| HUS2Vec-Size | Four values that describe the size of a sequence: its total utility and its numbers of itemsets, item occurrences and different items | Linear SVM, C = 0.1 |

The vectors of CoLES are classified by XGBoost, since its authors also use boosted trees. With the linear SVM, the mean accuracy decreases from 0.647 to 0.636 for CoLES-128 and from 0.658 to 0.652 for CoLES-800.

## How to repeat the experiments

```bash
./build.sh
./scripts/setup_python_env.sh
.venv/bin/python3 scripts/hus2vec_benchmark.py --datasets retail2_value --support-floor 0.01
```

The Python script trains and classifies all methods on a dataset, except for CoLES-800, which has to be named with `--methods coles800_xgb`. The option `--support-floor 0.01` is only used for the purchase datasets.
