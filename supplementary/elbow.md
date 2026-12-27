# Thresholds selected by the elbow method

HUS2Vec needs a minimum utility and Sqn2Vec a minimum support. Both are selected by the elbow method, without the classes. For every threshold, the number of patterns is counted, down to the last threshold with at most 10,000 patterns. The elbow is the point of this curve that is farthest from the straight line between its two ends, where the axis of the threshold is logarithmic and both axes are scaled to the interval from 0 to 1. All patterns have a gap of at most 4 and a length of at most 5. On the 12 purchase datasets, the HUSPs also have to occur in at least 1% of the sequences. On the three Ta-Feng datasets, this leaves fewer than 1,000 HUSPs, and the curve ends there.

This command selects the minimum utility of a dataset and draws its curve:

```bash
python3 scripts/hus2vec_elbow.py --seq datasets/retail2_value.zip --support-floor 0.01 --chart curve.png
```

| Dataset | Minimum utility, share of the total utility | HUSPs | HUSPs with several itemsets | Minimum support, share of the sequences | Patterns of Sqn2Vec |
|:--|--:|--:|--:|--:|--:|
| *Recorded utilities, classes from later purchases* |  |  |  |  |  |
| [Retail-Repeat](datasets/Retail-Repeat.md) | 0.148% | 840 | 92.3% | 3.24% | 1,361 |
| [Retail-Value](datasets/Retail-Value.md) | 0.148% | 840 | 92.3% | 3.24% | 1,361 |
| [Dunnhumby-Spend](datasets/Dunnhumby-Spend.md) | 0.152% | 1,384 | 99.9% | 6.96% | 1,078 |
| [TaFeng-Repeat](datasets/TaFeng-Repeat.md) | 0.102% | 38 | 0.0% | 0.550% | 1,214 |
| *Recorded utilities, classes from customer attributes* |  |  |  |  |  |
| [Retail-Country](datasets/Retail-Country.md) | 0.129% | 1,092 | 93.9% | 3.59% | 1,265 |
| [TaFeng-Age](datasets/TaFeng-Age.md) | 0.0671% | 90 | 16.7% | 0.775% | 1,254 |
| [TaFeng-Area](datasets/TaFeng-Area.md) | 0.0676% | 91 | 17.6% | 0.780% | 1,248 |
| [Dunnhumby-Age](datasets/Dunnhumby-Age.md) | 0.159% | 1,594 | 99.9% | 14.4% | 1,156 |
| [Dunnhumby-Income](datasets/Dunnhumby-Income.md) | 0.159% | 1,594 | 99.9% | 14.4% | 1,156 |
| [Dunnhumby-Kids](datasets/Dunnhumby-Kids.md) | 0.159% | 1,594 | 99.9% | 14.4% | 1,156 |
| *Assigned utilities* |  |  |  |  |  |
| [Instacart-Return](datasets/Instacart-Return.md) | 0.0794% | 1,247 | 95.1% | 3.75% | 996 |
| [Instacart-Basket](datasets/Instacart-Basket.md) | 0.0794% | 1,247 | 95.1% | 3.75% | 996 |
| [aslbu](datasets/aslbu.md) | 0.339% | 955 | 91.8% | 1.65% | 855 |
| [aslgt](datasets/aslgt.md) | 0.291% | 1,456 | 94.7% | 4.71% | 1,208 |
| [auslan2](datasets/auslan2.md) | 1.58% | 2,354 | 99.6% | 4.00% | 883 |
| [context](datasets/context.md) | 3.50% | 833 | 100.0% | 49.2% | 1,469 |
| [news](datasets/news.md) | 0.0370% | 1,042 | 73.1% | 2.33% | 1,217 |
| [pioneer](datasets/pioneer.md) | 0.400% | 996 | 91.0% | 5.63% | 721 |
| [reuters](datasets/reuters.md) | 0.107% | 1,591 | 93.4% | 3.56% | 890 |
| [skating](datasets/skating.md) | 1.55% | 1,561 | 99.0% | 17.2% | 1,545 |
| [unix](datasets/unix.md) | 0.707% | 1,661 | 99.7% | 4.77% | 1,597 |
| [webkb](datasets/webkb.md) | 0.0420% | 1,260 | 74.1% | 2.38% | 1,486 |
| *Synthetic data* |  |  |  |  |  |
| [Synth](datasets/Synth.md) | 0.156% | 894 | 78.0% | 1.00% | 805 |
| [Synth5](datasets/Synth5.md) | 0.0816% | 906 | 58.5% | 0.450% | 938 |
| [SynthHard](datasets/SynthHard.md) | 0.144% | 872 | 75.5% | 0.867% | 750 |
| [SynthOrder](datasets/SynthOrder.md) | 0.192% | 614 | 73.1% | 1.30% | 567 |

Only the HUSPs with several itemsets describe an order. They are the majority on 23 of the 26 datasets. On the three Ta-Feng datasets, most of the HUSPs that occur in at least 1% of the sequences consist of a single itemset.

## HUSPs of HUS2Vec

![Number of HUSPs for every minimum utility on all datasets](figures/elbow_husps.png)

## Patterns of Sqn2Vec

![Number of patterns for every minimum support on all datasets](figures/elbow_sqn2vec.png)

## Comparison with a limit of 1,000 patterns

Instead of using the elbow method, one can also limit the number of patterns. To see how much the results depend on this choice, the experiments were repeated with at most 1,000 patterns. Starting from a high value, the threshold was multiplied by 0.8 as long as the next value gave no more than 1,000 patterns. The table contains the means over the 26 datasets. The accuracy and F1 of the three methods that use patterns change by less than 0.2 percentage points.

| Method | Accuracy, elbow method | Accuracy, at most 1,000 patterns | F1, elbow method | F1, at most 1,000 patterns |
|:--|--:|--:|--:|--:|
| HUS2Vec | 0.698 | 0.698 | 0.645 | 0.645 |
| Sqn2Vec-SIM | 0.659 | 0.658 | 0.604 | 0.603 |
| Sqn2Vec-SEP | 0.650 | 0.649 | 0.584 | 0.583 |
