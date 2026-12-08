# EEG hands-on practical · Birkbeck

One short practical on a real EEG recording: browse the traces, decide on a
reference, find bad channels, mark bad moments, and optionally remove a blink
with ICA. The second notebook turns the cleaned recording into an
event-related potential.

Two ways to run it, same lesson:

- **In your browser** — [open the site](https://tommasoghilardi.github.io/HandsOn-EEG-Birkbeck/lab/index.html?path=notebooks/01-inspect-and-clean.ipynb).
  Nothing to install, no account. Python runs inside the page, so the first
  cell downloads the scientific stack and the recording.
- **On Binder** — [open Notebook 1](https://mybinder.org/v2/gh/TommasoGhilardi/HandsOn-EEG-Birkbeck/binder?urlpath=lab/tree/notebooks/01-inspect-and-clean.ipynb).
  A full JupyterLab session; the first launch builds the image and takes a few
  minutes, later ones reuse it.

If a plot misbehaves, `notebooks/00-lite-check.ipynb` (browser) or
`notebooks/00-binder-check.ipynb` (Binder) isolates the environment in about
twenty seconds.

## Branches

| Branch | What lives there |
|---|---|
| `main` | The browser version. GitHub Actions builds a JupyterLite site from `notebooks/` and `data/`, and publishes it on GitHub Pages. |
| `binder` | The Binder version: `binder/environment.yml`, `binder/postBuild`, and the workflow that pre-builds the image. |

The lesson itself is the same file on both branches; only the hosting setup
differs.

## Run it locally

Install Quarto, then:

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
| `notebooks/00-lite-check.ipynb` | Browser check: MNE, data fetch, widget backend |
| `notebooks/00-binder-check.ipynb` | Binder check: kernel and widget backend |
| `data/README.md` | The recording, where it comes from, and the event codes |
| `scripts/prepare_data.py` | Rebuilds the teaching FIF from the FieldTrip source files |

`old/` is a local archive of the earlier workshops and the original recordings;
it is not needed to run anything here.

## The data

The lesson reads `data/local/auditory_oddball_64_raw.fif`: the first eight
minutes of a FieldTrip/NatMEG oddball recording, 64 EEG channels and two eye
channels at 250 Hz, with four movement artifacts and two deliberately damaged
channels added for the exercises. It is included in this repository, so both
sessions have everything they need. `data/README.md` documents the source and
the event codes.

## Licence

The code and text do not have a licence file yet. The recording is derived from
the FieldTrip Oslo workshop data, and its redistribution terms should be
confirmed before this repository is used widely.
