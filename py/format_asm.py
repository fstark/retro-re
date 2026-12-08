#!/usr/bin/env python3
"""Align an assembly source's comments (any CPU, asl syntax).

Usage: python3 py/format_asm.py <input.asm> <output.asm>

1. Aligns inline ; comments (on code/data lines) to COMMENT_COL.
2. Indents standalone comment lines (single-tab indent, not block
   comments or --- headers) to INLINE_COMMENT_INDENT tabs.
3. Aligns 'equ' keyword to EQU_COL on label:equ lines.
"""
import re
import sys

COMMENT_COL = 40
TAB = 4
INLINE_COMMENT_INDENT = 2  # number of tabs for standalone inline comments
EQU_COL = 20  # visual column for 'equ' keyword

def visual_width(s):
    col = 0
    for ch in s:
        if ch == '\t':
            col += TAB - (col % TAB)
        else:
            col += 1
    return col

def find_inline_comment(line):
    """The comment's `;`, not one inside a string or character literal."""
    quote = None
    for i, ch in enumerate(line):
        if quote:
            if ch == quote:
                quote = None
        elif ch == "'" and line[max(0, i - 2):i].lower() == 'af':
            continue                    # Z80's af', not a quote
        elif ch in ('"', "'"):
            quote = ch
        elif ch == ';':
            return i
    return -1

def format_equ(line):
    """Align 'equ' keyword to EQU_COL on label:equ lines."""
    m = re.match(r'^(\S+:)\s+(equ)\s+(.*)$', line, re.IGNORECASE)
    if not m:
        return line
    label = m.group(1)
    value = m.group(3)
    w = visual_width(label)
    pad = max(1, EQU_COL - w)
    return label + ' ' * pad + 'equ' + '\t' + value

def format_line(line, in_block):
    line = line.rstrip('\n').rstrip('\r')
    if not line.strip():
        return line
    stripped = line.lstrip()
    if stripped.startswith(';'):
        # Standalone comment-only line: re-indent if it's a single-tab
        # inline comment (not a block comment, not a --- header)
        if not in_block and re.match(r'^\t; ', line) and not re.match(r'^\t; ---', line):
            return '\t' * INLINE_COMMENT_INDENT + stripped
        return line
    pos = find_inline_comment(line)
    if pos < 0:
        return format_equ(line)
    code = line[:pos].rstrip()
    comment = line[pos:]
    if not code.strip():
        return line
    code = format_equ(code)
    w = visual_width(code)
    pad = max(1, COMMENT_COL - w)
    return code + ' ' * pad + comment

def format_text(text):
    in_block = False
    result = []
    for line in text.splitlines():
        if re.match(r'^; ={4,}', line.strip()):
            in_block = not in_block
        result.append(format_line(line, in_block))
    return '\n'.join(result) + '\n'


if __name__ == '__main__':
    if len(sys.argv) != 3:
        sys.exit(__doc__.split('\n\n')[1])
    with open(sys.argv[1]) as f:
        text = f.read()
    with open(sys.argv[2], 'w') as f:
        f.write(format_text(text))
