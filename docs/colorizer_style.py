"""Pygments styles modelled on the "Colorizer" theme for the Zed editor.

``Colorizer``       Dark. Colours are taken directly from Colorizer's
                    ``syntax`` block (theme "Colorizer" by Md Tamim Hasan).
``ColorizerLight``  Light. Colorizer ships no light variant, so these colours
                    keep each token's hue but are darkened until they stay
                    readable (about 4.5:1 contrast) on a light background.

Both are referenced from conf.py:

    pygments_style      = "colorizer_style.ColorizerLight"
    pygments_dark_style = "colorizer_style.Colorizer"

To keep dark code blocks in light mode as well, point both at "Colorizer".
"""

from pygments.style import Style
from pygments.token import (
    Comment,
    Error,
    Generic,
    Keyword,
    Name,
    Number,
    Operator,
    Punctuation,
    String,
    Text,
    Token,
    Whitespace,
)

# Zed syntax key -> hex. Names follow the keys in colorizer.json.
DARK = {
    "fg": "#f7f7f8",  # primary / preproc
    "keyword": "#c74ded",
    "function": "#FFE66D",
    "type": "#08e7c5",
    "variable": "#00e8c6",
    "string": "#96E072",
    "string_special": "#f29c14",
    "regex": "#7cb7ff",
    "escape": "#afabb1",
    "number": "#ae81ff",
    "constant": "#ff79c6",  # constant / variable.special / tag-ish pink
    "boolean": "#ee5d43",  # boolean and operator
    "comment": "#86878b",
    "doc": "#afabb1",
    "punctuation": "#d8d5db",
    "attribute": "#10a793",  # attribute / tag / label / constructor
    "property": "#f39c12",
    "preproc": "#f7f7f8",
    "inserted": "#74c991",
    "deleted": "#ff5555",
    "prompt": "#7f848e",
    "output": "#acb0be",
}

# Same hues, darker, for a light page. Checked against #f5f6f8.
LIGHT = {
    "fg": "#1f2328",
    "keyword": "#a31fc7",
    "function": "#946200",
    "type": "#00695c",
    "variable": "#007a6a",
    "string": "#2a7d1c",
    "string_special": "#a85400",
    "regex": "#1558b0",
    "escape": "#6c707a",
    "number": "#6f42c1",
    "constant": "#c2185b",
    "boolean": "#c7341c",
    "comment": "#6a6f78",
    "doc": "#6c707a",
    "punctuation": "#4a4f58",
    "attribute": "#0b7a6b",
    "property": "#a85400",
    "preproc": "#1f2328",
    "inserted": "#1a7f37",
    "deleted": "#cf222e",
    "prompt": "#6a6f78",
    "output": "#4a4f58",
}


def _styles(c):
    return {
        Token: c["fg"],
        Text: c["fg"],
        Whitespace: "",
        Error: c["boolean"],
        # Comments
        Comment: c["comment"],
        Comment.Hashbang: c["doc"],
        Comment.Special: c["doc"],
        Comment.Preproc: c["preproc"],
        Comment.PreprocFile: c["string"],
        # Keywords
        Keyword: c["keyword"],
        Keyword.Constant: c["boolean"],
        Keyword.Type: c["type"],
        Operator: c["boolean"],
        Operator.Word: c["keyword"],
        Punctuation: c["punctuation"],
        # Names
        Name: c["variable"],
        Name.Attribute: c["attribute"],
        Name.Builtin: c["function"],
        Name.Builtin.Pseudo: c["constant"],
        Name.Class: c["type"],
        Name.Constant: c["constant"],
        Name.Decorator: c["attribute"],
        Name.Entity: c["constant"],
        Name.Exception: c["type"],
        Name.Function: c["function"],
        Name.Label: c["attribute"],
        Name.Namespace: c["type"],
        Name.Other: c["variable"],
        Name.Property: c["property"],
        Name.Tag: c["attribute"],
        Name.Variable: c["variable"],
        Name.Variable.Magic: c["constant"],
        # Literals
        String: c["string"],
        String.Affix: c["keyword"],
        String.Doc: c["doc"],
        String.Escape: c["escape"],
        String.Interpol: c["string_special"],
        String.Regex: c["regex"],
        String.Symbol: c["string_special"],
        Number: c["number"],
        # Generic (console output, diffs, rst headings)
        Generic.Deleted: c["deleted"],
        Generic.Inserted: c["inserted"],
        Generic.Error: c["boolean"],
        Generic.Traceback: c["boolean"],
        Generic.Heading: "bold " + c["fg"],
        Generic.Subheading: "bold " + c["fg"],
        Generic.Prompt: c["prompt"],
        Generic.Output: c["output"],
        Generic.Emph: "italic",
        Generic.Strong: "bold",
    }


class Colorizer(Style):
    name = "colorizer"
    background_color = "#1e1e1e"  # Colorizer "editor.background"
    highlight_color = "#2f3037"
    line_number_color = "#686869"  # "editor.line_number"
    line_number_background_color = "#1e1e1e"
    line_number_special_color = "#b4b4b4"  # "editor.active_line_number"
    line_number_special_background_color = "#1e1e1e"
    styles = _styles(DARK)


class ColorizerLight(Style):
    name = "colorizer-light"
    background_color = "#f5f6f8"
    highlight_color = "#fdf0c0"
    line_number_color = "#8a8f98"
    line_number_background_color = "#f5f6f8"
    line_number_special_color = "#4a4f58"
    line_number_special_background_color = "#f5f6f8"
    styles = _styles(LIGHT)
