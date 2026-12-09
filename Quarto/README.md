# Render the EEG reports with Pixi

To read the practical, open the HTML files in `Reports/` in your browser. No installation is needed.

## Set up the environment

1. [Install Pixi](https://pixi.sh/latest/installation/) and open a new terminal.
2. Download or clone this repository, or copy `Quarto/` and `Data/` into the same parent folder. The source files read the teaching recording at `../Data/local/auditory_oddball_64_raw.fif` from `Quarto/`.
3. From the parent folder, run:

   ```sh
   cd Quarto
   pixi install --locked
   pixi run --locked render
   ```

Pixi installs Quarto, Python and the libraries from `pixi.lock`; you don't need a separate Quarto or Python installation. The lock covers Windows (x64), macOS (Intel and Apple Silicon), and Linux (x64 and ARM64).

The render rebuilds all three HTML files in `Reports/`. The cleaning lesson uses the worked movement intervals and writes the cleaned recording into `Data/local/` for the ERP lesson. Run `pixi run --locked render` again after editing a `.qmd`.
