# Abstract

**PlantCare AI – Smart Plant Disease Detection and Recommendation System**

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
