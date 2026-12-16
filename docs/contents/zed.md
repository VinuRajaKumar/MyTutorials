# ZED

Zed is a high-performance, open-source code editor written in Rust that uses GPU acceleration to deliver near-instant responsiveness and low latency. Created by the original developers of Atom and Tree-sitter, it is built from the ground up to leverage multiple CPU cores and modern graphics hardware, making typing, file searching, and scrolling noticeably faster than traditional Electron-based editors like VS Code.

## Configuration

Zed organizes its configuration into two main layers—Global Settings and Workspace (Local) Settings—allowing you to define default editor preferences across your entire system while overriding them for specific projects. However, application-wide, UI, and security-sensitive settings cannot be overridden inside a project's .zed/settings.json.

### Global Settings

These are the universal preferences applied across every Zed window and project by default (such as your theme, font size, tab width, keybindings, default terminal shell like cmd.exe, and global language server paths).

* File Locations (Windows 11):
	* Settings: %APPDATA%\Zed\settings.json (accessible via Ctrl+, or zed: open settings)
	* Keymap: %APPDATA%\Zed\keymap.json (accessible via zed: open keymap)
	* Global Tasks: %APPDATA%\Zed\tasks.json (accessible via zed: open tasks)
	
#### Categories of Global-Only Settings

• Security & Worktree Trust: Options like "session": { "trust_all_worktrees": true } can only be set globally so a cloned repository cannot mark itself as trusted.
• Application & Window Behavior: Settings controlling updates (auto_update), telemetry, session restoration (restore_on_startup), and global window layout apply to the whole Zed process rather than a single folder.
• Global Appearance & Themes: Color themes (theme), icon themes, UI fonts (ui_font_family), and experimental.theme_overrides apply window-wide and cannot be scoped per project.
• Separate Global Config Files: Keybindings (keymap.json) and custom snippets live strictly in your user configuration folder (%APPDATA%\Zed\) and do not have local .zed/ equivalents.
• Extension Management: Installed extensions and auto-install extension lists are managed globally across your Zed installation
	
### Workspace Settings

```{info}
A zed workspace is any project folder (or collection of root folders) opened in a single editor window. It tracks your open file tabs, active terminal sessions, language toolchains, and project-specific rules.
```
These are project-specific configuration files that override your global preferences whenever you work inside that folder (for example, pointing to a project's local .venv Python binary, setting custom clangd flags, or defining project build tasks).

* File Locations: Stored inside a hidden .zed folder at the root of your project directory:
	* <project-root>\.zed\settings.json (Project-specific editor and LSP settings)
	* <project-root>\.zed\tasks.json (Project-specific runnable commands and build scripts)
	
```{code-block} json
:caption: settings.json
:linenos:

{
  "terminal": {
    "shell": {
      "with_arguments": {
        "program": "cmd.exe",
        "args": [
          "/k",
          "call \"C:\\Program Files\\Microsoft Visual Studio\\2022\\Community\\VC\\Auxiliary\\Build\\vcvars64.bat\""
        ]
      }
    }
  },
  "lsp": {
    "clangd": {
      "initialization_options": {
        "fallbackFlags": [
          "-std=c++17",
          "-D_DEBUG",
          "-DUNICODE",
          "-D_UNICODE",
          "-IC:/opencv5/include",
          "-IC:/opencv5/include/opencv2"
        ]
      }
    }
  },
  "languages": {
    "C": {
      "format_on_save": "on",
      "formatter": {
        "external": {
          "command": "C:\\Tools\\clang-format.exe",
          "arguments": ["-style=file:.zed/.clang-format"]
        }
      }
    },
    "C++": {
      "format_on_save": "on",
      "formatter": {
        "external": {
          "command": "C:\\Tools\\clang-format.exe",
          "arguments": ["-style=file:.zed/.clang-format"]
        }
      }
    }
  },
    "file_scan_exclusions": ["build/", "**/.cache", ".vscode/", ]
}

```