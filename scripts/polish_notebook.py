"""Turn Quarto-only markup into Markdown that Jupyter can display."""

import argparse
import json
from pathlib import Path
import re

import yaml


FRONT_MATTER = re.compile(r"\A---\n(.*?)\n---\n*", re.DOTALL)
CALLOUT = re.compile(
    r"^::: \{\.callout-(\w+)\}\n(.*?)^:::[ \t]*$", re.MULTILINE | re.DOTALL
)


def quote_callout(match):
    kind, body = match.groups()
    lines = body.strip().splitlines()
    heading = re.fullmatch(r"#{1,6} (.+)", lines[0]) if lines else None
    if heading:
        lines[0] = f"**{heading[1]}**"
    else:
        lines = [f"**{kind.title()}**", "", *lines]
    return "\n".join(f"> {line}" if line else ">" for line in lines)


def polish_cell(cell, first_cell):
    source = "".join(cell["source"])
    if cell["cell_type"] == "markdown":
        front_matter = FRONT_MATTER.match(source) if first_cell else None
        if front_matter:
            fields = yaml.safe_load(front_matter[1])
            heading = f"# {fields['title']}"
            if fields.get("subtitle"):
                heading += f"\n\n*{fields['subtitle']}*"
            source = f"{heading}\n\n{source[front_matter.end():]}"
        source = CALLOUT.sub(quote_callout, source)
    elif cell["cell_type"] == "code":
        source = re.sub(r"\A(?:#\|[^\n]*\n)+\n?", "", source)
    return source


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Check without writing")
    parser.add_argument("notebook", type=Path)
    args = parser.parse_args()
    notebook = json.loads(args.notebook.read_text(encoding="utf-8"))
    changed = False
    for index, cell in enumerate(notebook["cells"]):
        source = polish_cell(cell, first_cell=index == 0)
        if source != "".join(cell["source"]):
            cell["source"] = source.splitlines(keepends=True)
            changed = True
    if changed and args.check:
        parser.exit(1, f"{args.notebook}: run scripts/polish_notebook.py after quarto convert.\n")
    if changed:
        args.notebook.write_text(
            json.dumps(notebook, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
        )


if __name__ == "__main__":
    main()
