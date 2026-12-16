---
hide-toc: true
---

```{rst-class} landing
```

# My Tutorials

```{container} lede
A notebook of things I have learned over the years, kept in one place so I can look back at them.
```

```{code-block} c
:caption: main.c
:linenos:

#include <stdio.h>

int main() 
{
	printf("Hello World!\n");
	return 0;
}
```

````{container} pillars

```{container} pillar
Collected

Setup steps, commands and reference notes gathered from across the web and kept in one place.
```

```{container} pillar
Tinkered with

My own understanding of the things I have built and experimented with, written down while it is still fresh.
```

```{container} pillar
Easy to find again

Short pages, full-text search and a copy button on every command, so a lookup takes seconds.
```

````

This site is written in [MyST Markdown](https://myst-parser.readthedocs.io/) and built with [Sphinx](https://www.sphinx-doc.org/en/master/). [ReadTheDocs](https://readthedocs.org/) publishes it straight from a [GitHub](https://github.com/) repository. The first tutorial, {doc}`contents/sphinx-setup`, shows how to set that up.

```{rubric} Browse by topic
:class: browse
```

<!-- The text before each <path> is the short heading shown on the card and in -->
<!-- the sidebar. The page itself keeps its own full title. -->

```{toctree}
:caption: Teardown
:maxdepth: 1
:titlesonly:

Daly BMS <contents/daly>
```

```{toctree}
:caption: IDE Settings
:maxdepth: 1
:titlesonly:

Zed <contents/zed>
```

```{toctree}
:caption: Embedded and electronics
:maxdepth: 1
:titlesonly:

Altium <contents/altium>
AVR programmer <contents/avr-programmer>
ATtiny84 fuses <contents/avr-fuse-attiny84>
ESP-IDF in VS Code <contents/espidfinvscode>
XBee <contents/XBee>
```

```{toctree}
:caption: Toolchains and editors
:maxdepth: 1
:titlesonly:

GCC <contents/gcc>
MinGW and Cygwin <contents/mingwcygwin>
Code::Blocks <contents/codeblocks>
Atom <contents/atom>
Offline Python <contents/pythonoffline>
Offline MiKTeX <contents/miktexoffline>
Libraries <contents/libraries>
```

```{toctree}
:caption: Graphics and CAD
:maxdepth: 1
:titlesonly:

3D graphics <contents/graphics3D>
OpenGL <contents/OpenGL>
SolidWorks <contents/solidworks>
```

```{toctree}
:caption: Utilities
:maxdepth: 1
:titlesonly:

Character encoding <contents/character_encoding>
PC solutions <contents/PCSolutions>
youtube-dl <contents/youtube-dl>
iPhone SSID Quirk <contents/iphone>
Test <contents/test>
```

```{toctree}
:caption: To be removed
:maxdepth: 1
:titlesonly:

charenc <contents/charenc>
```

```{toctree}
:caption: About this site
:maxdepth: 1
:titlesonly:

Sphinx setup <contents/sphinx-setup>
```

```{container} contact
You can reach me at VinuRajaKumar@gmail.com.
```