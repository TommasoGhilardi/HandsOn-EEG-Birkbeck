"""Prepare run 1 of OpenNeuro ds003061 for the oddball practical."""

import argparse
import csv
from pathlib import Path
from shutil import copy2

import mne
import numpy as np

from prepare_data import ROOT, add_practice_mains_hum, save_verified


SUBJECTS = [f"sub-{number:03d}" for number in range(1, 11)]
EVENT_ID = {"standard": 1, "deviant": 2}
SOURCE_LABELS = {
    "standard": "standard",
    "standard_with_reponse": "standard",
    "oddball": "deviant",
    "oddball_with_reponse": "deviant",
}


def read_run(source, subject):
    stem = source / f"{subject}_task-P300_run-1"
    raw = mne.io.read_raw_eeglab(stem.with_name(stem.name + "_eeg.set"), preload=True)
    with stem.with_name(stem.name + "_channels.tsv").open(encoding="utf-8") as stream:
        channels = [
            row["name"] for row in csv.DictReader(stream, delimiter="\t")
            if row["type"] == "EEG"
        ]
    montage = mne.channels.make_standard_montage("biosemi64")
    if len(channels) != 64 or set(channels) != set(montage.ch_names):
        raise ValueError(f"{subject}: expected the 64 recorded BioSemi scalp sites.")
    raw.pick(montage.ch_names).set_montage(montage)

    with stem.with_name(stem.name + "_events.tsv").open(encoding="utf-8") as stream:
        tones = [
            (float(row["onset"]), SOURCE_LABELS[row["value"]])
            for row in csv.DictReader(stream, delimiter="\t")
            if row["trial_type"] == "stimulus" and row["value"] in SOURCE_LABELS
        ]
    onset, description = zip(*tones)
    raw.set_annotations(mne.Annotations(onset, 0, description))
    raw.info["description"] = f"OpenNeuro ds003061 v1.1.2; {subject}; P300 run 1"
    return raw


def add_teaching_artifacts(raw):
    rng = np.random.default_rng(42)
    raw.apply_function(lambda signal: np.zeros_like(signal), picks=["Fp1"])
    noise = rng.normal(0, 250e-6, size=raw.n_times)
    raw.apply_function(lambda signal: signal + noise, picks=["P4"])
    add_practice_mains_hum(raw, flat_channel="Fp1")

    motion = np.zeros(raw.n_times)
    for onset, strength in [(62.9, 250), (73.1, 350), (84.1, 475), (88.62, 600)]:
        motion += strength * 1e-6 * np.interp(
            raw.times - onset, [0, 0.08, 0.25, 0.8], [0, 1, 0.6, 0], left=0, right=0,
        )
    for channel, scale in [("C3", 1), ("CP4", -0.7), ("CP1", 0.45)]:
        raw.apply_function(lambda signal: signal + scale * motion, picks=[channel])

    # A short, tapered burst of fast activity to imitate jaw muscle activity.
    jaw = np.zeros(raw.n_times)
    mask = (raw.times >= 100) & (raw.times < 100.8)
    seconds = raw.times[mask] - 100
    frequencies = np.arange(30, 101, 4)
    phases = rng.uniform(0, 2 * np.pi, len(frequencies))
    burst = np.sin(2 * np.pi * frequencies[:, None] * seconds + phases[:, None]).sum(axis=0)
    jaw[mask] = 30e-6 * np.hanning(len(seconds)) * burst
    raw.apply_function(lambda signal: signal + jaw, picks=["FT7", "T7", "FT8", "T8"])
    raw.info["description"] += "; teaching copy: simulated channel faults, mains, motion and jaw activity"


def prepare_evokeds(raw, subject, output):
    raw.notch_filter(50).filter(1, 55)
    _, flat = mne.preprocessing.annotate_amplitude(
        raw, flat={"eeg": 0.1e-6}, min_duration=1, bad_percent=50, picks="eeg",
    )
    noisy = mne.preprocessing.find_bad_channels_lof(
        raw, picks=[name for name in raw.ch_names if name not in flat], threshold=2,
    )
    raw.info["bads"] = sorted(set(flat) | set(noisy))
    print(f"{subject}: flagged channels {raw.info['bads']}", flush=True)
    raw.set_eeg_reference("average")
    if raw.info["bads"]:
        raw.interpolate_bads(reset_bads=True)
    events, _ = mne.events_from_annotations(raw, event_id=EVENT_ID)
    epochs = mne.Epochs(
        raw, events, event_id=EVENT_ID, tmin=-0.2, tmax=0.6, baseline=(None, 0),
        preload=True, reject={"eeg": 150e-6},
    )
    counts = {label: len(epochs[label]) for label in EVENT_ID}
    if min(counts.values()) < 30:
        raise ValueError(f"{subject}: too few usable trials: {counts}")
    mne.write_evokeds(output / f"{subject.removeprefix('sub-')}-ave.fif", [epochs[label].average() for label in EVENT_ID], overwrite=True)
    print(f"{subject}: retained {counts}", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path, help="Folder containing run-1 SET, events.tsv and channels.tsv files")
    parser.add_argument("--output", type=Path, default=ROOT / "Data")
    args = parser.parse_args()
    mne.set_log_level("WARNING")
    group = args.output / "clean"
    group.mkdir(parents=True, exist_ok=True)
    for subject in SUBJECTS:
        raw = read_run(args.source, subject)
        if subject == SUBJECTS[0]:
            teaching = raw.copy().crop(tmax=480, include_tmax=False)
            add_teaching_artifacts(teaching)
            save_verified(teaching, args.output.resolve() / "001_raw.fif")
        prepare_evokeds(raw, subject, group)

    if args.output.resolve() == ROOT / "Data":
        for path in [args.output / "001_raw.fif", *(group / f"{number:03d}-ave.fif" for number in range(1, 11))]:
            destination = ROOT / "Quarto/Data" / path.relative_to(args.output)
            destination.parent.mkdir(parents=True, exist_ok=True)
            copy2(path, destination)


if __name__ == "__main__":
    main()
