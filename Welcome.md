<a href="https://devstart.org/"><img src="_resources/devstart-logo.png" alt="DevStart" align="right" width="100"></a>

# Welcome to the EEG practical

This tutorial was developed for a practical EEG class at Birkbeck, University of London. You can follow it with a tutor or at your own pace. We'll use **MNE-Python**, a Python package for analysing EEG, to follow one participant's recording from the raw traces to their average response to a sound.

<img src="_resources/eeg-plus-fun.svg" alt="Three EEG traces plus MNE-Python plus JupyterLite equals fun.">

## Choose how to follow along

- **Run in your browser.** For class, use **JupyterLite**. The notebooks, data and Python packages are ready; there's nothing to install.
- **Read the worked lessons.** Open the HTML reports to see the code, plots and results without running anything. The practical's landing page links directly to all four.
- **Download and run locally.** Right-click **`eeg-practical.zip`** in the JupyterLite file sidebar and choose **Download**, or use the download on the landing page. It contains the same notebooks, the reports, and a `README.md` for Pixi and Positron. **Please try this at home after class:** I won't be able to troubleshoot individual installations during the practical.

**In the notebooks:** click inside a code cell and press **Shift + Enter** to run it. Work from the top, one cell at a time. The notebook's **kernel** remembers variables such as `raw` between cells; if you restart it, run the earlier cells again.

Some of MNE's interactive tools behave differently in a browser. If dragging across the traces to mark a movement doesn't work, the cleaning lesson includes worked selections you can use.

## Where is everything?

In JupyterLite, click the folder icon on the left to find the notebooks and data:

```text
Welcome.md                     ← you are here
Notebooks/
├── 01-introduction.ipynb      meet the recording
├── 02-cleaning.ipynb          clean it and save a copy
├── 03-erp.ipynb               make your first ERP
└── 04-grand-average.ipynb     optional: average across ten people
Reports/                       worked lessons as HTML
Data/
├── 001_raw.fif                the recording you'll work on
└── clean/                     ten prepared ERP pairs for Notebook 4
_resources/                   pictures used in the lessons
```

When a notebook uses `../Data/`, it means “go up one folder from `Notebooks/`, then look in `Data/`.”

## What was the participant doing?

*Beep, beep, beep… hang on, was that one higher?* That's the idea behind an **auditory oddball task**. One sound is so frequent that it becomes familiar. Every so often, a different sound interrupts it.

In our experiment, the frequent tone was the **standard** (500 Hz). Every so often came a higher-pitched **deviant** (1,000 Hz). The participant was asked to press a button for the deviant. The study also played occasional bursts of white noise; we'll focus on the two tones.

![Example sequence of thirteen tones. Circles are standards; diamonds at positions six and eleven are deviants.](_resources/tone-sequence.png)

The axis counts beeps, not seconds. In Notebook 1 you'll see when the tones actually happened.

## What are we trying to find out?

**Does this person's EEG look different after a rare, higher tone than after a frequent, lower one?** The scalp electrodes record tiny fluctuations in voltage, even between beeps. We can't point to one wiggle after one sound and confidently say, “There's the response.”

Instead, we'll cut out a short piece of EEG around each beep and line up the pieces so that zero is the instant the sound began. Averaging those pieces separately for each tone gives us two **event-related potentials (ERPs)**: voltage over time, aligned to an event. A response that happens at a similar delay across trials is easier to see in the average.

## Follow along in class

Open the notebooks in order. Click a code cell and press **Shift + Enter**. Give Python a moment to wake up, then work from the top, one cell at a time.

1. **[Meet the recording](Notebooks/01-introduction.ipynb).** Scroll through the EEG, find a tone marker and see how MNE keeps the signals, electrode names and timing together.
2. **[Clean the recording](Notebooks/02-cleaning.ipynb).** See what an unreliable electrode, a blink and a movement look like. Decide whether the problem is a whole channel or just a brief stretch of EEG. Run the save cell near the end.
3. **[Make your first ERP](Notebooks/03-erp.ipynb).** Stay on the same site in the same browser so you can reopen the cleaned file. Average the usable trials for each tone at each electrode, then compare the two responses.
4. **[Make a grand average](Notebooks/04-grand-average.ipynb)** (optional). Take the two ERPs you made and compare them with nine prepared participants from the same study.

This is a first look at EEG analysis. A full study would involve more checks, more participants and statistical analysis. Here, the aim is to understand how one person's recording became those two curves.

Each notebook has its own **kernel**: the Python session that remembers names like `raw`. If you restart it, run that notebook's cells again from the top. To keep your work outside the browser, save the notebook, then right-click it in the file sidebar and choose **Download**. You can download the cleaned recording the same way.

