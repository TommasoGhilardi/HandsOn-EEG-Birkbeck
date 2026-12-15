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


def burst_noise(rng, sfreq, n_signals, n_samples, low, high):
    """Filter padded noise so the filter edges stay outside the burst."""
    pad = int(sfreq)
    noise = rng.standard_normal((n_signals, n_samples + 2 * pad))
    filtered = mne.filter.filter_data(noise, sfreq, low, high)
    return filtered[:, pad:pad + n_samples]


def add_movements(raw, rng):
    """Mix shared cable movement with smaller, local contact disturbances."""
    sfreq = raw.info["sfreq"]
    positions = raw.get_montage().get_positions()["ch_pos"]
    xyz = np.array([positions[name] for name in raw.ch_names])
    local_rng = np.random.default_rng(43)
    motion = np.zeros((len(xyz), raw.n_times))
    # Opposite pulls in different regions survive average re-referencing.
    movements = [(62.90, 460, "C3", "CP4"), (73.10, 500, "F4", "P7"),
                 (84.10, 540, "P3", "F8"), (88.62, 600, "FC4", "CP3")]
    for onset, peak, first, second in movements:
        mask = (raw.times >= onset) & (raw.times < onset + 0.8)
        t = raw.times[mask] - onset
        envelope = np.interp(t, [0, .06, .28, .52, .8], [0, 1, .75, .95, 0])
        swings = burst_noise(rng, sfreq, 4, len(t), 4, 17)
        jitter = burst_noise(rng, sfreq, 3, len(t), 18, 55)
        sources = envelope * (swings[0] + 0.5 * swings[1:] + 0.28 * jitter)
        sources /= np.max(np.abs(sources), axis=1, keepdims=True)
        distances = [np.linalg.norm(xyz - positions[name], axis=1) for name in (first, second)]
        a, b = np.exp(-0.5 * (np.array(distances) / 0.048) ** 2)
        local = burst_noise(local_rng, sfreq, len(xyz), len(t), 5, 45)
        gains = np.column_stack((a, -0.8 * b, local_rng.uniform(-0.22, 0.22, len(xyz))))
        motion[:, mask] = peak * 1e-6 * (gains @ sources + 0.12 * envelope * local)
    for channel, disturbance in zip(raw.ch_names, motion):
        raw.apply_function(lambda signal: signal + disturbance, picks=[channel])


def add_jaw_burst(raw, rng):
    """Exaggerated bilateral EMG with a weaker contribution across the scalp."""
    positions = raw.get_montage().get_positions()["ch_pos"]
    mask = (raw.times >= 100) & (raw.times < 101.5)
    seconds = raw.times[mask] - 100
    envelope = np.interp(seconds, [0, .09, .3, .45, .69, .9, 1.14, 1.37, 1.5],
                         [0, .9, 1, .65, 1, .78, 1, .85, 0])
    emg = burst_noise(rng, raw.info["sfreq"], 3 + len(raw.ch_names), len(seconds), 20, 120)
    shared, left, right = emg[:3]
    for i, channel in enumerate(raw.ch_names):
        # Weight by distance in metres from the nearest temporal electrode.
        distances = [np.linalg.norm(positions[channel] - positions[name])
                     for name in ("T7", "FT7", "T8", "FT8")]
        lateral = np.tanh(positions[channel][0] / 0.035)
        side = ((1 - lateral) * left + (1 + lateral) * right) / 2
        weight = np.exp(-0.5 * (min(distances) / 0.05) ** 2)
        amplitude = (115 + 455 * weight) * 1e-6
        activity = 0.3 * shared + 0.6 * side + 0.74 * emg[i + 3]
        jaw = np.zeros(raw.n_times)
        jaw[mask] = amplitude * envelope * activity
        raw.apply_function(lambda signal: signal + jaw, picks=[channel])


def add_teaching_artifacts(raw):
    rng = np.random.default_rng(42)
    noise = rng.normal(0, 250e-6, size=raw.n_times)
    raw.apply_function(lambda signal: signal + noise, picks=["P4"])
    add_practice_mains_hum(raw, flat_channel="Fp1")
    add_movements(raw, rng)
    add_jaw_burst(raw, rng)
    raw.info["description"] += "; teaching copy: simulated channel faults, mains, motion and jaw activity"


def reference_teaching_copy(raw):
    """Make the original near-flat Fp1 fault visible despite re-referencing."""
    raw.set_eeg_reference(["P9", "P7", "TP7"])
    raw.apply_function(lambda signal: np.zeros_like(signal), picks=["Fp1"])
    raw.info["description"] += "; re-referenced to mean of P9, P7 and TP7 for teaching"


def prepare_evokeds(raw, subject, output):
    raw.notch_filter(50).filter(1, 55)
    _, flat = mne.preprocessing.annotate_amplitude(
        raw, flat={"eeg": 0.1e-6}, min_duration=1, bad_percent=50, picks="eeg",
    )
    # In these ten runs Fp1 is nearly flat, but small fluctuations defeat
    # the consecutive-sample test. Exclude it before LOF and referencing.
    bads = set(flat) | {"Fp1"}
    noisy = mne.preprocessing.find_bad_channels_lof(
        raw, picks=[name for name in raw.ch_names if name not in bads], threshold=2,
    )
    raw.info["bads"] = sorted(bads.union(noisy))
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
            reference_teaching_copy(teaching)
            save_verified(teaching, args.output.resolve() / "001_raw.fif")
        prepare_evokeds(raw, subject, group)

    if args.output.resolve() == ROOT / "Data":
        for path in [args.output / "001_raw.fif", *(group / f"{number:03d}-ave.fif" for number in range(1, 11))]:
            destination = ROOT / "Quarto/Data" / path.relative_to(args.output)
            destination.parent.mkdir(parents=True, exist_ok=True)
            copy2(path, destination)


if __name__ == "__main__":
    main()
