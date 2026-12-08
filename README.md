# EEG hands-on practical · Birkbeck

[![Binder](https://mybinder.org/badge_logo.svg)](https://mybinder.org/v2/gh/TommasoGhilardi/HandsOn-EEG-Birkbeck/HEAD?urlpath=lab/tree/notebooks/01-inspect-and-clean.ipynb)

One short practical on a real EEG recording: browse the traces, decide on a
reference, find bad channels, mark bad moments, and optionally remove a blink
with ICA. The second notebook turns the cleaned recording into an
event-related potential.

## Run it

**On Binder.** Click the badge, then open
`notebooks/01-inspect-and-clean.ipynb` and run the cells in order. The first
launch of a new image can take a few minutes while Binder builds it; later
launches reuse that image and start much faster. If you are teaching, open the
link a few minutes early so a slow build is not in front of the room. If the
plotting widgets misbehave, run `notebooks/00-binder-check.ipynb` first; it
tests the kernel and the widget backend in about twenty seconds.

**Locally.** Install Quarto, then:

```bash
conda env create -f binder/environment.yml
conda activate eeg-hands-on
quarto render notebooks/01-inspect-and-clean.qmd
quarto convert notebooks/01-inspect-and-clean.qmd
jupyter lab
```

## What's here

| Path | What it is |
|---|---|
| `notebooks/01-inspect-and-clean.qmd` | Source of truth for the lesson |
| `notebooks/01-inspect-and-clean.ipynb` | Student notebook, generated with `quarto convert` |
| `notebooks/00-binder-check.ipynb` | Checks the kernel and the widget backend; not taught |
| `binder/environment.yml` | The environment Binder builds |
| `binder/postBuild` | Fails the build if an import or the teaching data is missing |
| `data/README.md` | The recording, where it comes from, and the event codes |
| `scripts/prepare_data.py` | Rebuilds the teaching FIF from the FieldTrip source files |

`old/` is a local archive of the earlier workshops and the original recordings;
it is not needed to run anything here.

## The data

The lesson reads `data/local/auditory_oddball_64_raw.fif`: the first eight
minutes of a FieldTrip/NatMEG oddball recording, 64 EEG channels and two eye
channels at 250 Hz, with four movement artifacts and two deliberately damaged
channels added for the exercises. It is included in this repository, so a
Binder session has everything it needs. `data/README.md` documents the source
and the event codes.

## Licence

The code and text do not have a licence file yet. The recording is derived from
the FieldTrip Oslo workshop data, and its redistribution terms should be
confirmed before this repository is made public.
