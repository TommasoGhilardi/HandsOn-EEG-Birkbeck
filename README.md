# EEG hands-on · Birkbeck

A short practical on a real EEG recording, in three notebooks: the oddball
task and the raw data, cleaning, and a first event-related potential.

The sources are `notebooks/*.qmd`. The student notebooks are the matching
`.ipynb` files, converted from them with `quarto convert` and
`scripts/polish_notebook.py`.

To build the browser edition and serve it locally:

```bash
python -m pip install -r requirements-lite.txt
python scripts/build_lite.py
python -m http.server 8000 --directory dist
```
