"""Project-level ignore patterns for Harry.

Reads `.harryignore` from the project root, one gitignore-style pattern per
line. Blank lines and `#` comments are skipped, and `!` re-includes a path.
Patterns without a slash match at any depth; a trailing slash matches a
directory and everything under it; a leading slash or any inner slash anchors
the pattern to the project root. `**` spans directories.
"""

import pathlib
import re

IGNORE_FILE = ".harryignore"


def _translate(pattern):
    out = []
    i = 0
    n = len(pattern)

    while i < n:
        char = pattern[i]
        if char == "*":
            if i + 1 < n and pattern[i + 1] == "*":
                while i + 1 < n and pattern[i + 1] == "*":
                    i += 1
                if i + 1 < n and pattern[i + 1] == "/":
                    out.append("(?:.*/)?")
                    i += 1
                else:
                    out.append(".*")
            else:
                out.append("[^/]*")
        elif char == "?":
            out.append("[^/]")
        elif char == "[":
            j = i + 1
            if j < n and pattern[j] in "!^":
                j += 1
            if j < n and pattern[j] == "]":
                j += 1
            while j < n and pattern[j] != "]":
                j += 1
            if j >= n:
                out.append(r"\[")
            else:
                body = pattern[i + 1:j]
                if body.startswith("!"):
                    body = "^" + body[1:]
                out.append("[" + body + "]")
                i = j
        else:
            out.append(re.escape(char))
        i += 1

    return "".join(out)


def _compile(pattern):
    directory_only = pattern.endswith("/")
    if directory_only:
        pattern = pattern.rstrip("/")

    anchored = pattern.startswith("/")
    if anchored:
        pattern = pattern.lstrip("/")
    if "/" in pattern:
        anchored = True

    prefix = "^" if anchored else r"(?:^|.*/)"
    suffix = r"/.*$" if directory_only else r"(?:/.*)?$"
    return re.compile(prefix + _translate(pattern) + suffix)


def load(directory=None):
    """Compiled rules from `<directory>/.harryignore`; empty when the file is absent."""
    root = pathlib.Path(directory) if directory is not None else pathlib.Path.cwd()
    path = root / IGNORE_FILE

    if not path.is_file():
        return []

    rules = []
    for raw in path.read_text().splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue

        negated = line.startswith("!")
        if negated:
            line = line[1:].strip()
            if not line:
                continue

        if line.startswith("./"):
            line = line[2:]
        if not line:
            continue

        rules.append((negated, _compile(line)))
    return rules


def ignored(path, rules):
    """True when the last matching pattern ignores `path`."""
    path = str(path).replace("\\", "/")
    if path.startswith("./"):
        path = path[2:]

    result = False
    for negated, regex in rules:
        if regex.search(path):
            result = not negated
    return result
