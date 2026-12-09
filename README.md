# EEG hands-on practical · Birkbeck

One short practical on a real EEG recording: browse the traces, decide on a
reference, find bad channels, mark bad moments, and optionally remove a blink
with ICA. The second notebook turns the cleaned recording into an
event-related potential.

**[Open Notebook 1 in JupyterLite](https://tommasoghilardi.github.io/HandsOn-EEG-Birkbeck/lab/index.html?path=notebooks/01-inspect-and-clean.ipynb).**
Python runs in your browser. The site loads the scientific packages at kernel
startup, so there's no installation cell. The first launch still takes time to
download the runtime, packages, and recording. If the interactive plot fails,
try `notebooks/00-lite-check.ipynb` to check the browser kernel and widget
separately. The browser build bundles the JupyterLab Quarto extension, so the
callouts in the notebooks render as boxes instead of raw `:::` fences.

Switch the light or dark interface under **Settings → Theme**.

## Publish the browser version

In **Settings → Pages → Build and deployment**, set **Source** to
**GitHub Actions**. Then run **Build and publish the browser version** from
the Actions tab, or push to `main`. The workflow publishes Notebook 1,
the browser check, and the teaching recording.

## Run it locally

Install Quarto, then:

```bash
conda env create -f environment.yml
conda activate eeg-hands-on
quarto render notebooks/01-inspect-and-clean.qmd
quarto convert notebooks/01-inspect-and-clean.qmd
python scripts/polish_notebook.py notebooks/01-inspect-and-clean.ipynb
jupyter lab
```

## What's here

| Path | What it is |
|---|---|
| `notebooks/01-inspect-and-clean.qmd` | Source of truth for the lesson |
| `notebooks/01-inspect-and-clean.ipynb` | Student notebook, converted from Quarto and polished for Jupyter Markdown |
| `notebooks/00-lite-check.ipynb` | Browser check: MNE, data access, widget backend |
| `data/README.md` | The recording, where it comes from, and the event codes |
| `scripts/prepare_data.py` | Rebuilds the teaching FIF from the FieldTrip source files |

`old/` is a local archive of the earlier workshops and the original recordings;
it is not needed to run anything here.

## The data

The lesson reads `data/local/auditory_oddball_64_raw.fif`: the first eight
minutes of a FieldTrip/NatMEG oddball recording, 64 EEG channels and two eye
channels at 250 Hz, with four movement artifacts and two deliberately damaged
channels added for the exercises. It ships with the JupyterLite site.
`data/README.md` documents the source and
the event codes.

## Licence

The code and text do not have a licence file yet. The recording is derived from
the FieldTrip Oslo workshop data, and its redistribution terms should be
confirmed before this repository is used widely.
