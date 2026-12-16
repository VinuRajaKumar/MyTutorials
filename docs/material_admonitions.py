"""Extra admonition directives, matching the types in Material for MkDocs.

reStructuredText / docutils already provides note, tip, warning, danger and a
few more. This adds the rest of Material's set so they read the same way:

    .. info::
       Text of the box.

    .. success:: A custom title
       Text of the box.

Markdown (MyST) pages use the same names:

    ```{question}
    Text of the box.
    ```

Colours and icons are in _static/css/admonitions.css.
"""

from docutils import nodes
from docutils.parsers.rst import directives
from docutils.parsers.rst.directives.admonitions import BaseAdmonition

# directive name -> default title
TYPES = {
    "abstract": "Abstract",
    "info": "Info",
    "success": "Success",
    "question": "Question",
    "failure": "Failure",
    "bug": "Bug",
    "example": "Example",
    "quote": "Quote",
}


def _directive(kind, title):
    class MaterialAdmonition(BaseAdmonition):
        required_arguments = 0
        optional_arguments = 1
        final_argument_whitespace = True
        node_class = nodes.admonition
        option_spec = {
            "class": directives.class_option,
            "name": directives.unchanged,
        }

        def run(self):
            if not self.arguments:
                self.arguments = [title]
            self.options["class"] = [kind] + list(self.options.get("class", []))
            return super().run()

    MaterialAdmonition.__name__ = f"{kind.capitalize()}Admonition"
    return MaterialAdmonition


def setup(app):
    for kind, title in TYPES.items():
        app.add_directive(kind, _directive(kind, title))
    return {"version": "1.0", "parallel_read_safe": True, "parallel_write_safe": True}
