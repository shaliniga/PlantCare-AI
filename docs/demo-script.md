# Demonstration script (about 8 minutes)

## Before you start

1. Connect the charger and close other programs.
2. Start the application and leave the terminal open:

```bash
cd ~/Desktop/plantAI
source .venv/bin/activate
python backend/run.py
```

3. Open <http://127.0.0.1:5000> and check **one** leaf. The first check takes a
   few seconds longer because the model is loaded.
4. Keep the folder `backend/tests/samples` open.
5. Internet is needed only for the source links.

## Demonstration

| Time | Show | Say |
|---|---|---|
| 0:00 | Home page | "PlantCare AI gives a first opinion about leaf diseases of tomato, potato and bell pepper. Everything runs on this computer." |
| 0:45 | Detect: upload `tomato_late_blight.jpg` | "The browser and the server both check the file. MobileNetV2 then compares 10 categories." |
| 1:45 | Scroll through the result | "We see the disease, the confidence, the symptoms and the treatment. The information comes from university agriculture pages, linked here." |
| 2:45 | Upload `pepper_healthy.jpg` | "A healthy leaf gives care tips instead of treatment." |
| 3:15 | Upload `potato_uncertain.jpg` | "Confidence is about 61%, below our 70% limit. The system does not name a disease." |
| 3:45 | Upload `not_a_leaf.jpg` | "A classifier must always choose a class, so I added a leaf check that rejects photos like this one." |
| 4:30 | Rename a text file to `.jpg` and upload it | "The server checks the real content, not only the file name." |
| 5:00 | History: search "blight", then delete one record | "Records are stored in SQLite. Deleting one also deletes its photo." |
| 5:45 | Dashboard | "These numbers are calculated from the database." |
| 6:15 | Disease Library: filter Potato, open one card | "This information is stored in a JSON file." |
| 6:45 | `ml/reports/confusion_matrix.png` | "Accuracy is 91.7% on 1,843 test images. The most difficult class is Tomato Late Blight." |
| 7:30 | About page, limitations | "Garden photos are much harder: only 25% were correct. Training with garden photos is my main future work." |

## If something goes wrong

| Problem | Do this |
|---|---|
| Page does not open | Check the terminal and start the application again |
| `Address already in use` | It is already running; press Ctrl+C in the other terminal |
| `No module named flask` | Run `source .venv/bin/activate` |
| Camera does not work | Use a sample photo |
| Nothing works | Show the pictures in `docs/screenshots` |

If the examiner wants to test a leaf, lay **one leaf on plain paper** in good
light. Say before the test that such photos can still be wrong.
