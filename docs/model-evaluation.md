# Model evaluation report

All values come from `ml/reports/`, created by `ml/evaluate.py` and
`ml/train_leaf_check.py`, unless stated otherwise.

## 1. Setup

| Item | Value |
|---|---|
| Model | MobileNetV2 with ImageNet weights, frozen, plus a new 10-class layer |
| Trainable values | 12,810 of about 2.27 million |
| Input | 224 × 224 RGB |
| Images | 8,505 training, 1,842 validation, 1,843 test |
| Optimizer | Adam, learning rate 0.001, batch size 32 |
| Class weights | Yes, because the classes have different sizes |

The images were divided **by leaf**. PlantVillage has several photos of the same
leaf, and a random split would test the model on leaves it has already seen.

## 2. Training

Training stopped after 13 epochs because the validation loss had not improved
for three epochs. The model from epoch 10 was kept.

| | Training | Validation |
|---|---:|---:|
| Accuracy, epoch 10 | 94.3% | 91.7% |
| Loss, epoch 10 | 0.161 | 0.232 |

![Accuracy](../ml/reports/accuracy.png)
![Loss](../ml/reports/loss.png)

The training accuracy stays only a little above the validation accuracy, so
there is no strong overfitting.

## 3. Test results

**Accuracy: 91.7%** (1,690 of 1,843). **Macro-average F1-score: 0.901.**

| Class | Precision | Recall | F1 | Images |
|---|---:|---:|---:|---:|
| Pepper: Bacterial Spot | 0.985 | 0.853 | 0.914 | 150 |
| Pepper: Healthy | 0.906 | 0.996 | 0.949 | 223 |
| Potato: Early Blight | 0.974 | 0.987 | 0.980 | 152 |
| Potato: Late Blight | 0.897 | 0.862 | 0.879 | 152 |
| Potato: Healthy | 0.649 | 1.000 | 0.787 | 24 |
| Tomato: Bacterial Spot | 0.963 | 0.978 | 0.971 | 320 |
| Tomato: Early Blight | 0.753 | 0.862 | 0.804 | 152 |
| Tomato: Late Blight | 0.973 | 0.752 | 0.848 | 286 |
| Tomato: Leaf Mold | 0.866 | 0.944 | 0.904 | 144 |
| Tomato: Healthy | 0.945 | 1.000 | 0.972 | 240 |

- **Precision:** of all leaves given this label, how many really have it.
- **Recall:** of all leaves that really have it, how many were found.
- **F1:** one value that combines both.

![Confusion matrix](../ml/reports/confusion_matrix.png)

### Main mistakes

- **Tomato Late Blight** is the hardest class: 71 of 286 images were missed. 33
  of them were called Tomato Early Blight. Both diseases cause dark patches.
- **Diseased leaves called healthy:** 50 of 1,356 (3.7%). This is the most
  harmful mistake, because the user might do nothing.
- **Potato Healthy** has only 24 test images, so its values are uncertain. Its
  low precision comes mostly from 13 Late Blight leaves called healthy.

## 4. Confidence threshold

Chosen with the validation images, not the test images:

| Threshold | Shown as a result | Correct among those |
|---:|---:|---:|
| 0% | 100.0% | 91.7% |
| 50% | 96.6% | 93.7% |
| 60% | 93.2% | 94.9% |
| **70%** | **88.2%** | **96.6%** |
| 80% | 83.0% | 97.8% |
| 90% | 73.7% | 99.0% |

70% was chosen as a balance between correct results and useful answers.

## 5. Leaf check

The disease model always chooses one of its 10 classes, even for a photo of a
chair. The leaf check is a logistic regression that rejects such photos. The
test uses other kinds of objects and other plant species than the training.

| Unseen photos | Number | Should be | Correct |
|---|---:|---|---:|
| Supported leaves (PlantVillage) | 1,843 | accepted | 98.9% |
| Supported leaves (garden photos) | 75 | accepted | 93.3% |
| Objects and animals | 918 | rejected | 99.6% |
| Everyday photos | 300 | rejected | 99.3% |
| Leaves of other plants | 200 | rejected | 77.5% |

## 6. Garden photos

In a separate check, 345 PlantDoc photos of 9 of the 10 classes (it has no
healthy potato class) were given to the disease model. Its first choice was
correct for **25%**. When the confidence was at least 70%, 27% were correct.

**Reason:** the model learned from single leaves on plain backgrounds. Garden
photos have several leaves, shadows and other backgrounds. The 91.7% therefore
describes only photos similar to PlantVillage, and high confidence does not
mean a garden photo was read correctly.

## 7. Limitations

- A few leaves may still appear in two sets, because some leaf records in the
  dataset are not perfect. The effect should be small.
- About 1 in 5 leaves of other plants pass the leaf check.
- The model was trained once, with one random seed.
