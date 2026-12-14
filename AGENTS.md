# Birkbeck EEG hands-on: project notes

## Teaching goal

One question runs through this practical: **does the brain respond differently
to the rare tone?** Students should be able to run the Python themselves,
explain what each step did to the EEG and use the output to decide what to
do next. Getting a nice ERP by pressing “Run All” isn't the learning goal.

## Teaching voice

Write like a knowledgeable tutor sitting beside the student. Use plain
British English, “we” for the investigation and “you” for things to try.
Take the science seriously. Make it fun by giving students something to
figure out. An occasional dry aside is welcome. Avoid running jokes,
forced enthusiasm, strings of exclamation marks and praise after every cell.

- **Ask something they can answer.** “If we average the trials, how many
  electrodes will we have left?” beats “Ready for the exciting part?”
  Give them a chance to predict before revealing the answer.
- **Point to evidence.** Name the trace, time, axis or field to inspect.
  What changed, what stayed the same, and why does it matter? Don't leave
  a beginner guessing what `N = 10` means.
- **Let the result lead to the next step.** Introduce a tool when it solves
  a problem students just encountered. Close a section with what they now
  have and what they can do with it. Celebrate real milestones.
- **Keep the science honest.** Explain terms as they arise. Say which
  choices depend on the task. Let students discover artifacts in the traces;
  keep preparation details in the data notes. A scalp map shows scalp
  voltage. A correlation suggests a candidate, not a verdict.

### Sample of the rhythm

> We saved the recording. So where did it go? Before you run the next
> cell, which folder would you look in?

```python
clean_path
```

> Look at the filename: `001_clean_raw.fif`. Clean *and* raw?
> Here, `clean` tells us we've processed it. `_raw.fif` tells us it's still
> one continuous recording. So how do we find the start of each beep?

That last question sets up annotations and events. Use this rhythm where
there's a real decision or surprise, not as a template for every paragraph.

For examples, see [DevStart: pupil data pre-processing](https://devstart.org/CONTENT/EyeTracking/PupilPreprocessing.html)
(try the built-in plot first) and [DeToX: Getting Started](https://detox.devstart.org/Vignettes/GettingStarted.html)
(the Events section explains why we need markers). If the local archives
are available, read `old/Tutorials/Nirs/NirsTutorial6.qmd` for the move from
individual channels to a region and `old/Tutorials/EEG/EEGTutorial3.qmd` for
turning a technical choice into a question. Borrow the pacing and curiosity,
not the old implementation or punctuation.

## How to write the cells

- **One teaching step per runnable cell.** Set up the question in Markdown,
  run a short cell, interpret the result in Markdown, then reuse that named
  result in the next cell. Keep a small self-contained example together
  (e.g. making and plotting three waves). Split a long analysis into steps
  a student can pause at, inspect and rerun.
- Show one participant or channel before repeating the operation for all
  of them. Display a useful example (`participants["001"]`, `raw.info`,
  `grand_standard`, `fit.summary()`) rather than dumping a whole dataset.
  Explain what the object holds, its units and what was averaged.
- Prefer clear names, intermediate results, simple loops and a little
  repetition over clever one-liners, nested containers or helpers that hide
  the EEG operation. Readability matters more than speed or the most
  idiomatic Python. Don't turn the practical into a Python course.
- **Use MNE-Python first**, including its viewers, plots, channel operations,
  grand averages and DataFrame export. Keep dependencies few. Use standard
  Python and small amounts of NumPy, pandas, SciPy or Matplotlib where they
  clarify a step. Use statsmodels for the existing mixed model. Don't add a
  package just to shorten code.
- Keep GIFs, images and plots free of visible captions and figure numbers.
  Use descriptive alt text, readable axes and units. Use callouts sparingly
  for choices, caveats and browser instructions.

## Current lesson flow

Students use **JupyterLite in class**. Root `Welcome.ipynb` introduces
Markdown, running Python and the oddball task. The four lessons follow:

1. `Quarto/01-introduction.qmd` — open the recording with a 1–40 Hz filter
   for viewing. Explore `Raw`, channels, montage, annotations, traces and
   three reference choices. The file on disk is unchanged.
2. `Quarto/02-cleaning.qmd` — reopen the same file unfiltered. Compare
   waves and their sum, read a spectrum, then apply a 50 Hz notch and
   1–40 Hz filter. Identify bad channels, re-reference, interpolate and
   annotate movement, muscle and blink intervals. Save the continuous FIF
   **before** optional ICA. The cocktail party example leads into inspecting
   maps and time courses, then checking a blink correction on a copy.
3. `Quarto/03-erp.qmd` — annotations to events, epochs, baseline, rejection
   and trial counts. Average trials separately per tone. Compare one
   electrode, a whole-scalp difference map and four electrodes together.
   Save both `Evoked` objects with **all 64 electrodes**.
4. `Quarto/04-grand-average.qmd` (optional) — combine four electrodes for
   each person and tone, then use `mne.grand_average` across ten people.
   For the test return to individual curves, crop to 300–500 ms, export to
   pandas and average time. Save 20 measurements to CSV and interpret a
   mixed model with a participant random intercept. **For the picture we
   average people and keep time; for the test we average time and keep people.**

Run 2 and 3 in order in the same browser: 2 writes `Data/clean/001_clean_raw.fif`
and 3 reopens it. Notebook 3's save cell replaces `Data/clean/001-ave.fif`
in the student's copy. Notebook 4 also works with the supplied averages.
Don't assume everyone gets exactly the worked result.

## Next editorial pass

Polish the existing text and simplify difficult steps in place. Preserve the
current structure, data, analysis choices and distribution unless asked to
change them. Read each section as a first-time student: do I know why I'm
running this, where to look afterwards and what the next cell uses? Start
with dense transitions such as ICA selection, trial rejection and the
participant loops. Remove repeated explanations before adding more material.

## Files

- `Quarto/*.qmd` are the sources; `Notebooks/*.ipynb` are the student
  notebooks. Convert a changed source with `quarto convert`, then run
  `python scripts/polish_notebook.py <notebook>`. The script drops the YAML
  header and the `#|` cell options but keeps `:::` callout fences, which the
  bundled JupyterLab Quarto extension renders.
- `Reports/` holds the rendered HTML pages. Rebuild them with
  `quarto render Quarto` from the repository root. Rendering executes the
  notebooks, so Notebook 2 writes the cleaned FIF and Notebook 3 can read it.
  The interactive browser cells and Notebook 3's save cell stay unexecuted
  (`#| eval: false`), so rendering doesn't overwrite the supplied `001-ave.fif`.
- `scripts/build_lite.py` opens `Welcome.ipynb` directly in JupyterLite and builds
  one download: `eeg-practical.zip` with student notebooks, reports, data, images and
  Pixi setup. The self-contained HTML reports open directly in a browser.
  See `Local-setup.md` for Positron and Pixi after class. `python -m http.server 8000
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
The teaching copy adds a flat `FC5`, noisy `P4`, 50 Hz hum, movement and a jaw-like
burst. The other participant averages have no synthetic artifacts. The release
does not designate dedicated EOG; use `Fp2` as a frontal EEG clue for blinks.
Keep only `standard` and `deviant` tones in the teaching annotations.

The raw teaching FIF is re-referenced after acquisition to the mean of
`P9`, `P7` and `TP7`. The demo compares this local reference with `P9`/`P10`
and the good-channel EEG average on copies. The ERP comparison
looks at the P300 over `CPz`, `Pz`, `P1`, and `P2`.

## JupyterLite constraints

Everything runs in the browser through Pyodide: only packages already in the
lock (including `mne`, `ipympl`, `scikit-learn`, `pandas` and `statsmodels`)
are available. Keep the single JupyterLite setup cell inside the warning
after imports, before any plots. It sets MNE logging, the Matplotlib browser
and `%matplotlib widget`. Skip it when rendering static HTML. Interactive MNE
figures are the main risk; mark intervals directly on `working`. The automatic
400 µV peak-to-peak check on non-overlapping half-second windows must
produce `BAD_segment` marks even when the widget does not work. The notebooks
read `../Data/...`, because the kernel starts in `Notebooks/`. The Quarto
sources use `Data/...` inside the standalone `Quarto/` project; the notebook
polisher adjusts those paths. Keep the supplied data and shared images in sync.
