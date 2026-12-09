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


ROOT = Path(__file__).resolve().parent.parent
CHAPTERS = ("01-introduction", "02-cleaning", "03-erp")
WELCOME_NOTEBOOK = "00-start-here.ipynb"
RECORDING = Path("Data/local/auditory_oddball_64_raw.fif")


def stage_contents(contents: Path) -> None:
    """Copy the notebooks and the recording into a JupyterLite contents folder."""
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

    shutil.copy2(ROOT / "Notebooks/00-lite-check.ipynb", notebooks)
    shutil.copy2(ROOT / "Notebooks" / WELCOME_NOTEBOOK, notebooks)
    # The published notebooks should start the browser kernel.
    for notebook in notebooks.glob("*.ipynb"):
        document = json.loads(notebook.read_text(encoding="utf-8"))
        document["metadata"]["kernelspec"] = {
            "display_name": "Python (Pyodide)",
            "language": "python",
            "name": "python",
        }
        notebook.write_text(json.dumps(document, ensure_ascii=False), encoding="utf-8")

    data = contents / "Data"
    (data / "local").mkdir(parents=True)
    shutil.copy2(ROOT / "Data/README.md", data)
    shutil.copy2(ROOT / RECORDING, data / "local")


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
    welcome_url = f"./lab/index.html?path=Notebooks/{WELCOME_NOTEBOOK}"
    (output / "index.html").write_text(
        '<!doctype html>\n<html lang="en">\n<head>\n<meta charset="utf-8">\n'
        '<script id="jupyter-config-data" type="application/json" data-jupyter-lite-root=".">{}</script>\n'
        f'<title>Birkbeck EEG</title>\n<meta http-equiv="refresh" content="0; url={welcome_url}">\n'
        f'</head>\n<body><a href="{welcome_url}">Start the Birkbeck EEG practical</a></body>\n</html>\n',
        encoding="utf-8",
    )


if __name__ == "__main__":
    main()
