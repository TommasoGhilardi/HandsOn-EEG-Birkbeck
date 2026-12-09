# Birkbeck EEG hands-on: project notes

## What this is

A short, beginner-friendly EEG practical, published as a JupyterLite site and
built from three student notebooks:

1. `Quarto/01-introduction.qmd` — the auditory oddball task, MNE's `Raw`
   object, channel types, the electrode layout and the trace browser.
2. `Quarto/02-cleaning.qmd` — band-pass filtering, bad channels, the three
   reference figures, interpolation, movement and blink annotations, optional
   ICA. Ends by saving a cleaned FIF.
3. `Quarto/03-erp.qmd` — epoching, baseline correction, trial counts and a
   standard-versus-deviant ERP.

Keep the conversational voice, short runnable cells and prediction questions.
Notebook 2 writes `Data/local/auditory_oddball_64_clean_raw.fif`; Notebook 3
reopens it, so run them in order in the same browser.

## Files

- `Quarto/*.qmd` are the sources; `Notebooks/*.ipynb` are the student
  notebooks. Convert a changed source with `quarto convert`, then run
  `python scripts/polish_notebook.py <notebook>`. The script drops the YAML
  header and the `#|` cell options but keeps `:::` callout fences, which the
  bundled JupyterLab Quarto extension renders.
- `Notebooks/00-lite-check.ipynb` is a browser sanity check, not a lesson.
- `Quarto/Reports/` holds the rendered HTML pages. Rebuild them with
  `quarto render Quarto` from the repository root. Rendering executes the
  notebooks, so Notebook 2 writes the cleaned FIF and Notebook 3 can read it.
  The interactive browser cells stay unexecuted (`#| eval: false`).
- `scripts/build_lite.py` stages the notebooks and the recording, builds the
  JupyterLite site and applies the theme. `python -m http.server 8000
  --directory dist` serves it.
- `.github/workflows/deploy-lite.yml` publishes the site from `main` on push.
- `Data/README.md` documents the recording, its source and the event codes.
  `scripts/prepare_data.py` rebuilds the teaching FIF from the BrainVision
  files kept in `old/fieldtrip-source/` plus `elec.mat`.
- `old/` holds local archives and is ignored by Git. Earlier editions live in
  the `one-notebook` and `binder` branches.

## The recording

`Data/local/auditory_oddball_64_raw.fif`: the first eight minutes at 250 Hz,
64 measured EEG channels with BioSemi 64 names and measured positions, two EOG
channels (`HEOG`, `VEOG`), and one set of annotations. The preparation bakes
in four movement bumps, a dead channel (`FC5`) and a noisy channel (`P4`).
Tone markers are `STI101/1` (259 standards) and `STI101/2` (51 deviants);
one deviant lacks a full −0.2 to +0.6 s window. The ERP comparison looks at
the early mismatch response over `FC1`, `FCz`, `FC2`, and `Cz`.

The acquisition reference is the **right mastoid** (left mastoid ground). It
is not a separate trace in the file. Do not average-reference the FIF during
preparation: the reference section compares the recorded reference first, then
the mean of `P9` and `P10`, then the average of the good EEG channels. Those
figures use the same `C3` and `CP4` traces throughout, and check that their
pointwise difference does not change. The scalp map uses the measured
positions in the teaching FIF.

## JupyterLite constraints

Everything runs in the browser through Pyodide: only packages already in the
lock (`mne`, `ipympl`, `scikit-learn` and their dependencies) are available,
so avoid adding dependencies or heavy optional packages. Interactive MNE
figures are the main risk; the notebooks must fall back to worked selections
(the four `BAD_motion` intervals) when the widget does not work. The notebooks
read `../Data/local/...`, because the kernel starts in `Notebooks/`.
