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
WELCOME_PAGE = "Welcome.md"
RECORDING = Path("Data/001_raw.fif")
AVERAGES = tuple(Path(f"Data/clean/{number:03d}-ave.fif") for number in range(1, 11))
PROJECT_ZIP = "eeg-practical.zip"
NOTEBOOKS = tuple(Path(f"Notebooks/{chapter}.ipynb") for chapter in CHAPTERS)
REPORTS = tuple(Path(f"Reports/{chapter}.html") for chapter in CHAPTERS)
REPORT_TITLES = (
    "Meet the recording", "Clean the recording", "Make your first ERP", "Make a grand average",
)


def package_practical(contents: Path) -> None:
    """Bundle the local notebooks, data, reports and their setup instructions."""
    project = Path("EEG-practical")
    images = sorted(path.relative_to(contents) for path in (contents / "_resources").rglob("*") if path.is_file())
    with ZipFile(contents / PROJECT_ZIP, "w", compression=ZIP_DEFLATED) as archive:
        for relative in (WELCOME_PAGE, RECORDING, *AVERAGES, *REPORTS, *images):
            archive.write(contents / relative, project / relative)
        # Use the original Python 3 kernelspec, not the browser's Pyodide kernelspec.
        for relative in (*NOTEBOOKS, "pixi.toml", "pixi.lock"):
            archive.write(ROOT / relative, project / relative)
        archive.write(ROOT / "Local-setup.md", project / "README.md")
        archive.write(ROOT / "Quarto/Data-notes.md", project / "Data-notes.md")


def write_landing_page(output: Path) -> None:
    links = "\n".join(
        f'<li><a href="./files/{path.as_posix()}">{title}</a></li>'
        for path, title in zip(REPORTS, REPORT_TITLES)
    )
    (output / "index.html").write_text(
        f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <script id="jupyter-config-data" type="application/json" data-jupyter-lite-root=".">{{}}</script>
  <title>EEG hands-on · Birkbeck</title>
  <style>
    body {{ color-scheme: light dark; font: 1.1rem/1.6 system-ui, sans-serif; max-width: 42rem; margin: 3rem auto; padding: 0 1.25rem; }}
    h1, h2 {{ line-height: 1.2; }}
  </style>
</head>
<body>
<main>
  <h1>EEG hands-on · Birkbeck</h1>
  <p>Follow a real EEG recording from the raw traces to an average response to a sound.</p>
  <h2><a href="./lab/index.html?path={WELCOME_PAGE}">Run in your browser</a></h2>
  <p>Use JupyterLite for class. The notebooks, data and Python packages are ready for you.</p>
  <h2>Read the HTML reports</h2>
  <p>See the worked code, plots and results. No installation needed.</p>
  <ol>{links}</ol>
  <h2><a href="./files/{PROJECT_ZIP}" download>Download the practical</a></h2>
  <p>The ZIP includes the same notebooks, the reports, and a README for Pixi and Positron.
     I won't be able to troubleshoot local installations during class, so please try this at home after the practical.</p>
</main>
</body>
</html>
""",
        encoding="utf-8",
    )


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
        shutil.copy2(source, notebooks / source.name)

    shutil.copy2(ROOT / WELCOME_PAGE, contents)
    # The published notebooks should start the browser kernel.
    for notebook in notebooks.glob("*.ipynb"):
        document = json.loads(notebook.read_text(encoding="utf-8"))
        document["metadata"]["kernelspec"] = {
            "display_name": "Python (Pyodide)",
            "language": "python",
            "name": "python",
        }
        notebook.write_text(json.dumps(document, ensure_ascii=False), encoding="utf-8")

    shutil.copytree(ROOT / "_resources", contents / "_resources")
    for relative in (RECORDING, *AVERAGES):
        staged = contents / relative
        staged.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(ROOT / relative, staged)
    (contents / "Reports").mkdir()
    for relative in REPORTS:
        shutil.copy2(ROOT / "Quarto" / relative, contents / relative)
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
            ],
            cwd=build_dir,
            check=True,
        )

    subprocess.run(
        [sys.executable, str(ROOT / "scripts/apply_lite_theme.py"), str(output)],
        cwd=ROOT,
        check=True,
    )
    write_landing_page(output)


if __name__ == "__main__":
    main()
