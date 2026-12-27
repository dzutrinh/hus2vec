# HUS2Vec

Learning vector representations of high-utility sequences.

HUS2Vec represents every sequence of a quantitative sequence database, such as the purchases of a customer over time, as a vector that can be used for classification. It first mines the high-utility sequential patterns of the database and then learns vectors for the items, for the items at their utility level and for the patterns, without class labels. The utility of an item can be any positive value, for example a sales value, a duration or a number of clicks.

This repository contains the source code and the datasets of our experiments.

## Folders

| Folder | Content |
|---|---|
| `src/hus2vec/` | Java code that mines the patterns and trains the vectors |
| `scripts/` | Python code of the representation and its classifier (`hus2vec_represent.py`), the comparison with the baselines (`hus2vec_benchmark.py`) and the conversion of the datasets (`*_to_hus2vec.py`) |
| `datasets/` | One zip file per dataset with the sequences in the SPMF format and their classes. The sources are listed in [datasets/README.md](datasets/README.md). |
| `supplementary/` | Detailed results of the paper with charts for every dataset, see [Supplementary material](#supplementary-material) |

`build.sh` compiles the Java code, and `scripts/setup_python_env.sh` installs the Python packages listed in `requirements.txt`. In the code, HUS2Vec is called HUS2Vec-F.

## Supplementary material

The folder [supplementary](supplementary/README.md) contains the results of the paper in more detail:

| Page | Content |
|---|---|
| [Overview](supplementary/README.md) | Summary of the results, the methods and their settings, and the commands to repeat the experiments |
| [Results](supplementary/results.md) | Accuracy, precision, recall and F1 of all methods on the 26 datasets |
| [Parts](supplementary/parts.md) | Versions of HUS2Vec without single parts, use of the utility levels |
| [New sequences](supplementary/new_sequences.md) | Accuracy on sequences that were not used for training, HUSPs on these sequences |
| [Thresholds](supplementary/elbow.md) | Curves of the elbow method and the selected minimum utility and minimum support |
| [Statistics](supplementary/statistics.md) | Sources of the datasets, adjusted p-values, confidence intervals, results with other random seeds |
| [Datasets](supplementary/README.md#datasets) | One page per dataset with a description, all its results and its charts |

## License

The source code is available under the [MIT License](LICENSE). The license does not cover the datasets, which remain subject to the terms of their sources.

### Instacart data

The datasets Instacart-Return and Instacart-Basket of our experiments are **not part of this repository**. They were built from the Instacart Online Grocery Shopping Dataset 2017. Its [terms](https://gist.github.com/jeremystan/582eba13d6ee27ed465c43dc78934700) permit non-commercial use only and do not allow the data to be made available to third parties.

Anyone who wants to use these two datasets has to obtain the original files, accept the terms and build the datasets with `scripts/instacart_to_hus2vec.py`. The script expects the files `orders.csv`, `order_products__prior.csv` and `order_products__train.csv` in `datasets/Instacart/`.
