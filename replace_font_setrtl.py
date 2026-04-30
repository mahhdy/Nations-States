"""
replace_font_setrtl.py
----------------------
Replace 'font=...\setRTL' with 'fa node, font=...' in TikZ styles and nodes.
This follows the recommendation to use 'execute at begin node=\setRTL' (via 'fa node')
to avoid color parsing errors caused by bidi/xepersian.
"""

import re, os

# Regex to find font=... that contains \setRTL
# We want to move \setRTL out and add 'fa node' to the options.
# Example: font=\small\setRTL  ->  fa node, font=\small
# Example: font={\large\bfseries\setRTL} -> fa node, font={\large\bfseries}

SET_RTL_RE = re.compile(r'(font\s*=\s*\{?.*?)\\setRTL(.*?\}?)')

def process_line(line):
    if r'\setRTL' not in line:
        return line
    
    # We only care about lines with font= and \setRTL inside the value
    # Check if font= precedes \setRTL
    m = SET_RTL_RE.search(line)
    if not m:
        return line
    
    prefix = m.group(1)
    suffix = m.group(2)
    
    # Check if fa node is already there
    fa_node_prefix = ""
    if 'fa node' not in line:
        fa_node_prefix = "fa node, "
    
    new_font = prefix + suffix
    # Clean up potential double spaces or leading/trailing commas in font value if needed
    # But for now, let's just do the simple replacement
    
    new_line = line[:m.start()] + fa_node_prefix + new_font + line[m.end():]
    return new_line

def fix_file(path):
    original = open(path, encoding='utf-8').read()
    lines = original.split('\n')
    new_lines = []
    changed = False
    for line in lines:
        if r'font' in line and r'\setRTL' in line:
            new_line = process_line(line)
            if new_line != line:
                changed = True
                new_lines.append(new_line)
                continue
        new_lines.append(line)
    
    if changed:
        open(path, 'w', encoding='utf-8').write('\n'.join(new_lines))
        print(f"  FIXED: {path}")
        return True
    return False

if __name__ == '__main__':
    files = [f for f in os.listdir('.') if f.endswith('.tex')]
    count = 0
    for f in files:
        if fix_file(f):
            count += 1
    print(f"Done. Fixed {count} files.")
