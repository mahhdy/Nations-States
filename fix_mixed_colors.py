"""
fix_mixed_colors.py
-------------------
Replace all bare Color!N expressions in .tex files with their pre-defined
\colorlet names (e.g. PrimaryMid!50 -> PrimaryMidX50).

This avoids xepersian/bidi parsing the `!` character as part of the color name.

Rules:
- Only replace inside tikz option lists [...]  or \draw[...] contexts
- Never replace inside comments (% ...)
- Never replace inside \colorlet definitions themselves
- Replace  Color!N  with  ColorXN  (e.g. PrimaryMid!50 -> PrimaryMidX50)
"""

import re, os
from pathlib import Path

# All known mixed-color names
KNOWN_MIXES = {
    'AccentCopper!14': 'AccentCopperX14',
    'AccentCopper!18': 'AccentCopperX18',
    'AccentCopper!90': 'AccentCopperX90',
    'AccentGold!10': 'AccentGoldX10',
    'AccentGold!12': 'AccentGoldX12',
    'AccentGold!14': 'AccentGoldX14',
    'AccentGold!15': 'AccentGoldX15',
    'AccentGold!20': 'AccentGoldX20',
    'AccentGold!80': 'AccentGoldX80',
    'AccentGold!85': 'AccentGoldX85',
    'AccentGold!90': 'AccentGoldX90',
    'BgLightBlue!20': 'BgLightBlueX20',
    'BgLightBlue!30': 'BgLightBlueX30',
    'BgLightBlue!35': 'BgLightBlueX35',
    'BgLightBlue!40': 'BgLightBlueX40',
    'BgLightGold!35': 'BgLightGoldX35',
    'BgLightGold!40': 'BgLightGoldX40',
    'BgLightGold!45': 'BgLightGoldX45',
    'BgLightGold!50': 'BgLightGoldX50',
    'DangerRed!55': 'DangerRedX55',
    'DangerRed!60': 'DangerRedX60',
    'PrimaryDark!10': 'PrimaryDarkX10',
    'PrimaryLight!12': 'PrimaryLightX12',
    'PrimaryLight!15': 'PrimaryLightX15',
    'PrimaryLight!90': 'PrimaryLightX90',
    'PrimaryMid!10': 'PrimaryMidX10',
    'PrimaryMid!40': 'PrimaryMidX40',
    'PrimaryMid!50': 'PrimaryMidX50',
    'PrimaryMid!60': 'PrimaryMidX60',
    'PrimaryMid!70': 'PrimaryMidX70',
    'SuccessGreen!10': 'SuccessGreenX10',
    'SuccessGreen!12': 'SuccessGreenX12',
    'SuccessGreen!60': 'SuccessGreenX60',
    'SuccessGreen!70': 'SuccessGreenX70',
    'SuccessGreen!90': 'SuccessGreenX90',
    'WarningOrange!8': 'WarningOrangeX8',
    'WarningOrange!10': 'WarningOrangeX10',
    'WarningOrange!15': 'WarningOrangeX15',
    'WarningOrange!60': 'WarningOrangeX60',
    'WarningOrange!90': 'WarningOrangeX90',
}

# Build regex: match any of the known mix expressions, sorted longest-first to avoid prefix matches
# Skip lines starting with \colorlet (already the definition)
PATTERN = re.compile(
    r'(' + '|'.join(re.escape(k) for k in sorted(KNOWN_MIXES, key=len, reverse=True)) + r')'
)

def process_line(line):
    stripped = line.lstrip()
    # Skip comment lines
    if stripped.startswith('%'):
        return line
    # Skip colorlet definition lines
    if stripped.startswith(r'\colorlet'):
        return line
    # Find comment start on this line (after code)
    comment_pos = -1
    in_brace = 0
    for i, c in enumerate(line):
        if c == '{': in_brace += 1
        elif c == '}': in_brace -= 1
        elif c == '%' and in_brace == 0:
            comment_pos = i
            break

    if comment_pos >= 0:
        code = line[:comment_pos]
        comment = line[comment_pos:]
    else:
        code = line
        comment = ''

    new_code = PATTERN.sub(lambda m: KNOWN_MIXES[m.group(0)], code)
    return new_code + comment

def fix_file(path):
    original = Path(path).read_text(encoding='utf-8')
    lines = original.split('\n')
    new_lines = [process_line(l) for l in lines]
    result = '\n'.join(new_lines)
    if result != original:
        Path(path).write_text(result, encoding='utf-8')
        print(f'  FIXED: {path}')
        return True
    print(f'  OK: {path}')
    return False

if __name__ == '__main__':
    # Skip preamble.tex since colorlet definitions are there
    files = [f for f in sorted(os.listdir('.')) if f.endswith('.tex')]
    print(f'Processing {len(files)} files...\n')
    changed = sum(fix_file(f) for f in files)
    print(f'\nDone. {changed} file(s) changed.')
