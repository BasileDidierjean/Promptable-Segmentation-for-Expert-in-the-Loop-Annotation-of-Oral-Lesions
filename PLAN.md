# Plan

We are 2, so the code is cut in two halves. Everything is in one notebook, `oral_lesions.ipynb`, and each step is explained in it.

## What we hand in

- [ ] A short report: introduction, methods, results, discussion, limitations
- [ ] The code in this repo, with a README that explains how to get the same results
- [ ] A 10-minute presentation, including what the results mean for a tool where the expert checks the masks

## The notebook

Each section has the same shape: a bit of text before (what we do and why), the code, then a bit of text after (what we see in the result).

### Part 1 (Basile)

- [ ] **1. Setup**: the goal of the project, installs, paths, random seed
- [ ] **2. Look at the data**: classes, number of patients, some examples, the problems in the files and how we fix them
- [ ] **3. Lesion table and split**: one line per lesion, 60% of patients in train and 40% in test, same class balance
- [ ] **4. Masks and metrics**: outline to mask, photos at 1024 px on the long side, then Dice, IoU and HD95 (for the border), with confidence intervals by patient
- [ ] **5. SAM and MedSAM**: load both, save the image embeddings so the next runs are fast
- [ ] **6. Boxes**: box made from the real mask. **Result 1: SAM vs MedSAM with a box, per class**
- [ ] **7. Clicks**: first click in the middle of the lesion, then in the biggest mistake, 10 clicks max. **Result 2: SAM vs MedSAM with clicks, per class, and the curve of clicks needed to reach Dice 0.8**

### Part 2 (Vakaramoko)

- [ ] **8. Uncertainty**: move the box a little 10 times and see how much the mask changes. **Result 3: are the uncertain masks really the bad ones?** Spearman, AUROC for Dice under 0.8, and how many bad masks we catch if the expert checks the 20% most uncertain. Compare with the confidence SAM already gives
- [ ] **9. Failure cases**: by lesion size, class and diagnosis, with examples. OSF is spread out everywhere so it will probably be hard
- [ ] **10. Fine-tuning**: train only the mask decoder on a small part of the train patients, the rest of the model stays frozen. Use the model that is best with boxes on the train patients. **Result 4: before vs after fine-tuning, on the same test lesions as Result 1**
- [ ] **11. Demo**: small Gradio app where you draw a box and get a mask, with the uncertainty score
- [ ] **12. Conclusion**: all the results in one table, and what it means for the expert

## Report, README and slides

| | Basile | Vakaramoko |
|---|---|---|
| Report | Introduction, methods and results for data, boxes and clicks | Methods and results for uncertainty, failures and fine-tuning, discussion, limitations |
| README | Install, get the data, run part 1 | Run part 2 and the demo |
| Slides | First 5 minutes: the problem, the data, boxes and clicks | Last 5 minutes: uncertainty, fine-tuning, demo, what it means for the expert |

We both read everything before handing it in.

## Files

- `oral_lesions.ipynb`: all the code and the explanations
- `requirements.txt`: the packages
- `data/processed/lesions.csv`: lesion_id, image, group, class, diagnosis, split, w, h, x0, y0, x1, y1, area_frac (photo size and box in pixels of the 1024 photo)
- `results/box.csv`: lesion_id, model, dice, iou, hd95, pred_iou
- `results/clicks.csv`: lesion_id, model, n_clicks, dice, iou
- `results/uncertainty.csv`: lesion_id, model, uncertainty, dice
- `results/finetune.csv`: same columns as `box.csv`

Every long step saves its result in a file, and loads it if the file is already there. So you can open the notebook and work on part 2 without running all of part 1 again.

## Already decided

- One lesion = one mask = one prompt.
- Classes are in [data/README.md](data/README.md).
- Models: `facebook/sam-vit-base` and `wanglab/medsam-vit-base`, with `transformers`. Same size, so it's a fair comparison.
- MedSAM wants the photo squashed to 1024x1024 with values from 0 to 1, like in the official script. The config on Hugging Face uses SAM's normalisation instead, don't trust it.
- MedSAM was trained with boxes only. If it's bad with clicks that's expected, we still report it.
- Train patients are for picking settings and fine-tuning. The numbers in the report come from test patients only.
- GPU: Colab.

## Rules

- Only one person edits the notebook at a time. Two versions of a notebook are a pain to merge. Pull before you start, push when you stop.
- Before handing in: restart the kernel and run everything from top to bottom.
- Never commit photos or the dataset files. `.gitignore` blocks `data/raw/`.
- Notebook outputs count too: clear the cells that show patient photos before committing. Tables and curves can stay.
