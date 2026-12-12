# ASCICat documentation

Documentation source for **[ASCICat](https://github.com/NabKh/ASCICat)** —
Activity · Stability · Cost Integrated Catalyst discovery.

The rendered documentation is to be published at **https://ascicat.readthedocs.io**
(Read the Docs project not yet set up).

This repository contains *only* the documentation. The software lives in the
main package repository: <https://github.com/NabKh/ASCICat>.

## Build locally

```bash
pip install -r requirements.txt   # installs ascicat from GitHub (master)
make html          # output in _build/html/
make serve         # build and serve at http://localhost:8000
```

To document a local clone of the package instead, install it in editable mode
(`pip install -e /path/to/ASCICat`) before `make html`. The code examples
assume the root of the package repository as the working directory.

## Stack

- [Sphinx](https://www.sphinx-doc.org/) with the [Read the Docs](https://github.com/readthedocs/sphinx_rtd_theme) theme
- [MyST-Parser](https://myst-parser.readthedocs.io/) — Markdown source
- [sphinx-design](https://sphinx-design.readthedocs.io/) — cards and grids
- API reference auto-generated from `ascicat` docstrings via `sphinx.ext.autodoc`

## Hosting

Builds run on [Read the Docs](https://readthedocs.org/) per `.readthedocs.yaml`.
Point a new RTD project at this repository to publish at
`https://ascicat.readthedocs.io`.
