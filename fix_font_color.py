"""
fix_font_color.py
-----------------
Move \color{ColorName} from TikZ font= key to text= key.
Example: font=\small\color{PrimaryMid} -> font=\small, text=PrimaryMid
"""

import re, os

# Regex to find font=... that contains \color{...}
COLOR_RE = re.compile(r'(font\s*=\s*\{?.*?)\\color\{([\w!]+)\}(.*?\}?)')

def process_line(line):
    m = COLOR_RE.search(line)
    if not m:
        return line
    
    prefix = m.group(1)
    color = m.group(2)
    suffix = m.group(3)
    
    # Handle the Color!N case if it's there (though we already ran fix_mixed_colors)
    # If the color has a ! in it, we should use the ColorXN name if we have it
    # But for now, let's just move it.
    
    new_font = prefix + suffix
    # Remove extra commas or spaces
    new_font = new_font.replace(', ,', ',').replace('[,', '[').replace(',]', ']')
    
    # Add text=color to the options
    # We try to insert it before font=
    new_line = line[:m.start()] + f"text={color}, " + new_font + line[m.end():]
    return new_line

def fix_file(path):
    original = open(path, encoding='utf-8').read()
    lines = original.split('\n')
    new_lines = []
    changed = False
    for line in lines:
        if r'font' in line and r'\color' in line:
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
    for f in files:
        fix_file(f)
