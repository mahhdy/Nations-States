"""
fix_dynamic_colors.py
---------------------
Replace fill=#1!N with fill=#1, fill opacity=0.N
and remove !80!black from text=#1 styles.
"""

import re, os

FILL_RE = re.compile(r'fill=#1!(\d+)')
TEXT_RE = re.compile(r'text=#1!80!black')

def fix_file(path):
    original = open(path, encoding='utf-8').read()
    
    # Replace fill=#1!10 with fill=#1, fill opacity=0.1
    def replace_fill(m):
        percent = int(m.group(1))
        opacity = percent / 100.0
        return f'fill=#1, fill opacity={opacity:.2f}'
    
    new_text = FILL_RE.sub(replace_fill, original)
    
    # Replace text=#1!80!black with text=#1
    new_text = TEXT_RE.sub('text=#1', new_text)
    
    if new_text != original:
        open(path, 'w', encoding='utf-8').write(new_text)
        print(f"  FIXED: {path}")
        return True
    return False

if __name__ == '__main__':
    files = [f for f in os.listdir('.') if f.endswith('.tex')]
    for f in files:
        fix_file(f)
