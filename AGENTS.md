# Birkbeck EEG hands-on: project handoff

## Goal and teaching sequence

Turn the old EEG/NIRS workshop into one short, beginner-friendly practical:
raw EEG → blink inspection → referencing and filtering → epochs → first
event-related potential (ERP). Keep the conversational voice, short
runnable cells, and prediction questions. Plan for roughly 60–75 minutes;
the slot length, student's Python experience, and any live cap demo are
still to be confirmed. Birkbeck's public [Neuroimaging Methods module](https://www.bbk.ac.uk/courses/modules/psyc/PSYC007H7)
does not give an EEG-specific practical agenda.

The [FieldTrip Oslo practical](https://www.fieldtriptoolbox.org/workshop/oslo2019/introduction/)
is both the data source and the teaching model. Use **FieldTrip only**.
Notebook 1 browses the raw recording first (ten seconds, eight minutes,
trace browser), then decides on a reference and repairs the flat and noisy
channels that are built into the FIF. It then handles bad moments: four
movement intervals marked by hand, and blinks either annotated or repaired
with ICA. Notebook 2 will finish with one standard-versus-deviant ERP
comparison. Leave NIRS, batch pipelines, and time–frequency analysis
outside these chapters.

## Data and references

The active lesson uses `data/local/auditory_oddball_64_raw.fif`: the first
eight continuous minutes at 250 Hz, 64 measured EEG channels selected to
approximate BioSemi 64 coverage, two EOG channels (`HEOG` horizontal,
`VEOG` vertical),
and one set of annotations. The preparation also bakes in the teaching
artifacts: four movement bumps on three EEG channels, one dead channel
(`FC5`, zeros), and one noisy channel (`P4`, 250 µV of extra noise).
Source attribution lives in `data/README.md`,
not the student lesson. `python scripts/prepare_data.py`
rebuilds it from the six EEG and aux BrainVision files in
`old/fieldtrip-source/` plus the official `elec.mat` for the montage.
See `data/README.md` for the source, units, and event codes. The source
FIF keeps the acquisition reference and artifacts.
Earlier datasets are archive material under `old/`.

- Acquisition notes say **right mastoid reference**, left mastoid ground.
  The source header doesn't specify it, and the right mastoid isn't
  available as a separate trace. Do not apply average referencing during
  FIF preparation; the first demo needs the original reference.
- Show one head and matching traces per cell: right-mastoid acquisition
  reference (hollow schematic dot); mean of two recorded lateral scalp
  electrodes `P9` and `P10` (near the mastoids, not actual mastoid
  recordings); mean of the good EEG channels in the extract. Use the same
  `C3` and `CP4` traces throughout. The teaching FIF uses approximate
  BioSemi 64 names with the measured positions; exact template
  positions are for display. The FIF carries the original-to-new lookup.
- A common reference changes each waveform, but their pointwise
  difference stays the same. The lesson checks this in code.
- Notebook 1 detects candidates from `VEOG`, then displays one alongside
  `Fp2` for review before marking it. Tone
  markers are `STI101/1` and `STI101/2`: 259 standards and 51 deviants in
  the crop. One deviant lacks the full −0.2 to +0.6 s epoch. The ERP
  example uses `CP1`.

## Files, verification, and Binder

The repository has two hosts for the same lesson. `main` is the browser
version: GitHub Actions builds a JupyterLite site from `notebooks/` and
`data/` and publishes it on GitHub Pages. `binder` is the Binder version,
with `binder/environment.yml`, `binder/postBuild`, and the image-caching
workflow. Notebook 1 starts with a guarded setup cell that only acts when
`sys.platform == "emscripten"`: it installs MNE with `%pip` and fetches the
FIF from the published site, so the rest of the notebook is host-agnostic.

`notebooks/01-inspect-and-clean.qmd` is the source of truth for Notebook 1.
It writes `data/local/auditory_oddball_64_clean_raw.fif` when run in
Jupyter. `notebooks/eeg-hands-on.qmd` is the ignored older all-in-one starter; use
its epoching and ERP cells as material for Notebook 2. Use `quarto convert`
to make the matching notebooks and `quarto render` for worked HTML.
`binder/environment.yml` includes ipympl for the interactive MNE browser
in JupyterLab. Students mark movement intervals on a browser copy, then
transfer them to the working data. Test notebooks from their own
directory. The HTML keeps static plots with worked selections.

The publication target is
[`TommasoGhilardi/HandsOn-EEG-Birkbeck`](https://github.com/TommasoGhilardi/HandsOn-EEG-Birkbeck).
The teaching FIF is tracked so Binder sessions work; `old/` and the rest of
`data/local/` stay ignored. Redistribution terms for the FieldTrip recording
and the participant's age should still be confirmed with the source. The
Binder link targets Notebook 1; it has not been verified live yet. The first
public launch should confirm the build, then a cold session should run all
cells of `notebooks/01-inspect-and-clean.ipynb`.
