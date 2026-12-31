# PlantCare AI – Smart Plant Disease Detection and Recommendation System

**Final-year project report, BSc Computer Science**

Name: [your name] · Roll number: [number] · Guide: [guide's name] ·
College: [college name] · Year: [year]

> Replace the parts in [brackets] and add the certificate, declaration and
> acknowledgement pages in your college's format.

## Contents

1. Introduction
2. Literature review
3. Requirements
4. System design
5. Machine learning method
6. Implementation
7. Testing
8. Results and discussion
9. Limitations and future work
10. Conclusion
11. References

## Abstract

Plant diseases reduce harvests, and many growers cannot quickly reach an expert.
This project presents PlantCare AI, a web application that gives a first opinion
from a photo of a tomato, potato or bell pepper leaf. The user uploads or
captures a photo, and the system shows the likely disease, its confidence, and
information about symptoms, causes, treatment and prevention.

The classifier uses transfer learning with MobileNetV2 and recognises 10
categories from the public PlantVillage dataset. The 12,190 images were divided
into training, validation and test sets by leaf, so that photos recorded as the
same leaf stay in one set. The model reached an accuracy of 91.7% and a
macro-average F1-score of 0.901 on 1,843 unseen test images. A second small
classifier rejects photos that are not a supported leaf. It correctly rejected
99.6% of 918 unseen object photos. Results below 70% confidence are shown as
uncertain.

The application uses React for the interface, Flask for the REST API and SQLite
for the detection history, and runs completely on a local computer. On 345
photos taken in gardens, the model's first choice was correct for only 25%. The
system is therefore suitable for clear photos of single leaves on a plain
background, and training with garden photos is the main future improvement.

**Keywords:** plant disease detection, deep learning, transfer learning,
MobileNetV2, image classification, Flask, React

## 1. Introduction

### 1.1 Background

Diseases such as early blight and late blight damage tomato, potato and pepper
plants and reduce harvests. Late blight can destroy a tomato plant within about two
weeks in cool, wet weather. Early action helps, but recognising a disease needs
experience, and expert advice is not always close by.

### 1.2 Problem statement

Growers and students need a simple way to get a first opinion about a leaf and
to learn what to do next. Many image classifiers show only a label. They do not
explain the disease, and they do not say when the result is unreliable.

### 1.3 Objectives

1. Classify photos of tomato, potato and bell pepper leaves into 10 categories.
2. Show the confidence and mark unreliable results clearly.
3. Give information about symptoms, causes, treatment and prevention with sources.
4. Save results and show them in a history and a dashboard.
5. Measure the model honestly with images it has never seen.
6. Run completely on a local computer without paid services.

### 1.4 Scope

The system supports healthy leaves and early blight, late blight, leaf mold and
bacterial spot on tomato; healthy leaves, early blight and late blight on potato;
and healthy leaves and bacterial spot on bell pepper. It works with clear photos
of single leaves. It gives general information and does not replace an expert.

## 2. Literature review

**Mohanty, Hughes and Salathé (2016)** [1] trained deep networks on 38
PlantVillage classes and reported 99.35% accuracy on their test set. On photos
from other sources, accuracy fell to about 31%. This shows that a high test
score does not prove good results in real conditions.

**Sandler et al. (2018)** [2] introduced MobileNetV2, a small and efficient
network for mobile devices. It suits this project because the application runs
on a normal laptop.

**Singh et al. (2020)** [3] published PlantDoc, a dataset of plant photos taken
in more realistic conditions than PlantVillage. This project uses part of it to
measure how the model behaves outside the laboratory.

**What this project adds:** it combines a classifier with recommendations, an
uncertain result, a leaf check, and a dataset split by leaf in one local application.

## 3. Requirements

### 3.1 Functional requirements

| ID | Requirement |
|---|---|
| FR1 | Upload a photo by browsing or drag and drop, or capture it with a camera |
| FR2 | Accept only JPG, JPEG and PNG files up to 5 MB |
| FR3 | Reject photos that are not a supported leaf |
| FR4 | Show plant, disease, health status and confidence |
| FR5 | Show an uncertain message below 70% confidence |
| FR6 | Show description, symptoms, causes, treatment and prevention |
| FR7 | Save reliable results; search, filter, delete and clear them |
| FR8 | Show statistics and charts from the database |
| FR9 | Provide a searchable disease library with references |

### 3.2 Non-functional requirements

- **Usability:** works on computers and phones, by keyboard and with screen readers.
- **Reliability:** never shows an invented result when the model is unavailable.
- **Security:** checks uploads, uses safe file names and parameterized SQL.
- **Privacy:** photos and history stay on the computer.
- **Cost:** only free software and data.

### 3.3 Software and hardware

| Area | Used |
|---|---|
| Frontend | React 19, JavaScript, CSS, Chart.js, Vite |
| Backend | Python 3.11, Flask 3.1, Pillow |
| Database | SQLite |
| Machine learning | TensorFlow 2.22, Keras 3.16, NumPy, scikit-learn, Matplotlib |
| Testing | pytest, browser test scripts |
| Computer | Laptop with an 8-core processor, no graphics card needed |

## 4. System design

### 4.1 Architecture

One Flask application serves the built React pages and the REST API. Routes
handle requests, services contain the logic, and one file contains all SQL.
Training is separate and passes only its model files to the application.

![System architecture](diagrams/architecture.png)

*Figure 1: System architecture*

### 4.2 Use cases

![Use case diagram](diagrams/use-case.png)

*Figure 2: Use case diagram*

### 4.3 Data flow

![DFD level 0](diagrams/dfd-level-0.png)

*Figure 3: Data flow diagram, level 0*

![DFD level 1](diagrams/dfd-level-1.png)

*Figure 4: Data flow diagram, level 1*

### 4.4 Database

The database has one table, `detections`. Disease information does not change
while the application runs, so it is stored in a JSON file. Photos are stored as
files. The diagram shows how the three are connected.

![ER diagram](diagrams/er-diagram.png)

*Figure 5: Entity relationship diagram (only DETECTION is a database table)*

## 5. Machine learning method

### 5.1 Dataset

PlantVillage contains photos of single leaves on plain backgrounds. Ten of its
classes were used. The script removed 14 duplicate files and 2 healthy tomato
leaves stored in a disease folder, which left 12,190 images.

| Set | Images | Used for |
|---|---:|---|
| Training | 8,505 | Learning |
| Validation | 1,842 | Choosing the best epoch and the threshold |
| Test | 1,843 | Final measurement only |

### 5.2 Preventing data leakage

PlantVillage has several photos of the same leaf. A random split could put one
photo in training and another in testing, and the test score would look too
good. Therefore the leaves were divided, not the photos. For 916 photos the leaf
is unknown or its record is unreliable, so they are used only for training.

### 5.3 Preprocessing and augmentation

Photos are resized to 224 × 224 RGB, and pixel values are changed to −1…1. This
step is a layer inside the model, so training and the application always use the
same one. During training only, photos are randomly flipped, rotated and zoomed,
and their contrast and brightness are changed.

### 5.4 Model

MobileNetV2 with ImageNet weights is frozen. Its output is averaged to 1,280
features. Dropout of 20% reduces overfitting, and a softmax layer gives the
probability of each class. Only 12,810 of about 2.27 million values are trained.

### 5.5 Training

The model was trained with the Adam optimizer (learning rate 0.001, batch size
32) and class weights for the different class sizes. The limit was 15 epochs.
Training stopped after 13, in about 17 minutes, and the model from epoch 10 was kept.

### 5.6 Leaf check

The classifier must always choose one of its 10 classes. In a check with
ordinary object photos, it named a disease for about 61% of them. A second
classifier, a logistic regression, was therefore added. It uses the same 1,280
features and decides whether the photo shows a leaf of a supported plant. It
was trained with leaves, garden photos, objects, leaves of other plants and
plain images.

![Prediction flow](diagrams/prediction-flow.png)

*Figure 6: Steps of a prediction*

## 6. Implementation

### 6.1 Frontend

| Page | Content |
|---|---|
| Home | Introduction, supported plants, how it works |
| Detect | Upload, camera, preview, result and recommendations |
| History | Saved results with search, filters and delete |
| Dashboard | Totals, two charts and recent detections |
| Disease Library | 10 entries with search, plant filter and detail pages |
| About | Method, technology and limitations |

![Result page](screenshots/result-disease.png)

*Figure 7: Result with disease information*

![Dashboard](screenshots/dashboard.png)

*Figure 8: Dashboard*

More pictures are in `docs/screenshots`.

### 6.2 Backend

The API has nine endpoints, described in `docs/api.md`. All responses have the
same JSON structure. The model is loaded once, at the first prediction, and then
stays in memory.

### 6.3 Security

- The server opens each upload as a real JPEG or PNG and does not trust its name.
- Photos are saved under random names and without their original metadata, such as the GPS position.
- SQL values are passed separately from the SQL text, which prevents SQL injection.
- Unexpected errors are written to the terminal. The user sees only a general message.

### 6.4 Disease information

The recommendations are based on pages of university agriculture departments,
and every entry links to its sources. Chemical doses are left out because
products and rules differ between countries.

## 7. Testing

| Test | Result |
|---|---|
| Automated tests with pytest | 85 of 85 passed |
| Written test cases (`docs/test-cases.md`) | 34 of 34 passed |
| Browser tests in Chrome; main pages also in Firefox | Passed |
| 150 randomly damaged image files | No server error |
| 48 detections sent in parallel | All answered and saved |
| Accessibility scan | 2 problems found and fixed |
| Installation from an empty folder on Ubuntu | Passed |

The application was not tested on Windows or with a real camera. [Change this
if you have tested them.]

## 8. Results and discussion

### 8.1 Disease model

The model classified **91.7%** of the 1,843 test images correctly. The
macro-average F1-score is **0.901**.

| Class | Precision | Recall | F1 |
|---|---:|---:|---:|
| Pepper: Bacterial Spot | 0.985 | 0.853 | 0.914 |
| Pepper: Healthy | 0.906 | 0.996 | 0.949 |
| Potato: Early Blight | 0.974 | 0.987 | 0.980 |
| Potato: Late Blight | 0.897 | 0.862 | 0.879 |
| Potato: Healthy | 0.649 | 1.000 | 0.787 |
| Tomato: Bacterial Spot | 0.963 | 0.978 | 0.971 |
| Tomato: Early Blight | 0.753 | 0.862 | 0.804 |
| Tomato: Late Blight | 0.973 | 0.752 | 0.848 |
| Tomato: Leaf Mold | 0.866 | 0.944 | 0.904 |
| Tomato: Healthy | 0.945 | 1.000 | 0.972 |

![Accuracy](../ml/reports/accuracy.png)

*Figure 9: Training and validation accuracy*

![Loss](../ml/reports/loss.png)

*Figure 10: Training and validation loss*

![Confusion matrix](../ml/reports/confusion_matrix.png)

*Figure 11: Confusion matrix of the test images*

Tomato Late Blight is the hardest class. The model missed 71 of 286 images and
called 33 of them Early Blight, which also causes dark patches. Of 1,356
diseased leaves, 50 (3.7%) were called healthy. This is the most harmful kind of
mistake. Potato Healthy has only 24 test images, so its values are less certain.

### 8.2 Confidence threshold

On the validation images, 88.2% of results reach 70% confidence, and 96.6% of
those are correct. The other results are shown as uncertain.

### 8.3 Leaf check

| Unseen photos | Number | Correct |
|---|---:|---:|
| Supported leaves (PlantVillage), accepted | 1,843 | 98.9% |
| Supported leaves (garden photos), accepted | 75 | 93.3% |
| Objects and animals, rejected | 918 | 99.6% |
| Everyday photos, rejected | 300 | 99.3% |
| Leaves of other plants, rejected | 200 | 77.5% |

### 8.4 Garden photos

On 345 PlantDoc photos, the model's first choice was correct for only **25%**.
Mohanty et al. [1] also saw a large fall, to about 31%, with photos from other
sources, although their classes and photos were different. The main reason is
the training data: single leaves on plain backgrounds. The 91.7% is therefore
valid only for photos similar to PlantVillage.

## 9. Limitations and future work

**Limitations**

- Results on garden photos are not reliable.
- About 1 in 5 leaves of other plants pass the leaf check.
- Only 10 categories are supported, and other diseases cannot be recognised.
- A few leaves may appear in two sets, because some leaf records are not perfect.
- An agriculture expert has not reviewed the recommendations. [Change if reviewed.]

**Future work**

1. Train with garden photos.
2. Fine-tune the last layers of MobileNetV2.
3. Add more plants, diseases and local languages.
4. Mark the part of the leaf that influenced the result, for example with Grad-CAM.

## 10. Conclusion

PlantCare AI combines disease classification, recommendations, a history and a
dashboard in one application that runs on a normal laptop. The model reached
91.7% accuracy on unseen PlantVillage images. The project also shows the
importance of honest measurement: splitting by leaf, marking uncertain results
and testing with garden photos showed where the system can be trusted and where
it cannot yet.

## 11. References

1. Mohanty, S. P., Hughes, D. P., & Salathé, M. (2016). Using Deep Learning for
   Image-Based Plant Disease Detection. *Frontiers in Plant Science*, 7, 1419.
   <https://doi.org/10.3389/fpls.2016.01419>
2. Sandler, M., Howard, A., Zhu, M., Zhmoginov, A., & Chen, L.-C. (2018).
   MobileNetV2: Inverted Residuals and Linear Bottlenecks. *CVPR 2018*,
   4510–4520. <https://doi.org/10.1109/CVPR.2018.00474>
3. Singh, D., Jain, N., Jain, P., Kayal, P., Kumawat, S., & Batra, N. (2020).
   PlantDoc: A Dataset for Visual Plant Disease Detection. *CoDS COMAD 2020*,
   249–253. <https://doi.org/10.1145/3371158.3371196>
4. Deng, J., Dong, W., Socher, R., Li, L.-J., Li, K., & Fei-Fei, L. (2009).
   ImageNet: A Large-Scale Hierarchical Image Database. *CVPR 2009*, 248–255.
   <https://doi.org/10.1109/CVPR.2009.5206848>
5. Fei-Fei, L., Fergus, R., & Perona, P. (2007). Learning Generative Visual
   Models from Few Training Examples. *Computer Vision and Image Understanding*,
   106, 59–70. <https://doi.org/10.1016/j.cviu.2005.09.012> (Caltech-101)
6. Lin, T.-Y., et al. (2014). Microsoft COCO: Common Objects in Context. *ECCV
   2014*, 740–755. <https://doi.org/10.1007/978-3-319-10602-1_48>
7. Everyday test photos: Lorem Picsum, <https://picsum.photos>.

**Sources of the disease information**

- North Dakota State University: Early Blight in Potato. <https://www.ndsu.edu/agriculture/extension/publications/early-blight-potato>
- Penn State Extension: Tomato-Potato Late Blight in the Home Garden. <https://extension.psu.edu/tomato-potato-late-blight-in-the-home-garden>
- University of California IPM: Pepper Bacterial Spot. <https://ipm.ucanr.edu/agriculture/peppers/bacterial-spot/>
- University of California IPM: Potato Early Blight. <https://ipm.ucanr.edu/agriculture/potato/early-blight/>
- University of California IPM: Tomato Bacterial Spot. <https://ipm.ucanr.edu/agriculture/tomato/bacterial-spot/>
- University of Connecticut: Early Blight of Tomato. <https://ipm.cahnr.uconn.edu/tomato-early-blight/>
- University of Connecticut: Tomato Leaf Mold. <https://ipm.cahnr.uconn.edu/tomato-leaf-mold/>
- University of Maryland Extension: Early Blight of Tomatoes. <https://extension.umd.edu/resource/early-blight-tomatoes>
- University of Maryland Extension: Late Blight of Tomato and Potato. <https://extension.umd.edu/resource/late-blight-tomato-and-potato>
- University of Minnesota Extension: Bacterial Spot of Tomato and Pepper. <https://extension.umn.edu/agriculture/specialty-crops/vegetable-farming/disease-and-insect-management/bacterial-spot-of-tomato-and-pepper>
- University of Minnesota Extension: Growing Peppers. <https://extension.umn.edu/garden-and-home/yard-and-garden/gardening-in-minnesota/growing-peppers>
- University of Minnesota Extension: Growing Potatoes. <https://extension.umn.edu/garden-and-home/yard-and-garden/gardening-in-minnesota/growing-potatoes>
- University of Minnesota Extension: Growing Tomatoes. <https://extension.umn.edu/garden-and-home/yard-and-garden/gardening-in-minnesota/growing-tomatoes>
- University of Minnesota Extension: Late Blight of Tomato and Potato. <https://extension.umn.edu/agriculture/specialty-crops/vegetable-farming/disease-management/late-blight>
- University of Minnesota Extension: Managing Plant Diseases in the Home Garden. <https://extension.umn.edu/garden-and-home/yard-and-garden/yard-and-garden-problems/managing-plant-diseases-in-the-home-garden>
- University of Minnesota Extension: Tomato Leaf Mold. <https://extension.umn.edu/agriculture/specialty-crops/vegetable-farming/disease-management/tomato-leaf-mold>
