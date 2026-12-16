# Configuration file for the Sphinx documentation builder.
# Full option list: https://www.sphinx-doc.org/en/master/usage/configuration.html

import os
import sys
from datetime import date

# colorizer_style.py lives next to this file; Sphinx imports it by name below.
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from themes import DEFAULT_THEME, PALETTES, furo_vars  # noqa: E402

# -- Project information -----------------------------------------------------

project = "My Tutorials"
author = "Vinu Raja Kumar C"
copyright = f"2020-{date.today().year}, {author}"
release = "1.0.1"

# -- General configuration ---------------------------------------------------

# reStructuredText (.rst) and Markdown (.md, via MyST) pages can be mixed freely.
source_suffix = {
    ".rst": "restructuredtext",
    ".md": "markdown",
}
master_doc = "index"

extensions = [
    "myst_parser",
    "sphinx_copybutton",
    "material_admonitions",  # info, success, question, ... (see material_admonitions.py)
]

# MyST (Markdown) options
myst_enable_extensions = [
    "colon_fence",  # ::: fences for admonitions and other directives
    "deflist",      # definition lists
    "tasklist",     # - [ ] checkboxes
]
myst_heading_anchors = 3  # link to #headings from any Markdown page

templates_path = ["_templates"]
exclude_patterns = ["_build", "Thumbs.db", ".DS_Store"]

# -- Code blocks -------------------------------------------------------------
# Colorizer (Zed editor) palette. Furo switches between these two with the
# light/dark toggle. See colorizer_style.py for the colour tables.

pygments_style = "colorizer_style.ColorizerLight"
pygments_dark_style = "colorizer_style.Colorizer"

# Copy button: skip "$ " and ">>> " prompts so pasted commands run as-is.
copybutton_prompt_text = r"\$ |>>> |\.\.\. |C:\\.*> "
copybutton_prompt_is_regexp = True
copybutton_only_copy_prompt_lines = True
copybutton_remove_prompts = True

# -- HTML output -------------------------------------------------------------

html_theme = "furo"
html_title = "My Tutorials"
html_static_path = ["_static"]

# IBM Plex is what Zed's own UI and editor fonts are based on. If the fonts
# cannot load (offline), the fallback stacks below take over.
FONTS = (
    "https://fonts.googleapis.com/css2"
    "?family=IBM+Plex+Mono:ital,wght@0,400;0,500;0,600;1,400"
    "&family=IBM+Plex+Sans:ital,wght@0,400;0,500;0,600;1,400"
    "&display=swap"
)

html_css_files = [FONTS]

# Your existing key.css keeps working if it is still in _static/css/.
if os.path.exists(os.path.join(HERE, "_static", "css", "key.css")):
    html_css_files.append("css/key.css")

html_css_files.append("css/custom.css")
html_css_files.append("css/admonitions.css")

_fonts = {
    "font-stack": '"IBM Plex Sans", system-ui, -apple-system, "Segoe UI", Roboto, sans-serif',
    "font-stack--headings": '"IBM Plex Sans", system-ui, -apple-system, "Segoe UI", Roboto, sans-serif',
    "font-stack--monospace": '"IBM Plex Mono", ui-monospace, "Cascadia Code", Consolas, Menlo, monospace',
}

# Site colours live in themes.py. Code blocks are always Colorizer.
_palette = PALETTES[DEFAULT_THEME]

html_theme_options = {
    "navigation_with_keys": True,
    "light_css_variables": furo_vars(_palette["light"], _fonts),
    "dark_css_variables": furo_vars(_palette["dark"], _fonts),
}
