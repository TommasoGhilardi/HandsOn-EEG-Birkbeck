"""Stage the lesson notebooks and build a JupyterLite site.

Run from anywhere: paths are resolved from the repository root.

    python scripts/build_lite.py --output-dir dist

The student notebooks are the committed ``.ipynb`` files in ``Notebooks/``.
Convert a changed ``Quarto/*.qmd`` first with ``quarto convert`` and
``scripts/polish_notebook.py``.
"""

import argparse
import json
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
from zipfile import ZIP_DEFLATED, ZipFile


ROOT = Path(__file__).resolve().parent.parent
CHAPTERS = ("01-introduction", "02-cleaning", "03-erp", "04-grand-average")
WELCOME_PAGE = "Welcome.ipynb"
RECORDING = Path("Data/001_raw.fif")
AVERAGES = tuple(Path(f"Data/clean/{number:03d}-ave.fif") for number in range(1, 11))
DATA_FILES = (RECORDING, Path("Data/clean/001_clean_raw.fif"), *AVERAGES)
PROJECT_ZIP = "eeg-practical.zip"
NOTEBOOKS = tuple(Path(f"Notebooks/{chapter}.ipynb") for chapter in CHAPTERS)
REPORTS = tuple(Path(f"Reports/{chapter}.html") for chapter in CHAPTERS)

SETUP_README = """\
# Run the EEG notebooks on your computer

**In class, use the [online practical](https://tommasoghilardi.github.io/HandsOn-EEG-Birkbeck/).**
No installation is needed. To work on your computer after class, unzip the
entire download and keep the folders together.

## Just want to read?

Open `Reports/01-introduction.html` in your browser. The four HTML reports
show the worked code, plots and results.

## Run the notebooks in Positron

1. Install [Positron](https://positron.posit.co/) to open and run notebooks,
   and [Pixi](https://pixi.sh/latest/installation/) to install Python and the
   required packages. You don't need to install Python or MNE separately.
2. In Positron, choose **File → Open Folder** and select the `EEG-practical/`
   folder containing `pixi.toml`.
3. Choose **Terminal → New Terminal** and run:

   ```sh
   pixi install --locked
   ```

   Wait for Pixi to finish installing the packages.
4. Open `Notebooks/01-introduction.ipynb`. In the notebook's kernel picker,
   select Pixi's Python.
5. Run the cells in order with **Shift + Enter**. For separate plot windows,
   follow the Qt instructions below when you reach the JupyterLite setup cell.

## Open plots in separate windows (optional)

Pixi installs PySide6 and MNE's Qt browser. In each local notebook, run
the imports first. Then run these lines in a new code cell **instead of**
the JupyterLite setup cell:

```python
%matplotlib qt
mne.viz.set_browser_backend("qt")
```

When you run `raw.plot()`, look for a separate window where you can scroll
through the recording. To go back to plots inside the notebook, restart the
kernel, run the imports and use the JupyterLite setup cell.

## Troubleshooting

- **Terminal can't find `pixi`?** Restart Positron and open a new terminal.
- **Pixi's Python isn't listed?** Browse to `.pixi/envs/default/python.exe`
  on Windows or `.pixi/envs/default/bin/python` on macOS and Linux.
- **File not found?** Run `%pwd` in a notebook cell. If the path doesn't end
  in `Notebooks`, use `%cd` followed by the full path to that folder, then
  try again.
"""


def package_practical(contents: Path) -> None:
    """Bundle the local notebooks, data, reports and their setup instructions."""
    project = Path("EEG-practical")
    images = sorted(path.relative_to(contents) for path in (contents / "_resources").rglob("*") if path.is_file())
    with ZipFile(contents / PROJECT_ZIP, "w", compression=ZIP_DEFLATED) as archive:
        for relative in (*DATA_FILES, *REPORTS, *images):
            archive.write(contents / relative, project / relative)
        # Use the original Python 3 kernelspec, not the browser's Pyodide kernelspec.
        for relative in (*NOTEBOOKS, "pixi.toml", "pixi.lock"):
            archive.write(ROOT / relative, project / relative)
        archive.writestr((project / "README.md").as_posix(), SETUP_README)


def write_welcome_redirect(output: Path) -> None:
    # Keep the project prefix when hosted on GitHub Pages.
    welcome = f"./lab/index.html?path={WELCOME_PAGE}"
    (output / "index.html").write_text(
        f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <!-- JupyterLite also reads the root document to resolve its configuration. -->
  <script id="jupyter-config-data" type="application/json" data-jupyter-lite-root=".">{{}}</script>
  <meta http-equiv="refresh" content="0; url={welcome}">
  <title>EEG hands-on · Birkbeck</title>
</head>
<body>
  <a href="{welcome}">Open the EEG practical</a>
</body>
</html>
""",
        encoding="utf-8",
    )


def browser_notebook(source: Path, target: Path) -> None:
    document = json.loads(source.read_text(encoding="utf-8"))
    document["metadata"]["kernelspec"] = {
        "display_name": "Python (Pyodide)",
        "language": "python",
        "name": "python",
    }
    target.write_text(json.dumps(document, ensure_ascii=False), encoding="utf-8")


def stage_contents(contents: Path) -> None:
    """Stage the notebooks, data, reports and local download for JupyterLite."""
    notebooks = contents / "Notebooks"
    notebooks.mkdir(parents=True)
    for chapter in CHAPTERS:
        source = ROOT / "Notebooks" / f"{chapter}.ipynb"
        quarto_source = ROOT / "Quarto" / f"{chapter}.qmd"
        if quarto_source.stat().st_mtime > source.stat().st_mtime:
            print(
                f"warning: {source.name} is older than {quarto_source.name}; "
                "run quarto convert and scripts/polish_notebook.py",
                file=sys.stderr,
            )
        browser_notebook(source, notebooks / source.name)

    browser_notebook(ROOT / WELCOME_PAGE, contents / WELCOME_PAGE)

    shutil.copytree(ROOT / "_resources", contents / "_resources")
    for relative in DATA_FILES:
        staged = contents / relative
        staged.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(ROOT / relative, staged)
    (contents / "Reports").mkdir()
    for relative in REPORTS:
        shutil.copy2(ROOT / relative, contents / relative)
    package_practical(contents)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, default=ROOT / "dist")
    output = parser.parse_args().output_dir.resolve()
    output.parent.mkdir(parents=True, exist_ok=True)

    with TemporaryDirectory(prefix="eeg-lite-", dir=output.parent) as temp:
        build_dir = Path(temp)
        contents = build_dir / "contents"
        stage_contents(contents)
        # Keep the browser packages locked and prefetched, as in CI.
        subprocess.run(
            [
                sys.executable, "-m", "jupyterlite_core", "build",
                "--contents", str(contents), "--output-dir", str(output),
                "--pyodide-lock",
                "--pyodide-lock-specs", "mne==1.13.2",
                "--pyodide-lock-specs", "ipympl==0.9.8",
                "--pyodide-lock-prefetch", "mne",
                "--pyodide-lock-prefetch", "ipympl",
                "--pyodide-lock-prefetch", "scikit-learn",
                "--pyodide-lock-prefetch", "statsmodels",
            ],
            cwd=build_dir,
            check=True,
        )

    subprocess.run(
        [sys.executable, str(ROOT / "scripts/apply_lite_theme.py"), str(output)],
        cwd=ROOT,
        check=True,
    )
    write_welcome_redirect(output)


if __name__ == "__main__":
    main()
