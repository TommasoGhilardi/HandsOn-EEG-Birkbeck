# FieldTrip teaching EEG data

The practical uses **one file**: `local/auditory_oddball_64_raw.fif`,
derived from the [FieldTrip Oslo workshop][oslo] and its [NatMEG
recording][natmeg]. It contains the first eight continuous minutes at
250 Hz, with 64 of the 128 recorded EEG channels, the two eye channels
(`HEOG` horizontal, `VEOG` vertical), and
one copy of the original annotations. The teaching FIF keeps the source
reference and recorded artifacts, and adds the artifacts the lesson needs
to find: four unlabelled movement bumps, one dead channel, and one noisy
channel. The acquisition notes place the reference on the right mastoid
with ground on the left; the BrainVision header does not specify it.

The 64 EEG sites are matched one-to-one to MNE's `biosemi64` template
by direction on a sphere, with the teaching examples' channels retained.
The FIF uses those 10–10 names and keeps each electrode's measured
coordinates; there is no spatial interpolation during export. The student
head map uses those measured positions.

The EEG and auxiliary inputs are the two matched BrainVision triplets
(`.vhdr`, `.vmrk`, and `.eeg`) from the [official download folder][files].
Put all six files and [`elec.mat`][electrodes] under `old/fieldtrip-source/`
with their original names. The `.mat` file contains the digitised 3D
electrode positions. Install `h5py` in the environment that prepares the
data, then run from the project root:

```bash
python -m pip install h5py
python scripts/prepare_data.py
```

The script corrects the missing-unit import scale, checks alignment, crops
and merges the signals, attaches the montage, renames the eye channels to
`HEOG` and `VEOG`, and verifies the resulting FIF. It also adds the
teaching artifacts: four movement bumps on `C3`,
`CP4` and `CP1`, silence in `FC5`, and extra noise on `P4`. The added
artifacts do not alter the tone markers, EOG, or original source files.
No re-reference or filtering is applied during preparation. Students only
need the FIF; they do not need `h5py` or the
source files to run the notebooks. Notebook 2 writes
`local/auditory_oddball_64_clean_raw.fif` as its checkpoint and Notebook 3
reopens it.

Tone codes are `STI101/1` (standard) and `STI101/2` (deviant). The crop
contains 259 standard and 51 deviant markers; 50 deviant epochs fit fully
inside the crop with a −0.2 to +0.6 s window. Notebook 1 browses the raw
recording; Notebook 2 flags `FC5` and `P4` as bad, interpolates them, marks
four `BAD_motion` intervals in the MNE browser, and marks one detected blink
as `BAD_blink`. The lesson provides worked intervals in case the interactive
browser is unavailable. Notebook 3 leaves out trials that overlap those
annotations or lack a full epoch window. Students can then review the
remaining epochs in MNE's browser and mark individual trials to leave out.

`local/auditory_oddball_64_raw.fif` is tracked in this repository so that a
JupyterLite can serve the recording; the BrainVision inputs and the earlier
archives stay out of Git. Redistribution terms for the recording and the
participant's age still need confirming with the source.

[oslo]: https://www.fieldtriptoolbox.org/workshop/oslo2019/introduction/
[natmeg]: https://www.fieldtriptoolbox.org/workshop/natmeg2014/meg_audodd/
[files]: https://download.fieldtriptoolbox.org/workshop/oslo2019/
[electrodes]: https://download.fieldtriptoolbox.org/workshop/oslo2019/elec.mat
