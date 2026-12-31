# Test cases

Tested on 30 December 2026 on Ubuntu 26.04 with Python 3.11 and Chrome 159.

**How it was tested:** A = automated pytest test in `backend/tests`,
B = checked in Chrome with a browser test script. The sample photos are in
`backend/tests/samples`.

## Detect a disease

| ID | Step | Expected result | Tested by | Result |
|---|---|---|---|---|
| TC-01 | Upload `tomato_late_blight.jpg` and press Detect disease | Tomato, Late Blight, Diseased, with confidence and disease information | B | Pass |
| TC-02 | Upload `pepper_healthy.jpg` | Bell Pepper, No disease detected, Healthy | B | Pass |
| TC-03 | Upload `potato_uncertain.jpg` | No reliable result; no disease named; not saved | B | Pass |
| TC-04 | Drag an image onto the upload area | Preview appears | B | Pass |
| TC-05 | Take a photo with the camera | Preview appears, camera turns off, the model gives a result | B (simulated camera) | Pass |
| TC-06 | Block camera access | Message explains how to continue | B | Pass |
| TC-07 | Press Clear while the leaf is being checked | Page resets; no late result appears | B | Pass |
| TC-08 | Server unreachable during detection | Error message; the image stays for another try | B | Pass |

## Upload validation

| ID | Step | Expected result | Tested by | Result |
|---|---|---|---|---|
| TC-09 | Upload a `.txt` file | Rejected: file type not supported | A, B | Pass |
| TC-10 | Upload an image over 5 MB | Rejected: larger than 5 MB | A, B | Pass |
| TC-11 | Upload an empty file | Rejected: file is empty | A, B | Pass |
| TC-12 | Rename a text file to `leaf.jpg` | Rejected: image could not be opened | A, B | Pass |
| TC-13 | Small PNG file with 14,000 × 14,000 pixels | Rejected: width and height too large | A | Pass |
| TC-14 | File name `../../evil.jpg` | Saved under a random name in the uploads folder only | A | Pass |

## Model and confidence

| ID | Step | Expected result | Tested by | Result |
|---|---|---|---|---|
| TC-15 | Confidence exactly 70% | Shown as a result | A | Pass |
| TC-16 | Confidence 69.99% | Shown as uncertain | A | Pass |
| TC-34 | Upload `not_a_leaf.jpg` (a laptop) | "No supported leaf found"; no disease or confidence; not saved | A, B | Pass |
| TC-17 | Model file missing or damaged | 503 with a clear message; no invented prediction | A | Pass |

## History

| ID | Step | Expected result | Tested by | Result |
|---|---|---|---|---|
| TC-18 | Make a reliable detection, open History | Record with photo, plant, disease, confidence and date | A, B | Pass |
| TC-19 | Search "blight" and choose Potato | Only matching records | A, B | Pass |
| TC-20 | Search `' OR 1=1 --` | No records; the text is not run as SQL | A | Pass |
| TC-21 | Delete one record and confirm | Record and photo are deleted | A, B | Pass |
| TC-22 | Press Delete, then Escape | Nothing is deleted | B | Pass |
| TC-23 | Clear history and confirm | All records and photos deleted; empty message | A, B | Pass |
| TC-24 | Restart the server | Records are still there | A, B | Pass |
| TC-25 | Saving fails (database error) | Result is still shown, with a message | A | Pass |

## Dashboard and library

| ID | Step | Expected result | Tested by | Result |
|---|---|---|---|---|
| TC-26 | Open Dashboard with records | Numbers and charts match the history | A, B | Pass |
| TC-27 | Open Dashboard without records | Empty message | A, B | Pass |
| TC-28 | Library: search "blight", choose Potato | 2 cards | B | Pass |
| TC-29 | Open each of the 10 library pages | Description, treatment, prevention and sources | A, B | Pass |

## General

| ID | Step | Expected result | Tested by | Result |
|---|---|---|---|---|
| TC-30 | Open an unknown page address | Page not found | A, B | Pass |
| TC-31 | Call an unknown API address | 404 as JSON | A | Pass |
| TC-32 | Open pages at 360 px width | No sideways scrolling | B | Pass |
| TC-33 | Unexpected server error | General message; no internal details | A | Pass |

## Additional checks

| Check | Result |
|---|---|
| Automated tests (`python -m pytest backend/tests ml/tests`) | 85 passed |
| 150 randomly damaged JPEG files | No server error: each was read or rejected |
| 48 detections sent in parallel | All answered and saved |
| Accessibility scan (axe) of all pages in Chrome and Firefox | 2 issues found and fixed |
| Installation from an empty folder using the README | Passed on Ubuntu |
| Known vulnerabilities in npm packages | None |
| Known vulnerabilities in the direct Python packages | 1, does not affect this project (see below) |

Pillow 13.0.0 has the known vulnerability CVE-2026-137940 in its `ImageMath`
feature. This project does not use `ImageMath` and accepts only JPEG and PNG
files. Update Pillow when a fixed version is released.

## Problems found and fixed in Phase 10

| Problem | Fix |
|---|---|
| Deleting a record with an extremely large ID caused a server error | Such IDs now return 404 |
| Transparent areas of a PNG could turn black before prediction | They are now white, as the user sees them |
| Library links and headings were unclear for screen readers | Link names and heading order corrected |

## Bug reported after Phase 10

**Problem:** photos that are not leaves also got a disease name. In a check with
ordinary object photos, this happened for about 61% of them.

**Cause:** the disease model must always choose one of its 10 classes.

**Fix:** a leaf check now runs first. In a test through the API with unseen
photos, 0 of 200 object photos and 2 of 200 everyday photos got a disease name.

## Not tested

- Windows and macOS.
- A real camera, and real leaves photographed in a garden.
- Training in Google Colab.
