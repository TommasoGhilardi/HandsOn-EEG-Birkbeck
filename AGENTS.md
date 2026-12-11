# Birkbeck EEG hands-on: project notes

## What this is

A short, beginner-friendly EEG practical, published as a JupyterLite site and
built from four student notebooks (the last is optional):

1. `Quarto/01-introduction.qmd` — the auditory oddball task, MNE's `Raw`
   object, channel types, the electrode layout, annotations, the trace browser
   and the three reference figures.
2. `Quarto/02-cleaning.qmd` — band-pass filtering, bad channels, average
   reference, interpolation, movement and blink annotations, optional
   ICA. Ends by saving a cleaned FIF.
3. `Quarto/03-erp.qmd` — epoching, baseline correction, trial counts and a
    standard-versus-deviant ERP.
4. `Quarto/04-grand-average.qmd` — grand averages across ten participants.

Keep the conversational voice, short runnable cells and prediction questions.
Notebook 2 writes `Data/clean/001_clean_raw.fif`; Notebook 3
reopens it, so run them in order in the same browser.

## Files

- `Quarto/*.qmd` are the sources; `Notebooks/*.ipynb` are the student
  notebooks. Convert a changed source with `quarto convert`, then run
  `python scripts/polish_notebook.py <notebook>`. The script drops the YAML
  header and the `#|` cell options but keeps `:::` callout fences, which the
  bundled JupyterLab Quarto extension renders.
- `Quarto/Reports/` holds the rendered HTML pages. Rebuild them with
  `quarto render Quarto` from the repository root. Rendering executes the
  notebooks, so Notebook 2 writes the cleaned FIF and Notebook 3 can read it.
  The interactive browser cells and Notebook 3's save cell stay unexecuted
  (`#| eval: false`), so rendering doesn't overwrite the supplied `001-ave.fif`.
- `scripts/build_lite.py` stages the notebooks and the recording, builds the
  JupyterLite site and applies the theme. `python -m http.server 8000
  --directory dist` serves it.
- `.github/workflows/deploy-lite.yml` publishes the site from `main` on push.
- `Quarto/Data-notes.md` documents the recording, its source and the event codes.
  `scripts/prepare_openneuro.py` rebuilds the teaching FIF and group ERP files.
  `scripts/prepare_data.py` is the preparation recipe for the former FieldTrip recording.
- `old/` holds local archives and is ignored by Git. Earlier editions live in
  the `one-notebook` and `binder` branches.

## The recording

`Data/001_raw.fif` is the first eight minutes of OpenNeuro ds003061 `sub-001`,
run 1, at 256 Hz. Use the 64 recorded channel names and BioSemi 64 template.
The teaching copy adds a flat `Fp1`, noisy `P4`, 50 Hz hum, movement and a jaw-like
burst. The other participant averages have no synthetic artifacts. The release
does not designate dedicated EOG; use `Fp2` as a frontal EEG clue for blinks.
Keep only `standard` and `deviant` tones in the teaching annotations.

Keep the acquisition signals in the raw FIF. The reference demo compares them
with `P9`/`P10` and the good-channel EEG average on copies. The ERP comparison
looks at the P300 over `CPz`, `Pz`, `P1`, and `P2`.

## JupyterLite constraints

Everything runs in the browser through Pyodide: only packages already in the
lock (`mne`, `ipympl`, `scikit-learn` and their dependencies) are available,
so avoid adding dependencies or heavy optional packages. Interactive MNE
figures are the main risk; the notebooks must fall back to worked selections
(the four `BAD_motion` intervals) when the widget does not work. The notebooks
read `../Data/...`, because the kernel starts in `Notebooks/`. The Quarto
sources use `Data/...` inside the standalone `Quarto/` project; the notebook
polisher adjusts those paths. Keep the supplied data and tone image copies in sync.
