# Run the EEG notebooks on your computer

**For class, please use JupyterLite.** I won't be able to troubleshoot individual installations during the practical. Try the local setup at home after class.

The download contains the same four `.ipynb` notebooks as the browser practical. It also includes the recording, the prepared participant averages and the finished HTML reports. You don't need Quarto.

## Just want to read?

Open `Reports/01-introduction.html` in your browser. The four HTML reports show the worked code, plots and results. No installation is needed.

## Run the notebooks in Positron

1. Install [Positron](https://positron.posit.co/) and [Pixi](https://pixi.sh/latest/installation/).
2. Unzip the download. In Positron, choose **File → Open Folder** and select the `EEG-practical/` folder containing `pixi.toml`. Open **Terminal → New Terminal** and run:

   ```sh
   pixi install --locked
   ```

   Pixi sets up Python and MNE for you. If the terminal can't find Pixi after installation, restart Positron.

3. Open `Notebooks/01-introduction.ipynb`. In the notebook's kernel picker, select Pixi's Python. If it isn't listed, browse to `.pixi/envs/default/python.exe` on Windows or `.pixi/envs/default/bin/python` on macOS and Linux.
4. Run cells in order with **Shift + Enter**. If Python can't find `../Data/001_raw.fif`, check that the notebook kernel's working directory is `Notebooks/`. If needed, use `%cd` in a notebook cell with the full path to that folder, then rerun the load cell.

Keep `Notebooks/` and `Data/` beside each other. You can start Notebook 3 with the supplied `Data/clean/001_clean_raw.fif`. Notebook 2's save cell replaces it with your cleaned recording. Notebook 3's save cell replaces the supplied `Data/clean/001-ave.fif` with your averages for Notebook 4.
