# 30 viva questions with answers

Learn the ideas, not the exact words.

## Project

**1. What does your project do?**
It takes a photo of a tomato, potato or bell pepper leaf and shows the likely
disease, the confidence, and information about treatment and prevention. It also
has a history, a dashboard and a disease library.

**2. Why did you choose this topic?**
Diseases reduce harvests and expert help is not always near. It also combines
machine learning, web development and databases in one project. *(Add your own reason.)*

**3. Who can use it, and does it replace an expert?**
Students and small growers can use it for a first opinion. It does not replace
an expert, and the application says so.

**4. What was the most difficult part?**
Making the test honest. Photos of the same leaf must not be in both training and
testing, so I had to split the dataset by leaf. *(Use your own experience if it differs.)*

## Dataset

**5. Which dataset did you use?**
PlantVillage, a public dataset of leaf photos. I used 10 classes with 12,190
images after cleaning.

**6. How did you split it, and why into three parts?**
About 70% training, 15% validation and 15% testing. The model learns from the
training images. Validation helps to choose the best epoch and the threshold.
The test images are used only at the end.

**7. What is data leakage, and how did you prevent it?**
It means that information from the test set is already in the training set.
PlantVillage has several photos of one leaf, so I kept all photos recorded as
the same leaf in one set. Photos with an unknown leaf are used only for training.

**8. What is data augmentation?**
Making random changes to training photos: flip, rotation, zoom, contrast and
brightness. The model sees more variety. Validation and test photos are not changed.

**9. The classes have different sizes. What did you do?**
I used class weights. Mistakes on small classes, such as Potato Healthy with
only 104 training images, count more during training.

## Machine learning

**10. What is a CNN?**
A convolutional neural network. Small filters move over the image and find
patterns: first edges and colours, later shapes and textures.

**11. What is transfer learning, and why did you use it?**
Using a model trained for one task as the start for another. MobileNetV2 already
learned general patterns from ImageNet. This needs less data and time than
training from zero, and training took about 17 minutes on a laptop.

**12. Why MobileNetV2?**
It is small and fast. My saved model is about 10 MB, and one prediction takes
about 25 ms after loading. Larger models could be more accurate but need more
computing power.

**13. What makes MobileNetV2 small?**
Depthwise separable convolutions. They split a normal convolution into two
cheaper steps: filter each channel, then combine the channels with 1 × 1 filters.

**14. What does "frozen" mean?**
The weights of MobileNetV2 did not change. I trained only the last layer:
1,280 inputs × 10 classes + 10 bias values = 12,810 values.

**15. What are softmax and the loss function?**
Softmax changes the 10 outputs into probabilities that add up to 1. The loss,
sparse categorical cross-entropy, is large when the correct class gets a low probability.

**16. What is overfitting, and how did you reduce it?**
The model remembers training images and does worse on new ones. I used
augmentation, dropout, a frozen base and early stopping. Dropout switches off
20% of the values randomly during training.

**17. What are epochs, early stopping and checkpoints?**
An epoch is one pass through all training images. Early stopping ends training
when validation loss does not improve for three epochs. The checkpoint keeps the
best version. My training stopped after epoch 13 and kept epoch 10.

**18. How do you make sure training and prediction prepare images the same way?**
Both resize to 224 × 224 in the same way. Changing pixels to −1…1 is a layer
inside the saved model, so it cannot differ.

## Results

**19. What accuracy did you get?**
91.7% on 1,843 unseen test images, with a macro F1-score of 0.901.

**20. Other projects report 99%. Why is yours lower?**
A random split of PlantVillage can put the same leaf in training and testing,
which makes the score look better. I split by leaf. I also trained only the last
layer. Different classes and models make a direct comparison difficult.

**21. Explain precision, recall and F1.**
Precision: when the model says Late Blight, how often is it right? Recall: how
many of the real Late Blight leaves does it find? F1 combines both. For Tomato
Late Blight, precision is 0.973 but recall is 0.752.

**22. What does the confusion matrix show?**
Rows are real classes, columns are predictions, and the diagonal is correct. It
shows that 33 Tomato Late Blight leaves were called Early Blight.

**23. Is 95% confidence the same as 95% accuracy?**
No. Confidence is how strongly the model prefers its answer for one photo.
Accuracy is measured over many photos. The model can be confident and wrong.

**24. What happens with a photo that is not a leaf?**
A leaf check rejects it. It is a logistic regression that uses the 1,280
features from MobileNetV2. It rejected 99.6% of unseen object photos. About 1 in
5 leaves of other plants still pass.

**25. Does it work in a real garden?**
Not reliably. On 345 garden photos only 25% were correct, because the training
photos show single leaves on plain backgrounds. Training with garden photos is
my main future work.

## Web application and database

**26. How do the frontend and backend communicate?**
React sends requests to the Flask REST API with the Fetch API. Flask answers in
JSON. For example, `POST /api/predict` sends the photo and returns the result.

**27. Why Flask, React and SQLite?**
Flask is small and uses Python, like TensorFlow. React builds pages from
reusable components. SQLite is one file and needs no database server.

**28. How do you protect the file upload?**
The server checks the size and extension and opens the file as a real JPEG or
PNG. It saves the photo under a random name, so a user's file name cannot
overwrite files or reach other folders.

**29. How do you prevent SQL injection?**
With parameterized queries. Values are sent separately from the SQL text, so
SQLite treats `' OR 1=1 --` as normal text.

**30. What would you improve?**
First, add garden photos to the training data. Then fine-tune the last layers of
MobileNetV2, add more plants and languages, and ask an agriculture expert to
review the recommendations.
