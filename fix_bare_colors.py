"""
fix_bare_colors.py
------------------
Replace bare color names in \draw / \fill / \path option lists with
explicit draw= / fill= keys.

Examples:
  \draw[PrimaryMid, thick]  ->  \draw[draw=PrimaryMid, thick]
  \draw[AccentGold, thick]  ->  \draw[draw=AccentGold, thick]
  \fill[PrimaryDark]        ->  \fill[fill=PrimaryDark]

We also handle the case where the color appears mid-list:
  \draw[line width=2pt, PrimaryMid]  ->  \draw[line width=2pt, draw=PrimaryMid]

Rules:
- Only process lines with \draw, \fill, or \path
- Skip comment lines
- Only replace bare ColorName (no = before it, no X digits after implying colorlet)
- Named colors: all defined colors in preamble
"""

import re, os

# Pattern: a bare color name inside [...] not preceded by = 
# i.e.  [ColorName,  or  , ColorName,  or  , ColorName]
# We also match aliases like PrimaryMidX50
BASE_COLORS = [
    'PrimaryDark', 'PrimaryMid', 'PrimaryLight',
    'AccentGold', 'AccentCopper',
    'BgCream', 'BgLightBlue', 'BgLightGold',
    'TextDark', 'TextMid', 'BorderLight',
    'SuccessGreen', 'WarningOrange', 'DangerRed',
    'PrimaryDarkX10', 'PrimaryMidX40', 'PrimaryMidX50', # Add common ones
]

# Robust regex to match any of the base colors potentially followed by X and digits
BARE_RE = re.compile(
    r'(?<![=\w])(' + '|'.join(BASE_COLORS) + r')(X\d+)?(?=\s*[,\]\n])'
)

DRAW_CMDS = [r'\draw', r'\fill', r'\path']

def fix_line_options(line, cmd_type):
    """Fix bare colors in the option list of a draw/fill/path command."""
    # Find the option list [...]
    bracket_start = line.find('[')
    if bracket_start == -1:
        return line
    
    # Find matching closing bracket
    depth = 0
    bracket_end = -1
    for i in range(bracket_start, len(line)):
        if line[i] == '[':
            depth += 1
        elif line[i] == ']':
            depth -= 1
            if depth == 0:
                bracket_end = i
                break
    
    if bracket_end == -1:
        # Multi-line options — just apply to this line
        options = line[bracket_start:]
        prefix = line[:bracket_start]
        suffix = ''
    else:
        options = line[bracket_start:bracket_end+1]
        prefix = line[:bracket_start]
        suffix = line[bracket_end+1:]
    
    # Replace bare colors: add appropriate key prefix
    def replace_color(m):
        color = m.group(1)
        suffix = m.group(2) or ""
        full_color = color + suffix
        # Determine which key to use based on command type
        if cmd_type == 'fill':
            return f'fill={full_color}'
        else:  # draw or path
            return f'draw={full_color}'
    
    new_options = BARE_RE.sub(replace_color, options)
    return prefix + new_options + suffix


def fix_file(path):
    original = open(path, encoding='utf-8').read()
    lines = original.split('\n')
    new_lines = []
    changed = False
    
    for line in lines:
        stripped = line.lstrip()
        if stripped.startswith('%'):
            new_lines.append(line)
            continue
        
        if r'\draw[' in line or r'\draw [' in line:
            new_line = fix_line_options(line, 'draw')
        elif r'\fill[' in line or r'\fill [' in line:
            new_line = fix_line_options(line, 'fill')
        elif r'\path[' in line or r'\path [' in line:
            new_line = fix_line_options(line, 'draw')
        else:
            new_line = line
        
        if new_line != line:
            changed = True
        new_lines.append(new_line)
    
    result = '\n'.join(new_lines)
    if changed:
        open(path, 'w', encoding='utf-8').write(result)
        print(f'  FIXED: {path}')
        return True
    print(f'  OK: {path}')
    return False


if __name__ == '__main__':
    files = sorted(f for f in os.listdir('.') if f.endswith('.tex'))
    print(f'Processing {len(files)} files...\n')
    changed = sum(fix_file(f) for f in files)
    print(f'\nDone. {changed} file(s) changed.')
