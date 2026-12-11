"""Crop and combine the FieldTrip Oslo EEG and auxiliary files into one FIF."""

import argparse
from collections import Counter
from pathlib import Path
from tempfile import TemporaryDirectory

import mne
import numpy as np
from scipy.optimize import linear_sum_assignment
from scipy.spatial.distance import cdist


ROOT = Path(__file__).resolve().parents[1]
DEMO_CHANNELS = {
    "EEG003", "EEG020", "EEG032", "EEG036", "EEG047", "EEG051", "EEG061", "EEG124",
}


def match_teaching_channels(eeg):
    measured = eeg.get_montage().get_positions()["ch_pos"]
    center = mne.bem.fit_sphere_to_headshape(eeg.info, units="m")[1]
    positions = np.array([measured[name] for name in eeg.ch_names]) - center
    template = mne.channels.make_standard_montage("biosemi64")
    targets = np.array(list(template.get_positions()["ch_pos"].values()))

    # Compare directions on a unit sphere so head size doesn't drive the match.
    positions /= np.linalg.norm(positions, axis=1, keepdims=True)
    targets /= np.linalg.norm(targets, axis=1, keepdims=True)
    cost = cdist(targets, positions)
    # Unit vectors are at most two units apart. Prioritise the lesson channels
    # over any otherwise closer match, without using an electrode twice.
    required = [eeg.ch_names.index(channel) for channel in sorted(DEMO_CHANNELS)]
    cost[:, required] -= 3

    # Keep the source electrode already used for O1 in the teaching recording.
    o1_target = template.ch_names.index("O1")
    o1_source = eeg.ch_names.index("EEG092")
    cost[o1_target, :] = np.inf
    cost[:, o1_source] = np.inf
    cost[o1_target, o1_source] = 0

    target_indices, recorded_indices = linear_sum_assignment(cost)
    return {
        eeg.ch_names[recorded]: template.ch_names[target]
        for target, recorded in zip(target_indices, recorded_indices)
    }


def add_practice_motion(eeg):
    motion_uv = np.zeros(eeg.n_times)
    # Three between-trial examples and one spanning the standard at 88.784 s.
    for onset, strength in [(62.9, 250), (73.1, 350), (84.1, 475), (88.62, 600)]:
        bump = np.interp(
            eeg.times - onset, [0, 0.08, 0.25, 0.8],
            [0, 1, 0.6, 0], left=0, right=0,
        )
        motion_uv += strength * bump
    for channel, scale in [("EEG032", 1), ("EEG036", -0.7), ("EEG124", 0.45)]:
        eeg.apply_function(
            lambda signal: signal + scale * motion_uv * 1e-6, picks=[channel]
        )


def add_practice_faults(eeg):
    # A dead electrode and one that never stops shouting, for the quality check.
    eeg.apply_function(lambda signal: np.zeros_like(signal), picks=["EEG020"])
    noise = np.random.default_rng(42).normal(0, 250e-6, size=eeg.n_times)
    eeg.apply_function(lambda signal: signal + noise, picks=["EEG047"])


def add_practice_mains_hum(eeg, flat_channel="FC5"):
    # Simulate mains interference without bringing the flat channel back to life.
    hum = np.sin(2 * np.pi * 50 * eeg.times)
    live_channels = [name for name in eeg.copy().pick("eeg").ch_names if name != flat_channel]
    for name, amplitude in zip(live_channels, np.linspace(12e-6, 22e-6, len(live_channels))):
        eeg.apply_function(lambda signal, amplitude=amplitude: signal + amplitude * hum, picks=[name])


def read_fieldtrip_montage(path, channels):
    if not path.is_file():
        raise FileNotFoundError(f"Put the FieldTrip Oslo elec.mat file at {path}.")
    try:
        import h5py
    except ImportError as error:
        raise ImportError("Preparing the FIF montage requires h5py; see data/README.md.") from error

    with h5py.File(path, "r") as mat:
        elec = mat["elec"]
        unit = "".join(map(chr, elec["unit"][:].ravel()))
        names = [
            "".join(map(chr, mat[reference][:].ravel()))
            for reference in elec["label"][:].ravel()
        ]
        xyz_cm = elec["elecpos"][:].T
    if unit != "cm" or xyz_cm.shape != (len(names), 3) or len(set(names)) != len(names):
        raise ValueError("Unexpected FieldTrip electrode labels, units, or positions.")

    positions = dict(zip(names, xyz_cm / 100))  # MNE expects metres.
    for name in channels:
        if name not in positions or not np.isfinite(positions[name]).all():
            raise ValueError(f"No valid electrode position for {name}.")

    # The Oslo forward-modelling notes document the Polhemus head coordinate frame.
    return mne.channels.make_dig_montage(ch_pos=positions, coord_frame="head")


def prepare_fieldtrip():
    prefix = ROOT / "old" / "fieldtrip-source" / "oddball1_mc_downsampled"
    # Both FieldTrip headers omit channel units. The exported samples are in volts.
    eeg = mne.io.read_raw_brainvision(f"{prefix}_eeg.vhdr", scale=1e6)
    aux = mne.io.read_raw_brainvision(
        f"{prefix}_aux.vhdr", scale=1e6, eog=["EOG001", "EOG002"]
    )
    if (
        eeg.n_times != aux.n_times
        or eeg.info["sfreq"] != 250
        or eeg.info["sfreq"] != aux.info["sfreq"]
        or eeg.first_samp != aux.first_samp
        or not np.array_equal(eeg.annotations.onset, aux.annotations.onset)
        or not np.array_equal(eeg.annotations.duration, aux.annotations.duration)
        or not np.array_equal(eeg.annotations.description, aux.annotations.description)
    ):
        raise ValueError("The FieldTrip EEG and auxiliary recordings are not aligned.")

    eeg.crop(tmax=480, include_tmax=False)
    eeg.set_montage(read_fieldtrip_montage(prefix.with_name("elec.mat"), eeg.ch_names))
    display_labels = match_teaching_channels(eeg)
    eeg.pick(sorted(display_labels)).load_data()
    add_practice_motion(eeg)
    add_practice_faults(eeg)
    eeg.rename_channels(display_labels)
    add_practice_mains_hum(eeg)
    eeg.set_montage("biosemi64")
    aux.crop(tmax=480, include_tmax=False).pick("eog").load_data()
    aux.rename_channels({"EOG001": "HEOG", "EOG002": "VEOG"})
    eeg.add_channels([aux], force_update_info=True)
    eeg.annotations.rename({"STI101/1": "standard", "STI101/2": "deviant"})
    eeg.info["description"] = (
        "Auditory oddball; first 480 s; original acquisition reference; "
        "four unlabelled simulated motion artifacts and 50 Hz mains hum for teaching\n"
        "64 EEG channels with BioSemi 64 10-10 names and template positions"
    )
    return eeg, ROOT / "Data" / "oddball_raw.fif"


def save_verified(raw, destination):
    destination.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=destination.parent) as directory:
        staging_file = Path(directory) / destination.name
        raw.save(staging_file, fmt="single")
        saved = mne.io.read_raw_fif(staging_file, preload=False)
        if (
            saved.n_times != raw.n_times
            or saved.info["sfreq"] != raw.info["sfreq"]
            or saved.ch_names != raw.ch_names
            or saved.get_channel_types() != raw.get_channel_types()
            or saved.info["description"] != raw.info["description"]
            or saved.info["custom_ref_applied"] != raw.info["custom_ref_applied"]
            or not np.allclose(
                [channel["loc"][:3] for channel in saved.info["chs"]],
                [channel["loc"][:3] for channel in raw.info["chs"]],
                equal_nan=True,
            )
            or not np.array_equal(saved.annotations.description, raw.annotations.description)
            or not np.allclose(
                saved.annotations.onset, raw.annotations.onset, rtol=0, atol=1e-4
            )
        ):
            raise ValueError("The saved FIF did not preserve the recording metadata.")
        staging_file.replace(destination)
    display_path = destination.relative_to(ROOT) if destination.is_relative_to(ROOT) else destination
    print(f"Saved {display_path} ({destination.stat().st_size / 2**20:.1f} MiB)")
    print(f"Channels: {dict(Counter(raw.get_channel_types()))}")
    print(f"Markers: {dict(Counter(raw.annotations.description))}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.parse_args()
    mne.set_log_level("WARNING")
    save_verified(*prepare_fieldtrip())
