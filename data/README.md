# Data

We use the Sri Lankan oral cavity dataset (Peradeniya): 3,000 phone photos from 714 patients, with lesion outlines drawn by experts.

## Get it

The photos are too big for git (5.9 GB), so they are in the `data-v1` release of this repo. From the repo folder:

```
gh release download data-v1 -D data/raw
python data/get_data.py
```

No `gh`? Download the 6 files from the Releases page, put them in `data/raw/`, then run the script. You need about 18 GB free while it runs, 6 GB after.

You end up with:

```
data/raw/Images/              3000 jpg
data/raw/Annotation.json      outlines (category 1 = lesion, 2 = oral cavity)
data/raw/Imagewise_Data.csv   class and diagnosis of each photo
data/raw/Patientwise_Data.csv age, gender, smoking, betel, alcohol
```

## Classes

Decided before running anything:

| In the dataset | What we call it | Photos | Patients | Lesions |
|---|---|---|---|---|
| Healthy | normal | 729 | 259 | 0 |
| Benign | benign | 748 | 273 | 1,190 |
| OPMD | OPMD | 1,394 | 332 | 2,037 |
| OCA | oral cancer | 129 | 61 | 131 |

A patient can be in more than one class.

Benign is not the same as "normal variation" in the course brief, so we keep it as its own class. Healthy photos have no lesion to segment, so Dice and IoU are only for the other three.

## Things that will bite you

1. The patient ID is the first two parts of the file name. `C-10-12-5.jpg` is patient `C-10`. If you only cut the last number you get 850 patients instead of 714, and the same person lands in train and test.
2. 12 photos are exact copies of another one, and 11 of those are under a different patient ID (C-20 and C-33 for example). Drop the copies, keep both patients in the same split.
3. 145 photos are stored rotated. The outlines match the rotated view, so call `ImageOps.exif_transpose` when you open a photo.
4. `area` in the JSON is wrong almost everywhere. Compute it from the outline. `bbox` is fine.
5. The outlines are one flat list `[x, y, x, y, ...]` and not a list of lists like normal COCO, so pycocotools won't read them as is. Draw them with PIL.
6. The diagnosis names have typos ("Leukplakia", "OLP/ LR"). Clean them before grouping.
7. 6 outlines are empty (one point or a line), and one is only 39 pixels. Drop them.
8. `N-260-01.jpg` is cut short (the file stops at exactly 1.5 MB, the bottom 7% of the photo is missing). Pillow refuses it unless you set `ImageFile.LOAD_TRUNCATED_IMAGES = True`. The lesion is higher up, so it is still usable.

## Licence

CC BY-NC-ND 4.0, and access on Zenodo is on request. So: cite it, no commercial use, don't share modified copies, and **keep this repo private while the data release is up**. Delete the release before making the repo public.

Piyarathne et al., "A comprehensive dataset of annotated oral cavity images for diagnosis of oral cancer and oral potentially malignant disorders", Oral Oncology 156, 106946, 2024. https://doi.org/10.1016/j.oraloncology.2024.106946

Dataset: https://doi.org/10.5281/zenodo.10664056
