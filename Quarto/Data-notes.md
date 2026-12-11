# Auditory oddball teaching data

The practical uses Arnaud Delorme's [OpenNeuro dataset ds003061, v1.1.2](https://openneuro.org/datasets/ds003061/versions/1.1.2) ([DOI](https://doi.org/10.18112/openneuro.ds003061.v1.1.2), CC0). We use run 1 from `sub-001` through `sub-010`.

The recordings were made with BioSemi ActiveTwo and released at 256 Hz. The 64 recorded scalp channel names already match MNE's `biosemi64` template. The teaching FIF uses those standard 10–10 positions and retains the scalp channels only. The release does not designate dedicated EOG channels; the blink exercise uses the frontal EEG as a clue.

- `Data/001_raw.fif` is the first eight minutes of `sub-001`. It keeps recorded activity and adds teaching artifacts: a flat `Fp1`, noisy `P4`, 50 Hz mains interference, four movement bumps and a short jaw-muscle-like burst. Lesson 2 saves `Data/clean/001_clean_raw.fif`.
- The supplied `Data/clean/001-ave.fif` through `010-ave.fif` each store two ERPs from one person's full first run, with no synthetic artifacts applied. The batch preparation applies a 50 Hz notch and a 1–55 Hz band-pass, screens for flat and outlying channels, average-references, interpolates flagged channels, rejects epochs above 150 µV peak-to-peak and baseline-corrects from epoch start through tone onset. The save block in lesson 3 replaces `001-ave.fif` in the student's copy before lesson 4 reads all ten pairs.

Both workflows use `standard` (500 Hz) and `deviant` (1,000 Hz), irrespective of whether the participant pressed a key. White-noise distractors and separate response markers are omitted from the lesson FIFs. The event descriptions come from the BIDS `events.tsv` sidecars.

## Rebuild the teaching files (maintainers)

Download the `*_eeg.set`, `*_channels.tsv`, and `*_events.tsv` files for `task-P300_run-1` from each of `sub-001` through `sub-010`. Put them in one local folder, keeping their original filenames. The recordings are available through OpenNeuro and at `https://s3.amazonaws.com/openneuro.org/ds003061/<subject>/eeg/<filename>`.

From the full repository root, run `python scripts/prepare_openneuro.py <source-folder>` in an environment with MNE and scikit-learn. This updates both copies of the teaching data. The standalone project already contains the prepared files.
