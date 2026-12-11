# EEG hands-on · Birkbeck

A short practical on real EEG: meet an oddball recording, clean it, make a
first event-related potential, and optionally make a grand average across ten people.

**[Welcome](Welcome.md)** introduces the oddball task, the files and how to follow the practical.

- [Local setup](Local-setup.md) — run the same notebooks in Positron with Pixi after class.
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

The site landing page links to JupyterLite, the rendered reports, and the notebook ZIP. The ZIP includes the reports, data and Pixi environment; it does not require Quarto.
