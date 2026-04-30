"""
fix_rtl_styles.py
-----------------
Goal
====
In xepersian, Persian text inside TikZ nodes should be rendered by adding
\\setRTL to the TikZ `font=` key. We must NOT touch node bodies `{...}`;
we only modify option/style declarations.

What this script changes
========================
1) Inside `/.style={...}` blocks:
      title/.style={font=\\small\\bfseries, ...}
   becomes:
      title/.style={font=\\small\\bfseries\\setRTL, ...}

2) Inside inline `\\node[...]` option lists:
      \\node[above right, font=\\small\\bfseries\\color{blue}] {...};
   becomes:
      \\node[above right, font=\\small\\bfseries\\color{blue}\\setRTL] {...};

3) It also supports braced font values:
      font={\\small\\bfseries\\color{blue}}
   becomes:
      font={\\small\\bfseries\\color{blue}\\setRTL}

Safety rules
============
- Never modify commented-out code.
- Ignore inline comments after `%`.
- Never touch node body text `{...}`.
- Idempotent: if `\\setRTL` already exists in a `font=` value, leave it unchanged.

Scope
=====
This version is intentionally conservative:
- It targets `/.style={...}` blocks.
- It targets `\\node[...]` option lists.
- It does not try to rewrite arbitrary TeX/TikZ constructs outside those contexts.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import re


STYLE_START_RE = re.compile(r"/\.style\b\s*=\s*\{")
# Catch both \node and node (inside paths)
NODE_CMD_RE = re.compile(r"\\?node\b")
FONT_KEY_RE = re.compile(r"font\b\s*=\s*")
# Also catch text= to maybe fix it too? Agent suggested text= is better for colors.
TEXT_KEY_RE = re.compile(r"text\b\s*=\s*")


@dataclass
class ParserState:
    in_comment: bool = False

    # Inside `.../.style={ ... }`
    in_style: bool = False
    style_depth: int = 0

    # After seeing \node, before deciding whether we entered [...]
    pending_node: bool = False

    # Inside `\node[ ... ]`
    in_node_options: bool = False
    node_bracket_depth: int = 0


def is_unescaped_percent(text: str, pos: int) -> bool:
    """Return True iff text[pos] is an unescaped %."""
    if text[pos] != "%":
        return False

    backslashes = 0
    i = pos - 1
    while i >= 0 and text[i] == "\\":
        backslashes += 1
        i -= 1
    return (backslashes % 2) == 0


def append_setrtl(font_value: str) -> str:
    """
    Add \\setRTL to a font value if missing.

    Examples:
        "\\small\\bfseries" -> "\\small\\bfseries\\setRTL"
        "{\\small\\bfseries}" -> "{\\small\\bfseries\\setRTL}"
    """
    if r"\setRTL" in font_value:
        return font_value

    # Preserve trailing whitespace
    right_stripped = font_value.rstrip()
    trailing_ws = font_value[len(right_stripped):]

    if not right_stripped:
        return font_value + r"\setRTL"

    left_stripped = right_stripped.lstrip()

    # If the whole value is braced, insert before the final closing brace.
    if left_stripped.startswith("{") and right_stripped.endswith("}"):
        return right_stripped[:-1] + r"\setRTL}" + trailing_ws

    return right_stripped + r"\setRTL" + trailing_ws


def parse_font_value(text: str, start: int) -> tuple[str, int]:
    """
    Parse the value after `font=` until a top-level delimiter:
      - comma ,
      - closing bracket ]
      - closing brace }
      - unescaped comment start %

    Nested braces inside the font value are respected.
    """
    i = start
    brace_depth = 0

    while i < len(text):
        ch = text[i]

        if ch == "{":
            brace_depth += 1
            i += 1
            continue

        if ch == "}":
            if brace_depth == 0:
                break
            brace_depth -= 1
            i += 1
            continue

        if brace_depth == 0 and ch in ",]":
            break

        if brace_depth == 0 and ch == "%" and is_unescaped_percent(text, i):
            break

        i += 1

    return text[start:i], i


def process_text(original: str) -> str:
    state = ParserState()
    out: list[str] = []
    i = 0

    while i < len(original):
        ch = original[i]

        # Inside comment: copy verbatim until newline
        if state.in_comment:
            out.append(ch)
            i += 1
            if ch == "\n":
                state.in_comment = False
            continue

        # Comment start
        if ch == "%" and is_unescaped_percent(original, i):
            state.in_comment = True
            out.append(ch)
            i += 1
            continue

        # Detect start of `/.style={...}`
        if not state.in_style:
            m = STYLE_START_RE.match(original, i)
            if m:
                token = m.group(0)
                out.append(token)
                i = m.end()
                state.in_style = True
                state.style_depth = 1
                continue

        # Detect `\node`
        if not state.pending_node and not state.in_node_options:
            m = NODE_CMD_RE.match(original, i)
            if m:
                token = m.group(0)
                out.append(token)
                i = m.end()
                state.pending_node = True
                continue

        # If we're in a relevant context, try to rewrite `font=...`
        if state.in_style or state.in_node_options:
            m = FONT_KEY_RE.match(original, i)
            if m:
                key = m.group(0)
                out.append(key)
                value, end = parse_font_value(original, m.end())
                out.append(append_setrtl(value))
                i = end
                continue

        # Default: copy one character
        out.append(ch)
        i += 1

        # Manage pending `\node` state until we either enter [...] or abandon it
        if state.pending_node and not state.in_node_options:
            if ch == "[":
                state.in_node_options = True
                state.node_bracket_depth = 1
                state.pending_node = False
                continue

            # If body starts or command ends before any options list appears,
            # we stop waiting for node options.
            if ch in "{;":
                state.pending_node = False
                continue

        # Track nested braces for style block
        if state.in_style:
            if ch == "{":
                state.style_depth += 1
            elif ch == "}":
                state.style_depth -= 1
                if state.style_depth <= 0:
                    state.in_style = False
                    state.style_depth = 0

        # Track nested brackets for node options
        if state.in_node_options:
            if ch == "[":
                state.node_bracket_depth += 1
            elif ch == "]":
                state.node_bracket_depth -= 1
                if state.node_bracket_depth <= 0:
                    state.in_node_options = False
                    state.node_bracket_depth = 0

    return "".join(out)


def fix_file(path: Path) -> bool:
    original = path.read_text(encoding="utf-8")
    updated = process_text(original)

    if updated != original:
        path.write_text(updated, encoding="utf-8")
        print(f"  FIXED: {path}")
        return True

    print(f"  OK (no change): {path}")
    return False


def main() -> None:
    tex_files = sorted(Path(".").glob("*.tex"))
    print(f"Scanning {len(tex_files)} .tex files ...\n")

    changed_count = 0
    for path in tex_files:
        if fix_file(path):
            changed_count += 1

    print(f"\nDone. Changed {changed_count} file(s).")


if __name__ == "__main__":
    main()