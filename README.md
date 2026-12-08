# Promptable Segmentation for Expert-in-the-Loop Annotation of Oral Lesions

Drawing the outline of a mouth lesion by hand takes a long time. We test if SAM and MedSAM can do it from a box or a few clicks, so the expert only has to check and fix the result.

Course project A (Deep Learning Methods and Applications, aivancity), 2 people: Basile Didierjean (part 1) and Vakaramoko Diomandé (part 2).

**This is a tool to help annotation, not a diagnosis tool.** The masks are proposals: an expert must check and correct every one of them, and no mask is final without the expert.

## What we want to find out

1. Which one is better on phone photos with no training, SAM or MedSAM? With a box, and with clicks.
2. How many clicks before the mask is good enough (Dice 0.8)?
3. Can the model tell us which masks are probably wrong, so the expert looks at those first?
4. Does a little training of the mask decoder help?

## Main results

Test patients only: 1,375 lesions from 249 patients, 95% intervals by patient. The full table is [results/table_summary.csv](results/table_summary.csv) (notebook section 12).

| | Model | Mean Dice | Good masks (Dice 0.8 or more) |
|---|---|---|---|
| One exact box, no training | SAM | 0.694 (0.675 to 0.713) | 42% |
| | MedSAM | 0.529 (0.510 to 0.547) | 15% |
| Up to 10 simulated clicks, no training | SAM | 0.887 after 10 clicks | 92% reached, median 4 clicks |
| | MedSAM | 0.684 after 10 clicks | 49% reached |
| One exact box, mask decoder fine-tuned | SAM, fixed settings | 0.811 (0.801 to 0.822) | 65% |
| | SAM, settings chosen on validation, mean of 3 seeds | 0.829 (0.820 to 0.838) | 70% |

- SAM is better than MedSAM for every class with a box, and with clicks from the 2nd click on (mean Dice 0.54 against 0.46; with a single click MedSAM does a bit better, 0.43 against 0.38).
- Fine-tuning only the mask decoder on the train patients gives +0.135 Dice (+0.121 to +0.150); the 3 seeds differ by 0.005. No clear change for oral cancer (47 test lesions).
- To find the bad masks, SAM's own confidence (`pred_iou`, AUROC 0.83) works better than our uncertainty from moved boxes (0.68). After fine-tuning the two are about equal (0.78 and 0.76). Neither is good enough to skip checking masks.
- Small lesions, OLP and leukoplakia fail the most.

The clicks are simulated with the real outline (an "oracle"), and the box is the perfect one, so these are best cases for the effort of a real expert. More limits are at the end of this page and in section 12 of the notebook.

## Where to look

- [oral_lesions.ipynb](oral_lesions.ipynb): all the code, with explanations and results
- [demo/app.py](demo/app.py): the Gradio demo (section 11)
- [results/](results/): every result file (list below)
- [PLAN.md](PLAN.md): who does what
- [data/README.md](data/README.md): how to get the data, the classes, the traps in the files, and the licence

```
oral_lesions.ipynb      the notebook, sections 1 to 12
demo/app.py             demo: draw a box, get a mask
data/get_data.py        downloads and checks the dataset (needs access)
data/README.md          dataset, classes, licence
results/                CSV results, tables and figures (no photos)
requirements.txt        packages
weights/                fine-tuned decoders (not in git, made by section 10)
```

## Notebook sections

| Part | Section | What it does |
|---|---|---|
| 1 (Basile) | 1. Setup | installs, paths, seed, quick mode |
| | 2. Data | classes, duplicate photos, diagnosis families, rotated photos |
| | 3. Lesion table and split | one line per lesion, 60/40 split by patient |
| | 4. Masks and metrics | Dice, IoU, HD95, intervals by patient |
| | 5. SAM and MedSAM | both models, saved image embeddings |
| | 6. Boxes | result 1: SAM vs MedSAM with a box |
| | 7. Clicks | result 2: simulated clicks, clicks to Dice 0.8 |
| 2 (Vakaramoko) | 8. Uncertainty | result 3: uncertainty from 10 moved boxes vs `pred_iou` |
| | 9. Failure cases | by class, diagnosis and lesion size |
| | 10. Fine-tuning | result 4: mask decoder trained on train patients; 10b settings on validation and 3 seeds; 10c triage after fine-tuning |
| | 11. Demo | Gradio app |
| | 12. Conclusion | summary table, what it means, limits |

## How to run it

The data are not in this repo. You need access to the dataset first: see [data/README.md](data/README.md).

### On Colab

1. Make a GitHub token: Settings > Developer settings > Personal access tokens > Tokens (classic), with the `repo` box ticked. Colab needs it because the repo is private. Give it a short expiry and delete it when the project is over.
2. In Colab: File > Open notebook > GitHub, tick "Include private repos" and open `oral_lesions.ipynb`.
3. Runtime > Change runtime type > T4 GPU.
4. Click the key icon on the left, add the token with the name `GH_TOKEN` and allow the notebook to read it. Never paste the token in a cell.
5. Runtime > Run all. The first cell downloads the photos (5.9 GB).
6. At the end, the last cell downloads `results.zip` and the fine-tuned decoders (`.pt`). Colab deletes everything when you close it. Unzip the results in the repo and put the `.pt` files in `weights/`.
7. **Don't use "Save a copy in GitHub" in Colab**: it would also send the cells that show patient photos. Download the notebook instead (File > Download > .ipynb), clear the cells marked "shows patient photos", then commit.

To check that it all works before the long run, write `QUICK = True` in the setup section. It only takes about 20 photos and saves in another folder (`results_quick/`).

### On your own PC

You need an NVIDIA card. Get the data first ([data/README.md](data/README.md)), then:

```
pip install -r requirements.txt jupyter
jupyter notebook oral_lesions.ipynb
```

### What runs again, and what is read from `results/`

Every long step saves its result in `results/` and reads it back if the file is already there. With the files of this repo, Run all only computes the image embeddings again and draws the tables and figures; nothing is trained again. To compute a step again, delete its file:

| File | Made by | Delete it to run again |
|---|---|---|
| `box.csv` | section 6 | the box predictions |
| `clicks.csv` | section 7 | the click simulation |
| `uncertainty.csv` | section 8 | the 10 moved boxes per lesion |
| `finetune.csv` | section 10 | the fine-tuning of result 4 (about 15 minutes on a T4) |
| `finetune_search.csv` and `finetune_seeds.csv` | section 10b | the 5 training runs of 10b (under an hour on a T4) |
| `uncertainty_finetuned.csv` | section 10c | the moved boxes for the fine-tuned decoder (needs its `.pt` in `weights/`) |

The other files (`table_*.csv`, `fig_*.png`) are drawn again at every run. The `*_run_info.json` files say which commit, packages, GPU and settings made a result. Our runs used Colab (Tesla T4, Python 3.13, torch 2.14, transformers 5.24) and, for part 1, an RTX 2060.

Training on a GPU is not exactly repeatable, so a new training run gives close but not identical numbers.

## Demo

A small app: upload a mouth photo, click two opposite corners of a box around a lesion, get a proposed outline with the model's own quality guess. It uses the fine-tuned decoder from `weights/sam_mask_decoder_lr3e-05_seed0.pt` (made by section 10b, not in git), or the original SAM if the file is not there.

On a computer with no GPU:

```
pip install torch --index-url https://download.pytorch.org/whl/cpu
pip install transformers gradio numpy pillow
python demo/app.py
```

Then open http://127.0.0.1:7860. The first run downloads SAM (about 375 MB). Without a GPU the first box on a new photo takes about 40 seconds, the next ones less than a second.

The app only runs on your computer (no public link), Gradio's usage statistics are off, and nothing is saved on purpose. No photo from the dataset is in the app; use it only with photos you are allowed to use.

## Limits

- One dataset (Sri Lanka), one outline per lesion taken as the truth; we did not measure how much experts differ, and we don't know how the models do on photos from elsewhere.
- Few cancers: 47 test lesions from 24 patients, so wide intervals.
- The clicks are simulated with the real outline and the boxes are perfect: best cases, not the time of a real expert.
- MedSAM was trained with boxes only, so the click comparison is not fair to it.
- The OPMD lesions are smaller in the test patients than in the train patients (median 2.9% against 4.9% of the photo).
- HD95 is in pixels of the photo resized to 1024 px, not in millimetres.
- Section 10b was designed after we had seen result 4 on the test patients; its choices used only validation.

## Data use

The dataset is under CC BY-NC-ND 4.0 and access is on request (details in [data/README.md](data/README.md)). So: cite it, no commercial use, don't share modified copies, and keep this repo private while the data release is up. Never commit photos, masks, `data/processed/` or notebook outputs that show patient photos.

Piyarathne et al., "A comprehensive dataset of annotated oral cavity images for diagnosis of oral cancer and oral potentially malignant disorders", Oral Oncology 156, 106946, 2024. https://doi.org/10.1016/j.oraloncology.2024.106946
