"""Give the built JupyterLite site the DevStart look.

Run after `jupyter lite build`:

    python scripts/apply_lite_theme.py dist

It appends the DevStart palettes and the shared file-icon styles to the two
built-in JupyterLab themes, adds the Outfit / Source Serif / JetBrains Mono
import once, and names the site. Re-running is safe: the appended block is
replaced, not duplicated.

The paths come from the JupyterLite 0.8 layout. If a future JupyterLite moves
them, the script stops with a clear message instead of publishing an unstyled
site.
"""

import json
import sys
from pathlib import Path

APP_NAME = "Birkbeck EEG"
DEFAULT_THEME = "JupyterLab Light"
MARKER = "/* devstart-lite-theme */"
FONT_IMPORT = (
    "@import url('https://fonts.googleapis.com/css2?"
    "family=Outfit:wght@300;400;500;600;700"
    "&family=Source+Serif+4:opsz,wght@8..60,400;8..60,600"
    "&family=JetBrains+Mono:wght@400;500&display=swap');\n"
)
THEMES = {
    "theme-light-extension": "theme/devstart-light.css",
    "theme-dark-extension": "theme/devstart-dark.css",
}


def fail(message: str) -> int:
    print(message, file=sys.stderr)
    return 1


def apply_theme(dist: Path, extension: str, source: Path) -> None:
    target = dist / "build" / "themes" / "@jupyterlab" / extension / "index.css"
    if not target.is_file():
        raise FileNotFoundError(f"theme CSS not found: {target}")
    base = target.read_text(encoding="utf-8")
    if MARKER in base:
        base = base[: base.index(MARKER)]
    if FONT_IMPORT.strip() not in base[:2000]:
        base = FONT_IMPORT + base
    palette = source.read_text(encoding="utf-8")
    file_icons = Path("theme/file-icons.css").read_text(encoding="utf-8")
    target.write_text(
        f"{base.rstrip()}\n\n{MARKER}\n{palette.rstrip()}\n\n{file_icons}",
        encoding="utf-8",
    )


def name_site(dist: Path) -> None:
    config_path = dist / "lab" / "jupyter-lite.json"
    if not config_path.is_file():
        raise FileNotFoundError(f"runtime config not found: {config_path}")
    config = json.loads(config_path.read_text(encoding="utf-8"))
    data = config.setdefault("jupyter-config-data", {})
    data["appName"] = APP_NAME
    overrides = data.setdefault("settingsOverrides", {})
    documents = overrides.setdefault("@jupyterlab/docmanager-extension:plugin", {})
    documents.setdefault("defaultViewers", {})["markdown"] = "Markdown Preview"
    overrides["@jupyterlab/apputils-extension:themes"] = {"theme": DEFAULT_THEME}
    config_path.write_text(json.dumps(config, indent=1) + "\n", encoding="utf-8")


def main() -> int:
    if len(sys.argv) != 2:
        return fail("usage: python scripts/apply_lite_theme.py <dist-dir>")
    dist = Path(sys.argv[1]).resolve()
    if not (dist / "lab" / "index.html").is_file():
        return fail(f"{dist} does not look like a built JupyterLite site")

    for extension, source in THEMES.items():
        try:
            apply_theme(dist, extension, Path(source))
        except FileNotFoundError as error:
            return fail(str(error))

    try:
        name_site(dist)
    except FileNotFoundError as error:
        return fail(str(error))

    print(f"Applied {APP_NAME} theme to {dist}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
