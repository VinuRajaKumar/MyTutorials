"""Site colours (light: "Slate" blue-grey; dark: "Graphite" neutral grey). Code blocks are NOT
affected: they always use the Colorizer styles in colorizer_style.py.

Keys per mode
    bg      page background
    side    sidebar, tiles, admonitions
    hover   hover and current-item background
    border  hairlines
    fg      body text
    fg2     secondary text (sidebar links, ledes)
    muted   captions, line numbers
    accent  links and the single highlight colour
    inline  inline-code background
"""

DEFAULT_THEME = "slate"

PALETTES = {
    "slate": {
        "label": "Slate",
        "light": dict(bg="#f9fafb", side="#f1f4f8", hover="#e7ecf2", border="#dfe5ec",
                      fg="#334155", fg2="#526173", muted="#5d6d81", accent="#3a6ca3",
                      inline="#edf1f5"),
        "dark": dict(bg="#25272b", side="#1f2124", hover="#2d3035", border="#363a40",
                     fg="#c5c8ce", fg2="#9a9ea7", muted="#8b8f98", accent="#86a9d0",
                     inline="#2d3035"),
    },
}


def furo_vars(p, fonts):
    """Translate one palette (light or dark) into Furo CSS variables."""
    return {
        **fonts,
        "color-brand-primary": p["accent"],
        "color-brand-content": p["accent"],
        "color-background-primary": p["bg"],
        "color-background-secondary": p["side"],
        "color-background-hover": p["hover"],
        "color-background-border": p["border"],
        "color-foreground-primary": p["fg"],
        "color-foreground-secondary": p["fg2"],
        "color-foreground-muted": p["muted"],
        "color-foreground-border": p["border"],
        "color-link": p["accent"],
        "color-link--hover": p["accent"],
        "color-link-underline": p["accent"] + "55",
        "color-link-underline--hover": p["accent"],
        "color-inline-code-background": p["inline"],
        "color-admonition-background": p["side"],
        "color-highlight-on-target": p["hover"],
        # Sidebar: quiet, no coloured bar.
        "color-sidebar-background": p["side"],
        "color-sidebar-background-border": p["border"],
        "color-sidebar-brand-text": p["fg"],
        "color-sidebar-caption-text": p["muted"],
        "color-sidebar-link-text": p["fg2"],
        "color-sidebar-link-text--top-level": p["fg"],
        "color-sidebar-item-background--hover": p["hover"],
        "color-sidebar-item-background--current": p["hover"],
        "color-toc-item-text": p["fg2"],
        "color-toc-item-text--active": p["accent"],
        # Mobile header
        "color-header-background": p["side"],
        "color-header-border": p["border"],
        "color-header-text": p["fg"],
    }
