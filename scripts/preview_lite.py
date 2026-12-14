"""Preview the student site locally, keeping draft notebooks inside dist/."""

import argparse
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import json
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
from uuid import uuid4

from build_lite import NOTEBOOKS, ROOT, WELCOME_PAGE, browser_notebook, write_welcome_redirect


SITE = ROOT / "dist" / "preview"
FILES = SITE / "files"


def refresh(fresh):
    from jupyter_server.services.contents.filemanager import FileContentsManager
    from jupyterlite_core.addons.contents import DateTimeEncoder

    with TemporaryDirectory(dir=SITE.parent) as temp:
        for relative in NOTEBOOKS:
            lesson = ROOT / "Quarto" / relative.with_suffix(".qmd").name
            draft = Path(temp) / relative.name
            subprocess.run(["quarto", "convert", lesson, "-o", draft], check=True)
            subprocess.run([sys.executable, ROOT / "scripts/polish_notebook.py", draft], check=True)
        for relative in NOTEBOOKS:
            browser_notebook(Path(temp) / relative.name, FILES / relative)
    browser_notebook(ROOT / WELCOME_PAGE, FILES / WELCOME_PAGE)
    write_welcome_redirect(SITE)

    # JupyterLite reads the directory listings separately from the notebooks.
    manager = FileContentsManager(root_dir=str(FILES))
    for folder in ("", "Notebooks"):
        index = SITE / "api/contents" / folder / "all.json"
        index.write_text(json.dumps(manager.get(folder), cls=DateTimeEncoder), encoding="utf-8")

    if fresh:
        config = SITE / "lab/jupyter-lite.json"
        settings = json.loads(config.read_text(encoding="utf-8"))
        settings["jupyter-config-data"]["contentsStorageName"] = f"EEG-preview-{uuid4()}"
        config.write_text(json.dumps(settings, indent=1), encoding="utf-8")
    print("Drafts updated. Reload JupyterLite. Use refresh --fresh for a new browser workspace.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["preview", "rebuild", "refresh", "serve"])
    parser.add_argument("--fresh", action="store_true", help="Start with empty browser storage")
    args = parser.parse_args()
    built = (SITE / "index.html").is_file()
    if args.action == "rebuild" or (args.action == "preview" and not built):
        if SITE.exists():
            shutil.rmtree(SITE)
        subprocess.run([sys.executable, ROOT / "scripts/build_lite.py", "--output-dir", SITE],
                       check=True)
    elif not built:
        parser.error("Run pixi run preview first.")

    if args.action != "serve":
        refresh(args.fresh)
    if args.action in ("preview", "serve"):
        handler = partial(SimpleHTTPRequestHandler, directory=str(SITE))
        with ThreadingHTTPServer(("127.0.0.1", 8000), handler) as server:
            print("Open http://localhost:8000/ (Ctrl+C to stop)", flush=True)
            try:
                server.serve_forever()
            except KeyboardInterrupt:
                pass


if __name__ == "__main__":
    main()
