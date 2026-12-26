# Accuracy, precision, recall and F1 on all datasets

Every value is the mean over ten stratified splits into 90% training and 10% test data. All methods use the same splits. Precision, recall and F1 are macro averages, which means that all classes have the same weight. The best value of a dataset is bold, and * marks a significant difference from HUS2Vec (corrected resampled t-test, p < 0.05). The last row counts the datasets on which HUS2Vec is significantly better, not significantly different and significantly worse.

In the charts, every point is one of the 26 datasets. Points to the right of the dashed line are datasets on which HUS2Vec has the higher value.

## Accuracy

![Difference in accuracy between HUS2Vec and the other methods](figures/difference_accuracy.png)

A triangle at the right edge stands for a difference of more than 25 percentage points. The triangles belong to SynthOrder and, for HUS2Vec-Size, to 9 datasets.

| Dataset | HUS2Vec | Sqn2Vec-SIM | Sqn2Vec-SEP | Doc2Vec | CoLES-128 | CoLES-800 | Random Forest | XGBoost | Linear SVM | HUS2Vec-Size |
|:--|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| *Recorded utilities, classes from later purchases* |  |  |  |  |  |  |  |  |  |  |
| [Retail-Repeat](datasets/Retail-Repeat.md) | **0.715** | 0.658\* | 0.669\* | 0.670\* | 0.700\* | 0.705 | 0.689\* | 0.690\* | 0.672\* | 0.708 |
| [Retail-Value](datasets/Retail-Value.md) | 0.621 | 0.568\* | 0.567\* | 0.566\* | 0.619 | **0.633**\* | 0.598\* | 0.597\* | 0.587\* | 0.610 |
| [Dunnhumby-Spend](datasets/Dunnhumby-Spend.md) | 0.829 | 0.789\* | 0.760\* | 0.795\* | 0.821 | 0.823 | 0.816 | 0.800\* | 0.799\* | **0.833** |
| [TaFeng-Repeat](datasets/TaFeng-Repeat.md) | 0.656 | 0.625\* | 0.624\* | 0.622\* | 0.621\* | 0.631\* | 0.632\* | 0.622\* | 0.583\* | **0.668**\* |
| *Recorded utilities, classes from customer attributes* |  |  |  |  |  |  |  |  |  |  |
| [Retail-Country](datasets/Retail-Country.md) | **0.952** | 0.946 | 0.941\* | 0.944\* | 0.945 | 0.946 | 0.931\* | 0.946\* | 0.926\* | 0.911\* |
| [TaFeng-Age](datasets/TaFeng-Age.md) | **0.261** | 0.253 | 0.254 | **0.261** | 0.224\* | 0.227\* | 0.241\* | 0.233\* | 0.216\* | 0.207\* |
| [TaFeng-Area](datasets/TaFeng-Area.md) | **0.579** | 0.436\* | 0.438\* | 0.440\* | 0.431\* | 0.429\* | 0.455\* | 0.505\* | 0.399\* | 0.444\* |
| [Dunnhumby-Age](datasets/Dunnhumby-Age.md) | 0.351 | 0.330 | 0.336 | 0.325 | 0.334 | 0.330 | 0.358 | 0.333 | 0.338 | **0.363** |
| [Dunnhumby-Income](datasets/Dunnhumby-Income.md) | 0.453 | 0.505\* | 0.503 | 0.497 | 0.499\* | 0.495 | 0.509 | **0.524**\* | 0.470 | 0.486 |
| [Dunnhumby-Kids](datasets/Dunnhumby-Kids.md) | 0.663 | **0.676** | 0.675 | 0.671 | 0.629\* | 0.664 | 0.671 | 0.629 | 0.646 | 0.641 |
| *Assigned utilities* |  |  |  |  |  |  |  |  |  |  |
| [Instacart-Return](datasets/Instacart-Return.md) | 0.750 | 0.726\* | 0.718\* | 0.726\* | 0.737\* | 0.744 | 0.737\* | 0.730\* | 0.718\* | **0.755** |
| [Instacart-Basket](datasets/Instacart-Basket.md) | **0.754** | 0.677\* | 0.668\* | 0.667\* | 0.723\* | 0.740\* | 0.690\* | 0.677\* | 0.635\* | 0.753 |
| [aslbu](datasets/aslbu.md) | **0.651** | 0.616 | 0.605 | 0.414\* | 0.584 | 0.607 | 0.619 | 0.567\* | 0.635 | 0.407\* |
| [aslgt](datasets/aslgt.md) | **0.850** | 0.823\* | 0.826\* | 0.716\* | 0.768\* | 0.792\* | 0.792\* | 0.760\* | 0.770\* | 0.274\* |
| [auslan2](datasets/auslan2.md) | 0.300 | 0.300 | **0.305** | 0.175\* | 0.250 | 0.270 | 0.280 | 0.275 | **0.305** | 0.195\* |
| [context](datasets/context.md) | 0.925 | 0.904 | 0.854 | 0.913 | 0.917 | 0.938 | 0.938 | 0.929 | **0.942** | 0.679\* |
| [news](datasets/news.md) | **0.990** | 0.981\* | 0.980\* | 0.983\* | 0.927\* | 0.940\* | 0.972\* | 0.960\* | 0.967\* | 0.285\* |
| [pioneer](datasets/pioneer.md) | 0.994 | 0.963 | 0.888\* | 0.781\* | 0.925\* | 0.906\* | **1.000** | **1.000** | 0.994 | 0.631\* |
| [reuters](datasets/reuters.md) | **0.978** | 0.970 | 0.971 | 0.973 | 0.885\* | 0.926\* | 0.968 | 0.957 | 0.965 | 0.462\* |
| [skating](datasets/skating.md) | 0.311 | **0.321** | 0.315 | 0.262 | 0.258 | 0.315 | 0.304 | 0.211\* | 0.255\* | 0.204\* |
| [unix](datasets/unix.md) | **0.932** | 0.919\* | 0.907\* | 0.912\* | 0.912\* | 0.909\* | 0.923\* | 0.922\* | 0.856\* | 0.519\* |
| [webkb](datasets/webkb.md) | **0.936** | 0.915\* | 0.896\* | 0.899\* | 0.783\* | 0.821\* | 0.887\* | 0.911\* | 0.863\* | 0.439\* |
| *Synthetic data* |  |  |  |  |  |  |  |  |  |  |
| [Synth](datasets/Synth.md) | 0.755 | 0.691\* | 0.695\* | 0.658\* | 0.739 | 0.742 | **0.765** | 0.757 | 0.738\* | 0.363\* |
| [Synth5](datasets/Synth5.md) | 0.701 | 0.555\* | 0.543\* | 0.491\* | 0.689 | 0.697 | **0.704** | 0.703 | 0.681\* | 0.263\* |
| [SynthHard](datasets/SynthHard.md) | 0.524 | 0.445\* | 0.445\* | 0.428\* | 0.505 | 0.503\* | **0.527** | 0.519 | 0.505 | 0.304\* |
| [SynthOrder](datasets/SynthOrder.md) | **0.727** | 0.551\* | 0.524\* | 0.345\* | 0.395\* | 0.382\* | 0.334\* | 0.317\* | 0.320\* | 0.345\* |
| Mean | **0.698** | 0.659 | 0.650 | 0.621 | 0.647 | 0.658 | 0.667 | 0.657 | 0.645 | 0.490 |
| Better / same / worse |  | 15/10/1 | 17/9/0 | 19/7/0 | 14/11/1 | 12/13/1 | 13/13/0 | 16/9/1 | 17/9/0 | 17/8/1 |

## Precision

![Difference in precision between HUS2Vec and the other methods](figures/difference_precision.png)

A triangle at the right edge stands for a difference of more than 25 percentage points. The triangles belong to aslbu, pioneer, SynthOrder and, for HUS2Vec-Size, to 11 datasets.

| Dataset | HUS2Vec | Sqn2Vec-SIM | Sqn2Vec-SEP | Doc2Vec | CoLES-128 | CoLES-800 | Random Forest | XGBoost | Linear SVM | HUS2Vec-Size |
|:--|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| *Recorded utilities, classes from later purchases* |  |  |  |  |  |  |  |  |  |  |
| [Retail-Repeat](datasets/Retail-Repeat.md) | **0.715** | 0.656\* | 0.668\* | 0.669\* | 0.699\* | 0.704 | 0.693\* | 0.690\* | 0.681\* | 0.708 |
| [Retail-Value](datasets/Retail-Value.md) | 0.581 | 0.513\* | 0.508\* | 0.509\* | 0.588 | **0.604** | 0.552\* | 0.546\* | 0.540\* | 0.565 |
| [Dunnhumby-Spend](datasets/Dunnhumby-Spend.md) | 0.829 | 0.789\* | 0.761\* | 0.796\* | 0.822 | 0.823 | 0.817 | 0.801\* | 0.806\* | **0.836** |
| [TaFeng-Repeat](datasets/TaFeng-Repeat.md) | 0.635 | 0.593\* | 0.592\* | 0.588\* | 0.591\* | 0.604\* | 0.602\* | 0.590\* | 0.556\* | **0.649**\* |
| *Recorded utilities, classes from customer attributes* |  |  |  |  |  |  |  |  |  |  |
| [Retail-Country](datasets/Retail-Country.md) | **0.940** | 0.910\* | 0.890\* | 0.907\* | 0.913 | 0.917 | 0.932 | 0.915 | 0.837\* | 0.456\* |
| [TaFeng-Age](datasets/TaFeng-Age.md) | **0.226** | 0.189 | 0.199 | 0.192 | 0.168 | 0.176 | 0.199 | 0.201 | 0.173\* | 0.086\* |
| [TaFeng-Area](datasets/TaFeng-Area.md) | 0.309 | 0.144\* | 0.146\* | 0.147\* | 0.255 | 0.282 | **0.404** | 0.304 | 0.181\* | 0.256 |
| [Dunnhumby-Age](datasets/Dunnhumby-Age.md) | 0.231 | **0.286** | 0.268 | **0.286** | 0.256 | 0.214 | 0.137\* | 0.201 | 0.230 | 0.077\* |
| [Dunnhumby-Income](datasets/Dunnhumby-Income.md) | 0.441 | 0.498\* | 0.489 | 0.494 | 0.493\* | 0.496 | **0.541**\* | 0.532\* | 0.471 | 0.516 |
| [Dunnhumby-Kids](datasets/Dunnhumby-Kids.md) | 0.625 | **0.650** | 0.645 | 0.641 | 0.574\* | 0.630 | 0.636 | 0.576 | 0.609 | 0.420 |
| *Assigned utilities* |  |  |  |  |  |  |  |  |  |  |
| [Instacart-Return](datasets/Instacart-Return.md) | 0.705 | 0.670 | 0.644\* | 0.667\* | 0.680 | 0.700 | 0.677\* | 0.664\* | 0.638\* | **0.733**\* |
| [Instacart-Basket](datasets/Instacart-Basket.md) | **0.754** | 0.677\* | 0.669\* | 0.667\* | 0.723\* | 0.740\* | 0.694\* | 0.677\* | 0.641\* | **0.754** |
| [aslbu](datasets/aslbu.md) | 0.435 | 0.356\* | 0.335\* | 0.181\* | 0.400 | 0.381 | **0.448** | 0.366 | 0.436 | 0.121\* |
| [aslgt](datasets/aslgt.md) | **0.879** | 0.836\* | 0.855 | 0.710\* | 0.759\* | 0.800\* | 0.809\* | 0.736\* | 0.757\* | 0.033\* |
| [auslan2](datasets/auslan2.md) | 0.256 | 0.229 | 0.204\* | 0.052\* | 0.203 | 0.246 | 0.243 | 0.258 | **0.277** | 0.112\* |
| [context](datasets/context.md) | 0.928 | 0.919 | 0.852 | 0.926 | 0.925 | **0.952** | 0.949 | 0.940 | 0.951 | 0.712\* |
| [news](datasets/news.md) | **0.990** | 0.981\* | 0.980\* | 0.983\* | 0.928\* | 0.941\* | 0.973\* | 0.962\* | 0.968\* | 0.275\* |
| [pioneer](datasets/pioneer.md) | 0.997 | 0.982 | 0.785\* | 0.581\* | 0.947\* | 0.922\* | **1.000** | **1.000** | 0.989 | 0.262\* |
| [reuters](datasets/reuters.md) | **0.979** | 0.971 | 0.972 | 0.973 | 0.890\* | 0.930\* | 0.970 | 0.959 | 0.967 | 0.459\* |
| [skating](datasets/skating.md) | 0.306 | **0.335** | 0.315 | 0.221 | 0.256 | 0.332 | 0.311 | 0.214 | 0.254 | 0.149\* |
| [unix](datasets/unix.md) | **0.937** | 0.919\* | 0.911\* | 0.913\* | 0.913\* | 0.912\* | 0.926 | 0.922 | 0.869\* | 0.269\* |
| [webkb](datasets/webkb.md) | **0.940** | 0.913\* | 0.894\* | 0.896\* | 0.768\* | 0.815\* | 0.906\* | 0.913\* | 0.866\* | 0.297\* |
| *Synthetic data* |  |  |  |  |  |  |  |  |  |  |
| [Synth](datasets/Synth.md) | 0.757 | 0.692\* | 0.695\* | 0.658\* | 0.740 | 0.744 | **0.769** | 0.759 | 0.739\* | 0.361\* |
| [Synth5](datasets/Synth5.md) | 0.702 | 0.556\* | 0.545\* | 0.492\* | 0.692 | 0.699 | **0.710** | 0.705 | 0.683\* | 0.244\* |
| [SynthHard](datasets/SynthHard.md) | 0.524 | 0.445\* | 0.445\* | 0.427\* | 0.507 | 0.505\* | **0.532** | 0.520 | 0.505 | 0.307\* |
| [SynthOrder](datasets/SynthOrder.md) | **0.729** | 0.551\* | 0.524\* | 0.345\* | 0.395\* | 0.383\* | 0.334\* | 0.318\* | 0.320\* | 0.346\* |
| Mean | **0.667** | 0.625 | 0.607 | 0.574 | 0.619 | 0.633 | 0.645 | 0.626 | 0.613 | 0.385 |
| Better / same / worse |  | 16/9/1 | 18/8/0 | 19/7/0 | 11/14/1 | 10/16/0 | 10/15/1 | 10/15/1 | 16/10/0 | 17/7/2 |

## Recall

![Difference in recall between HUS2Vec and the other methods](figures/difference_recall.png)

A triangle at the right edge stands for a difference of more than 25 percentage points. The triangles belong to pioneer, SynthOrder and, for HUS2Vec-Size, to 9 datasets.

| Dataset | HUS2Vec | Sqn2Vec-SIM | Sqn2Vec-SEP | Doc2Vec | CoLES-128 | CoLES-800 | Random Forest | XGBoost | Linear SVM | HUS2Vec-Size |
|:--|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| *Recorded utilities, classes from later purchases* |  |  |  |  |  |  |  |  |  |  |
| [Retail-Repeat](datasets/Retail-Repeat.md) | **0.715** | 0.656\* | 0.668\* | 0.668\* | 0.698\* | 0.704 | 0.682\* | 0.690\* | 0.677\* | 0.709 |
| [Retail-Value](datasets/Retail-Value.md) | 0.573 | 0.499\* | 0.494\* | 0.497\* | 0.571 | **0.586** | 0.549\* | 0.545\* | 0.516\* | 0.541\* |
| [Dunnhumby-Spend](datasets/Dunnhumby-Spend.md) | 0.829 | 0.789\* | 0.760\* | 0.795\* | 0.821 | 0.823 | 0.816 | 0.800\* | 0.799\* | **0.833** |
| [TaFeng-Repeat](datasets/TaFeng-Repeat.md) | 0.629 | 0.562\* | 0.555\* | 0.560\* | 0.578\* | 0.592\* | 0.574\* | 0.573\* | 0.554\* | **0.646**\* |
| *Recorded utilities, classes from customer attributes* |  |  |  |  |  |  |  |  |  |  |
| [Retail-Country](datasets/Retail-Country.md) | **0.749** | 0.728 | 0.708\* | 0.720 | 0.721 | 0.724 | 0.623\* | 0.727 | 0.625\* | 0.500\* |
| [TaFeng-Age](datasets/TaFeng-Age.md) | **0.185** | 0.163\* | 0.161\* | 0.167\* | 0.139\* | 0.136\* | 0.147\* | 0.150\* | 0.158\* | 0.109\* |
| [TaFeng-Area](datasets/TaFeng-Area.md) | **0.228** | 0.151\* | 0.152\* | 0.152\* | 0.158\* | 0.157\* | 0.172\* | 0.188\* | 0.163\* | 0.155\* |
| [Dunnhumby-Age](datasets/Dunnhumby-Age.md) | 0.222 | 0.286 | 0.266 | **0.289** | 0.218 | 0.208 | 0.180\* | 0.189 | 0.205 | 0.167\* |
| [Dunnhumby-Income](datasets/Dunnhumby-Income.md) | 0.430 | **0.491**\* | 0.478 | 0.479 | 0.470 | 0.469 | 0.436 | 0.488 | 0.435 | 0.391 |
| [Dunnhumby-Kids](datasets/Dunnhumby-Kids.md) | 0.592 | **0.640** | 0.630 | 0.634 | 0.552\* | 0.582 | 0.605 | 0.548 | 0.567 | 0.505\* |
| *Assigned utilities* |  |  |  |  |  |  |  |  |  |  |
| [Instacart-Return](datasets/Instacart-Return.md) | **0.618** | 0.557\* | 0.540\* | 0.560\* | 0.595\* | 0.601\* | 0.602\* | 0.586\* | 0.582\* | 0.610 |
| [Instacart-Basket](datasets/Instacart-Basket.md) | **0.754** | 0.677\* | 0.668\* | 0.666\* | 0.723\* | 0.740\* | 0.689\* | 0.677\* | 0.636\* | 0.753 |
| [aslbu](datasets/aslbu.md) | 0.421 | 0.385 | 0.360\* | 0.171\* | 0.421 | 0.375\* | 0.434 | 0.362\* | **0.443** | 0.194\* |
| [aslgt](datasets/aslgt.md) | **0.803** | 0.790 | 0.794 | 0.650\* | 0.675\* | 0.725\* | 0.708\* | 0.675\* | 0.696\* | 0.052\* |
| [auslan2](datasets/auslan2.md) | 0.300 | 0.300 | **0.305** | 0.175\* | 0.250 | 0.270 | 0.280 | 0.275 | **0.305** | 0.195\* |
| [context](datasets/context.md) | 0.922 | 0.898 | 0.846 | 0.910 | 0.915 | 0.934 | 0.934 | 0.926 | **0.937** | 0.685\* |
| [news](datasets/news.md) | **0.990** | 0.981\* | 0.980\* | 0.983\* | 0.927\* | 0.940\* | 0.972\* | 0.960\* | 0.967\* | 0.284\* |
| [pioneer](datasets/pioneer.md) | 0.992 | 0.942 | 0.742\* | 0.542\* | 0.915\* | 0.900\* | **1.000** | **1.000** | 0.992 | 0.363\* |
| [reuters](datasets/reuters.md) | **0.978** | 0.970 | 0.971 | 0.973 | 0.885\* | 0.926\* | 0.968 | 0.957 | 0.965 | 0.462\* |
| [skating](datasets/skating.md) | 0.323 | **0.336** | 0.325 | 0.251\* | 0.260\* | 0.323 | 0.296 | 0.217\* | 0.256\* | 0.195\* |
| [unix](datasets/unix.md) | **0.901** | 0.883\* | 0.859\* | 0.871\* | 0.872\* | 0.868\* | 0.887 | 0.889 | 0.781\* | 0.333\* |
| [webkb](datasets/webkb.md) | **0.925** | 0.897\* | 0.876\* | 0.883\* | 0.736\* | 0.781\* | 0.839\* | 0.891\* | 0.831\* | 0.315\* |
| *Synthetic data* |  |  |  |  |  |  |  |  |  |  |
| [Synth](datasets/Synth.md) | 0.755 | 0.691\* | 0.695\* | 0.658\* | 0.739 | 0.742 | **0.765** | 0.757 | 0.738\* | 0.363\* |
| [Synth5](datasets/Synth5.md) | 0.701 | 0.555\* | 0.543\* | 0.491\* | 0.689 | 0.697 | **0.704** | 0.703 | 0.681\* | 0.263\* |
| [SynthHard](datasets/SynthHard.md) | 0.524 | 0.445\* | 0.445\* | 0.428\* | 0.505 | 0.503\* | **0.527** | 0.519 | 0.505 | 0.304\* |
| [SynthOrder](datasets/SynthOrder.md) | **0.727** | 0.551\* | 0.524\* | 0.345\* | 0.395\* | 0.382\* | 0.334\* | 0.317\* | 0.320\* | 0.345\* |
| Mean | **0.646** | 0.609 | 0.590 | 0.558 | 0.593 | 0.603 | 0.605 | 0.600 | 0.590 | 0.395 |
| Better / same / worse |  | 15/10/1 | 18/8/0 | 20/6/0 | 15/11/0 | 14/12/0 | 13/13/0 | 14/12/0 | 17/9/0 | 20/5/1 |

## F1

![Difference in F1 between HUS2Vec and the other methods](figures/difference_f1.png)

A triangle at the right edge stands for a difference of more than 25 percentage points. The triangles belong to aslbu, pioneer, SynthOrder and, for HUS2Vec-Size, to 12 datasets.

| Dataset | HUS2Vec | Sqn2Vec-SIM | Sqn2Vec-SEP | Doc2Vec | CoLES-128 | CoLES-800 | Random Forest | XGBoost | Linear SVM | HUS2Vec-Size |
|:--|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| *Recorded utilities, classes from later purchases* |  |  |  |  |  |  |  |  |  |  |
| [Retail-Repeat](datasets/Retail-Repeat.md) | **0.715** | 0.656\* | 0.668\* | 0.669\* | 0.698\* | 0.704 | 0.682\* | 0.689\* | 0.671\* | 0.708 |
| [Retail-Value](datasets/Retail-Value.md) | 0.565 | 0.470\* | 0.453\* | 0.457\* | 0.567 | **0.582** | 0.542 | 0.533\* | 0.503\* | 0.469\* |
| [Dunnhumby-Spend](datasets/Dunnhumby-Spend.md) | 0.829 | 0.788\* | 0.760\* | 0.795\* | 0.821 | 0.822 | 0.815 | 0.800\* | 0.798\* | **0.833** |
| [TaFeng-Repeat](datasets/TaFeng-Repeat.md) | 0.631 | 0.549\* | 0.536\* | 0.548\* | 0.577\* | 0.592\* | 0.565\* | 0.569\* | 0.555\* | **0.647**\* |
| *Recorded utilities, classes from customer attributes* |  |  |  |  |  |  |  |  |  |  |
| [Retail-Country](datasets/Retail-Country.md) | **0.811** | 0.786 | 0.764\* | 0.779\* | 0.781 | 0.784 | 0.675\* | 0.786 | 0.670\* | 0.477\* |
| [TaFeng-Age](datasets/TaFeng-Age.md) | **0.183** | 0.152\* | 0.150\* | 0.156\* | 0.130\* | 0.123\* | 0.134\* | 0.146\* | 0.159\* | 0.067\* |
| [TaFeng-Area](datasets/TaFeng-Area.md) | **0.214** | 0.120\* | 0.122\* | 0.121\* | 0.139\* | 0.138\* | 0.157\* | 0.171\* | 0.158\* | 0.124\* |
| [Dunnhumby-Age](datasets/Dunnhumby-Age.md) | 0.212 | 0.280\* | 0.263 | **0.283** | 0.213 | 0.197 | 0.133\* | 0.170\* | 0.193 | 0.090\* |
| [Dunnhumby-Income](datasets/Dunnhumby-Income.md) | 0.426 | **0.492**\* | 0.477 | 0.479 | 0.471 | 0.469 | 0.420 | **0.492** | 0.439 | 0.338\* |
| [Dunnhumby-Kids](datasets/Dunnhumby-Kids.md) | 0.590 | **0.643** | 0.632 | 0.635 | 0.542\* | 0.572 | 0.605 | 0.536 | 0.558 | 0.400\* |
| *Assigned utilities* |  |  |  |  |  |  |  |  |  |  |
| [Instacart-Return](datasets/Instacart-Return.md) | **0.627** | 0.539\* | 0.511\* | 0.546\* | 0.598\* | 0.606\* | 0.607\* | 0.587\* | 0.584\* | 0.616\* |
| [Instacart-Basket](datasets/Instacart-Basket.md) | **0.754** | 0.677\* | 0.668\* | 0.666\* | 0.723\* | 0.740\* | 0.687\* | 0.677\* | 0.632\* | 0.753 |
| [aslbu](datasets/aslbu.md) | 0.402 | 0.354\* | 0.333\* | 0.125\* | 0.403 | 0.359\* | 0.420 | 0.353 | **0.423** | 0.141\* |
| [aslgt](datasets/aslgt.md) | **0.816** | 0.792\* | 0.800\* | 0.653\* | 0.690\* | 0.738\* | 0.731\* | 0.683\* | 0.701\* | 0.035\* |
| [auslan2](datasets/auslan2.md) | 0.260 | 0.240 | 0.226\* | 0.073\* | 0.209 | 0.237 | 0.243 | 0.247 | **0.272** | 0.126\* |
| [context](datasets/context.md) | 0.922 | 0.894 | 0.844 | 0.910 | 0.914 | 0.934 | 0.934 | 0.925 | **0.937** | 0.648\* |
| [news](datasets/news.md) | **0.990** | 0.981\* | 0.980\* | 0.983\* | 0.927\* | 0.940\* | 0.973\* | 0.961\* | 0.967\* | 0.265\* |
| [pioneer](datasets/pioneer.md) | 0.994 | 0.954 | 0.748\* | 0.531\* | 0.924\* | 0.898\* | **1.000** | **1.000** | 0.989 | 0.297\* |
| [reuters](datasets/reuters.md) | **0.978** | 0.970 | 0.971 | 0.973 | 0.885\* | 0.926\* | 0.968 | 0.957 | 0.965 | 0.416\* |
| [skating](datasets/skating.md) | 0.306 | **0.324** | 0.308 | 0.209\* | 0.252 | 0.313 | 0.288 | 0.210\* | 0.246\* | 0.141\* |
| [unix](datasets/unix.md) | **0.917** | 0.899\* | 0.881\* | 0.889\* | 0.890\* | 0.887\* | 0.904 | 0.904\* | 0.814\* | 0.287\* |
| [webkb](datasets/webkb.md) | **0.931** | 0.903\* | 0.884\* | 0.888\* | 0.748\* | 0.794\* | 0.860\* | 0.901\* | 0.845\* | 0.276\* |
| *Synthetic data* |  |  |  |  |  |  |  |  |  |  |
| [Synth](datasets/Synth.md) | 0.755 | 0.691\* | 0.694\* | 0.657\* | 0.739 | 0.742 | **0.766** | 0.757 | 0.738\* | 0.358\* |
| [Synth5](datasets/Synth5.md) | 0.700 | 0.554\* | 0.542\* | 0.490\* | 0.689 | 0.697 | **0.704** | 0.702 | 0.681\* | 0.231\* |
| [SynthHard](datasets/SynthHard.md) | 0.523 | 0.444\* | 0.444\* | 0.426\* | 0.505 | 0.503\* | **0.527** | 0.519 | 0.504 | 0.286\* |
| [SynthOrder](datasets/SynthOrder.md) | **0.727** | 0.549\* | 0.523\* | 0.344\* | 0.394\* | 0.382\* | 0.333\* | 0.317\* | 0.320\* | 0.344\* |
| Mean | **0.645** | 0.604 | 0.584 | 0.549 | 0.593 | 0.603 | 0.603 | 0.600 | 0.589 | 0.360 |
| Better / same / worse |  | 17/7/2 | 20/6/0 | 21/5/0 | 14/12/0 | 14/12/0 | 12/14/0 | 15/11/0 | 17/9/0 | 22/3/1 |

## Random Forest and XGBoost with the utility profile

HUS2Vec contains the utility profile U(s), a few totals of the utilities in a sequence. To compare the methods on equal input, Random Forest and XGBoost were also trained on their own features together with U(s). The table shows accuracy and F1, each with its best value in bold.

| Dataset | HUS2Vec | Random Forest | Random Forest with U(s) | XGBoost | XGBoost with U(s) |
|:--|--:|--:|--:|--:|--:|
| *Recorded utilities, classes from later purchases* |  |  |  |  |  |
| Retail-Repeat | **0.715** / **0.715** | 0.689 / 0.682 | 0.707 / 0.705 | 0.690 / 0.689 | 0.711 / 0.710 |
| Retail-Value | 0.621 / 0.565 | 0.598 / 0.542 | **0.635** / 0.559 | 0.597 / 0.533 | 0.619 / **0.569** |
| Dunnhumby-Spend | **0.829** / **0.829** | 0.816 / 0.815 | 0.820 / 0.819 | 0.800 / 0.800 | 0.822 / 0.822 |
| TaFeng-Repeat | 0.656 / 0.631 | 0.632 / 0.565 | 0.658 / 0.609 | 0.622 / 0.569 | **0.660** / **0.636** |
| *Recorded utilities, classes from customer attributes* |  |  |  |  |  |
| Retail-Country | **0.952** / **0.811** | 0.931 / 0.675 | 0.930 / 0.661 | 0.946 / 0.786 | 0.944 / 0.770 |
| TaFeng-Age | **0.261** / **0.183** | 0.241 / 0.134 | 0.238 / 0.119 | 0.233 / 0.146 | 0.234 / 0.152 |
| TaFeng-Area | **0.579** / **0.214** | 0.455 / 0.157 | 0.454 / 0.135 | 0.505 / 0.171 | 0.508 / 0.183 |
| Dunnhumby-Age | 0.351 / **0.212** | **0.358** / 0.133 | 0.356 / 0.126 | 0.333 / 0.170 | 0.345 / 0.191 |
| Dunnhumby-Income | 0.453 / 0.426 | 0.509 / 0.420 | 0.504 / 0.403 | **0.524** / **0.492** | 0.497 / 0.467 |
| Dunnhumby-Kids | 0.663 / 0.590 | **0.671** / **0.605** | 0.664 / 0.592 | 0.629 / 0.536 | 0.619 / 0.521 |
| *Assigned utilities* |  |  |  |  |  |
| Instacart-Return | 0.750 / **0.627** | 0.737 / 0.607 | **0.751** / 0.604 | 0.730 / 0.587 | 0.745 / 0.621 |
| Instacart-Basket | **0.754** / **0.754** | 0.690 / 0.687 | 0.725 / 0.722 | 0.677 / 0.677 | 0.750 / 0.750 |
| aslbu | **0.651** / 0.402 | 0.619 / **0.420** | 0.612 / 0.397 | 0.567 / 0.353 | 0.584 / 0.372 |
| aslgt | **0.850** / **0.816** | 0.792 / 0.731 | 0.793 / 0.723 | 0.760 / 0.683 | 0.767 / 0.682 |
| auslan2 | **0.300** / **0.260** | 0.280 / 0.243 | 0.235 / 0.205 | 0.275 / 0.247 | 0.275 / 0.245 |
| context | 0.925 / 0.922 | 0.938 / 0.934 | 0.942 / 0.939 | 0.929 / 0.925 | **0.950** / **0.947** |
| news | **0.990** / **0.990** | 0.972 / 0.973 | 0.970 / 0.970 | 0.960 / 0.961 | 0.961 / 0.961 |
| pioneer | 0.994 / 0.994 | **1.000** / **1.000** | **1.000** / **1.000** | **1.000** / **1.000** | **1.000** / **1.000** |
| reuters | **0.978** / **0.978** | 0.968 / 0.968 | 0.965 / 0.965 | 0.957 / 0.957 | 0.955 / 0.955 |
| skating | **0.311** / **0.306** | 0.304 / 0.288 | 0.306 / 0.296 | 0.211 / 0.210 | 0.242 / 0.244 |
| unix | **0.932** / **0.917** | 0.923 / 0.904 | 0.915 / 0.891 | 0.922 / 0.904 | 0.922 / 0.905 |
| webkb | **0.936** / **0.931** | 0.887 / 0.860 | 0.885 / 0.856 | 0.911 / 0.901 | 0.909 / 0.900 |
| *Synthetic data* |  |  |  |  |  |
| Synth | 0.755 / 0.755 | **0.765** / **0.766** | 0.761 / 0.762 | 0.757 / 0.757 | 0.762 / 0.762 |
| Synth5 | 0.701 / 0.700 | 0.704 / 0.704 | 0.706 / 0.706 | 0.703 / 0.702 | **0.712** / **0.712** |
| SynthHard | 0.524 / 0.523 | 0.527 / 0.527 | **0.533** / **0.533** | 0.519 / 0.519 | 0.532 / 0.532 |
| SynthOrder | **0.727** / **0.727** | 0.334 / 0.333 | 0.341 / 0.340 | 0.317 / 0.317 | 0.342 / 0.342 |
| Mean | **0.698** / **0.645** | 0.667 / 0.603 | 0.669 / 0.601 | 0.657 / 0.600 | 0.668 / 0.613 |
