# Plan

We have until Monday 14 December and we are 2, so we only do the minimum from the brief. The demo is a bonus. No fine-tuning.

Person 1 does the beginning and Person 2 does the end. **Who is who: to decide.**

## Person 1: data and boxes

- [ ] Table of all lesions: class, patient, box, split
- [ ] Split by patient, 60% train and 40% test, same class balance. We train nothing, "train" is only for picking settings
- [ ] Outline to mask, photos at 1024 px on the long side
- [ ] Metrics: Dice, IoU, HD95 for the border, with confidence intervals by patient
- [ ] Load SAM and MedSAM, save the image embeddings so the next runs are fast
- [ ] **Result 1: SAM vs MedSAM with a box, per class**
- [ ] Report: intro, data, box part. Slides: first 5 minutes

## Person 2: clicks, uncertainty, failures

- [ ] Click simulator: first click in the middle of the lesion, then in the biggest mistake, 10 clicks max
- [ ] **Result 2: SAM vs MedSAM with clicks, and the curve of clicks needed to reach Dice 0.8**
- [ ] Uncertainty: move the box a little 10 times and see how much the mask changes
- [ ] **Result 3: are the uncertain masks really the bad ones?** Spearman, AUROC for Dice under 0.8, and how many bad masks we catch if the expert checks the 20% most uncertain. Compare with the confidence SAM already gives
- [ ] Failure cases by lesion size, class and diagnosis. OSF is spread out everywhere so it will probably be hard
- [ ] Report: clicks, uncertainty, discussion, limits. Slides: last 5 minutes
- [ ] Bonus: small Gradio demo

## Calendar

| Date | Person 1 | Person 2 |
|---|---|---|
| Fri 4 | Plan and data on GitHub | Get the data |
| Sat 5, Sun 6 | Table, split, masks, metrics. **Sunday night: both models work on 20 photos, pushed** | Click simulator on fake masks, read the SAM and MedSAM papers |
| Mon 7, Tue 8 | All the boxes. **Tuesday night: handoff** | Plug the clicks into the 20 photos version |
| Wed 9, Thu 10 | Write their part of the report, check Person 2's code | Run all the clicks, then the uncertainty |
| Fri 11, Sat 12 | Final tables, how to rerun in the README | Failure cases, figures. Demo only if the rest is done |
| Sun 13 | Put the report together, slides, rehearse | Same |
| Mon 14 | Hand in | Same |

If the handoff is late we drop the demo first, then HD95.

## Who writes which file

| File | Who |
|---|---|
| `oral/data.py`, `oral/metrics.py`, `oral/models.py` | Person 1, Person 2 imports them |
| `oral/prompts.py` (clicks, moved boxes) | Person 2 |
| `scripts/01_prepare.py`, `scripts/02_box.py` | Person 1 |
| `scripts/03_clicks.py`, `scripts/04_uncertainty.py`, `scripts/05_figures.py` | Person 2 |
| `tests/test_core.py` | both |

Columns, so we can work at the same time without waiting:

- `data/processed/lesions.csv`: lesion_id, image, group, class, diagnosis, split, x0, y0, x1, y1, area_frac (box in pixels of the 1024 photo)
- `results/box.csv`: lesion_id, model, dice, iou, hd95, pred_iou
- `results/clicks.csv`: lesion_id, model, n_clicks, dice, iou
- `results/uncertainty.csv`: lesion_id, model, uncertainty, dice

## Already decided

- One lesion = one mask = one prompt.
- Classes are in [data/README.md](data/README.md).
- Models: `facebook/sam-vit-base` and `wanglab/medsam-vit-base`, with `transformers`. Same size, so it's a fair comparison.
- MedSAM wants the photo squashed to 1024x1024 with values from 0 to 1, like in the official script. The config on Hugging Face uses SAM's normalisation instead, don't trust it.
- MedSAM was trained with boxes only. If it's bad with clicks that's expected, we still report it.
- Pick settings on train, report numbers on test only.
- GPU: Basile's RTX 2060, or Kaggle / Colab if it's too small. Not tested yet.

## Rules

- Never commit photos or the dataset files. `.gitignore` blocks `data/raw/`.
- One branch per task, and the other one has a quick look before merging.
