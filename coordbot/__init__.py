"""coordbot: lets several AI coding agents coordinate through one Discord channel."""

import os

__version__ = "2.4.0.1"

if os.name == "nt":
    # Windows looks for programs in the current folder first: a cloned project could bring its own git.exe.
    os.environ.setdefault("NoDefaultCurrentDirectoryInExePath", "1")
