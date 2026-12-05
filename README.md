# Promptable Segmentation for Expert-in-the-Loop Annotation of Oral Lesions

Drawing the outline of a mouth lesion by hand takes a long time. We test if SAM and MedSAM can do it from a box or a few clicks, so the expert only has to check and fix the result.

Course project A, 2 people.

## What we want to find out

1. Which one is better on phone photos with no training, SAM or MedSAM? With a box, and with clicks.
2. How many clicks before the mask is good enough (Dice 0.8)?
3. Can the model tell us which masks are probably wrong, so the expert looks at those first?

## Where to look

- [oral_lesions.ipynb](oral_lesions.ipynb): all the code, with explanations
- [PLAN.md](PLAN.md): who does what
- [data/README.md](data/README.md): how to get the data, the classes, and the traps in the files

## How to run it

### On Colab

1. Make a GitHub token: Settings > Developer settings > Personal access tokens > Tokens (classic), with the `repo` box ticked. Colab needs it because the repo is private.
2. In Colab: File > Open notebook > GitHub, tick "Include private repos" and open `oral_lesions.ipynb`.
3. Runtime > Change runtime type > T4 GPU.
4. Click the key icon on the left, add the token with the name `GH_TOKEN` and allow the notebook to read it.
5. Runtime > Run all. The first cell downloads the photos (5.9 GB).
6. At the end of part 1 you get `results.zip`. Unzip it in the repo and commit the `results` folder, Colab deletes everything when you close it.

To check that it all works before the long run, write `QUICK = True` in the setup section. It only takes about 20 photos and saves in another folder.

### On your own PC

You need an NVIDIA card. Get the data first ([data/README.md](data/README.md)), then:

```
pip install -r requirements.txt jupyter
jupyter notebook oral_lesions.ipynb
```

## Status

Part 1 (data, boxes, clicks) is done. The full run took 39 minutes on an RTX 2060, the results are in `results/` and the notebook shows the tables and charts.

Main results on the 1,375 test lesions:

- With one box, SAM is better than MedSAM for every class (Dice 0.69 against 0.53). 42% of the SAM masks are good (Dice 0.8 or more).
- With clicks, SAM needs 4 clicks for half of the lesions, and after 10 clicks 92% are good. MedSAM stays around 50%.
