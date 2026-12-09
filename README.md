# EEG hands-on · Birkbeck

A short practical on a real EEG recording, in three parts: the oddball task
and the raw data, cleaning, and a first event-related potential.

**[Start here](Notebooks/00-start-here.ipynb)** for the lesson order and a guide to the files.

- `Quarto/` — the editable `.qmd` sources; rendered pages go to `Quarto/Reports/`.
- `Notebooks/` — the student `.ipynb` files, served by JupyterLite.
- `Data/` — the teaching recording.

Convert a changed source, then build and serve the browser edition:

```bash
quarto convert Quarto/01-introduction.qmd -o Notebooks/01-introduction.ipynb
python scripts/polish_notebook.py Notebooks/01-introduction.ipynb
python -m pip install -r requirements-lite.txt
python scripts/build_lite.py
python -m http.server 8000 --directory dist
```
