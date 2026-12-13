# Configuration file for the Sphinx documentation builder.
# ASCICat documentation — https://github.com/NabKh/ASCICat_docs
from __future__ import annotations

# -- Project information -----------------------------------------------------
project = "ASCICat"
copyright = "2026, Nabil Khossossi"
author = "Nabil Khossossi"
release = "1.0.0"
version = "1.0.0"

# -- General configuration ---------------------------------------------------
extensions = [
    "myst_parser",            # Markdown (MyST) source
    "sphinx.ext.autodoc",     # API docs from docstrings
    "sphinx.ext.autosummary", # condensed summary tables
    "sphinx.ext.napoleon",    # NumPy / Google docstring styles
    "sphinx.ext.viewcode",    # [source] links
    "sphinx.ext.intersphinx", # cross-links to numpy/pandas docs
    "sphinx.ext.mathjax",     # LaTeX math
    "sphinx_design",          # grids, cards, tabs
    "sphinx_copybutton",      # copy button on code blocks
    "sphinx_rtd_theme",       # Read the Docs theme (same as MADAS)
]

# MyST extensions: $...$ math, ::: fences, deflists, etc.
myst_enable_extensions = [
    "dollarmath",
    "amsmath",
    "colon_fence",
    "deflist",
    "tasklist",
    "attrs_inline",
    "substitution",
]
myst_heading_anchors = 3

# The landing page uses a centered HTML <h1>, so MyST's "starts at H2" notice
# is expected and intentional — silence just that one.
suppress_warnings = ["myst.header"]

source_suffix = {".md": "markdown", ".rst": "restructuredtext"}
master_doc = "index"
exclude_patterns = ["_build", "Thumbs.db", ".DS_Store", "README.md"]

# -- Autodoc -----------------------------------------------------------------
autodoc_default_options = {
    "members": True,
    "undoc-members": False,
    "show-inheritance": True,
    "member-order": "bysource",
}
autodoc_typehints = "description"
autodoc_class_signature = "separated"
# Allow the build to succeed even if ascicat isn't installed (RTD installs it).
autodoc_mock_imports = ["pandas", "numpy", "scipy", "matplotlib", "yaml", "plotly"]

# Summary tables are written by hand (no stub generation needed).
autosummary_generate = False

# -- Napoleon (docstring parsing) --------------------------------------------
napoleon_numpy_docstring = True
napoleon_google_docstring = False
napoleon_use_param = True
napoleon_use_rtype = True
napoleon_use_ivar = True
napoleon_preprocess_types = True
# Link the external types our NumPy docstrings name by their short form so they
# resolve against the intersphinx inventories below instead of dangling.
napoleon_type_aliases = {
    "np.ndarray": ":class:`numpy.ndarray`",
    "ndarray": ":class:`numpy.ndarray`",
    "array-like": ":term:`array_like`",
    "DataFrame": ":class:`pandas.DataFrame`",
    "pd.DataFrame": ":class:`pandas.DataFrame`",
    "Series": ":class:`pandas.Series`",
}
# ASCICat docstrings carry a non-standard "Used for" section — register it so
# napoleon renders it as a titled block instead of mangling it into a field list.
napoleon_custom_sections = [("Used for", "notes")]

# NumPy-style docstrings put descriptive text in the *type* slot — array shapes
# (``shape (n, d)``), ``optional``, and literal choice-sets (``{'<', '<='}``).
# In nitpicky (-n) builds Sphinx tries to resolve each token as a class and
# warns. These aren't real cross-references, so silence just this descriptive
# vocabulary (and the few package symbols documented under their qualified name).
nitpick_ignore_regex = [
    (r"py:class", r"^(optional|array_?like|shape|dtype.*|n|d|label|iterable|"
                  r"n_rows|n_columns|n_objectives|w_[ASC]).*$"),
    (r"py:class", r"^[({'].*"),     # tuple / choice-set fragments: "(float", "{'>='", "'<'"
    (r"py:class", r".*[)}']$"),     # closing fragments: "float)", "'gaussian'}", "w_C))"
    (r"py:class", r".*[\[\]|].*"),  # typing generics/unions: "str | None", "Mapping[str", "float]"
    (r"py:(class|meth|data)",
        r"^(ascicat\..*|ASCICalculator.*|ReactionConfig.*|SensitivityAnalyzer|"
        r"BatchConfig|JobResult|BatchJob|PILLAR_NAMES|DG_FORMATION_H2O_GAS_EV|"
        r"DEFAULT_WEIGHT_SCENARIOS)$"),
]

intersphinx_mapping = {
    "python": ("https://docs.python.org/3", None),
    "numpy": ("https://numpy.org/doc/stable/", None),
    "pandas": ("https://pandas.pydata.org/docs/", None),
}

# MathJax: load the mhchem extension so $\ce{...}$ typesets chemical equations.
mathjax3_config = {
    "loader": {"load": ["[tex]/mhchem"]},
    "tex": {"packages": {"[+]": ["mhchem"]}},
}

# -- HTML output (sphinx_rtd_theme: same theme as MADAS docs) -----------------
html_theme = "sphinx_rtd_theme"
html_title = "ASCICat"
# No sidebar logo — the logo is shown on the landing page body instead.
html_favicon = "_static/logo.png"
html_static_path = ["_static"]
html_css_files = ["custom.css"]
# No "View page source" / raw source copy on a published site.
html_show_sourcelink = False
html_copy_source = False

html_theme_options = {
    "logo_only": False,
    "collapse_navigation": False,
    "navigation_depth": 3,
    "sticky_navigation": True,
    "titles_only": False,
    # Sidebar header colour (RTD default is #2980B9; indigo to match ASCICat)
    "style_nav_header_background": "#3949ab",
}

# PDF build: XeLaTeX handles the Greek letters and math symbols written in the text.
latex_engine = "xelatex"
