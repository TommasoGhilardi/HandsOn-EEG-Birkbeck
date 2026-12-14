# Run the EEG practical in Positron

This folder is the whole local project. It has the Quarto lessons, the recording, the prepared participant averages, and the Pixi environment files. You don't need the browser notebooks or the rest of the repository.

```text
Quarto/
├── 01-introduction.qmd … 04-grand-average.qmd
├── _quarto.yaml
├── pixi.toml and pixi.lock
├── _resources/           lesson images
└── Data/
    ├── 001_raw.fif       the recording you'll work on
    └── clean/            001-ave.fif through 010-ave.fif
```

## Set up once

1. Install [Positron](https://positron.posit.co/) and [Pixi](https://pixi.sh/latest/installation/).
2. In Positron, choose **File → Open Folder** and select the repository's `Quarto/` folder containing `pixi.toml`. Open **Terminal → New Terminal** and run:

   ```sh
   pixi install --locked
   ```

   Pixi installs the project's versions of Python, MNE and Quarto. If Positron was open while you installed Pixi and the terminal can't find it, restart Positron.

3. In Positron, select the Python interpreter Pixi installed. From the project folder, it is `.pixi/envs/default/python.exe` on Windows or `.pixi/envs/default/bin/python` on macOS and Linux.

## Work through the lessons

Open `01-introduction.qmd` and use the **Run Cell** triangle above each Python block. Read a bit, run a bit, and look at the result before moving on. Run the blocks in order and keep the working directory at the project root, beside `Data/`. You can change an argument and rerun just that block—for example, try shortening the first trace plot from 17 seconds to 5.

- In **lesson 2**, the save block replaces `Data/clean/001_clean_raw.fif` with your cleaned recording. If you start with lesson 3, you'll use the supplied recording instead.
- In **lesson 3**, run the save block to replace the supplied `Data/clean/001-ave.fif` with your own two averages for participant 001.
- In **lesson 4**, read the ten `-ave.fif` files in `Data/clean/`. If you skipped the save block in lesson 3, you'll use the supplied pair for participant 001 instead.

See [Data notes](Data-notes.md) for the recording source and how the prepared averages were made.
