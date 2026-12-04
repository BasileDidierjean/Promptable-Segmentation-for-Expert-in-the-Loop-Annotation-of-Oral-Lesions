# Promptable Segmentation for Expert-in-the-Loop Annotation of Oral Lesions

Drawing the outline of a mouth lesion by hand takes a long time. We test if SAM and MedSAM can do it from a box or a few clicks, so the expert only has to check and fix the result.

Course project A, 2 people.

## What we want to find out

1. Which one is better on phone photos with no training, SAM or MedSAM? With a box, and with clicks.
2. How many clicks before the mask is good enough (Dice 0.8)?
3. Can the model tell us which masks are probably wrong, so the expert looks at those first?

## Where to look

- [PLAN.md](PLAN.md): who does what, and when
- [data/README.md](data/README.md): how to get the data, the classes, and the traps in the files

## Status

Plan and data are here. No code for the experiments yet. How to rerun everything will go here once there is something to run.
