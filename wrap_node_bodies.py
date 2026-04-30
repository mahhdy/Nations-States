"""
wrap_node_bodies.py
-------------------
Wrap TikZ node bodies containing Persian text with \fa{...}.
Handles multi-line nodes by wrapping each line.
Avoids double wrapping.
"""

import re, os

PERSIAN_CHARS = re.compile(r'[\u0600-\u06FF]')

def wrap_text(text):
    text_stripped = text.strip()
    if not text_stripped:
        return text
    if not PERSIAN_CHARS.search(text_stripped):
        return text
    
    # Skip if it's just a macro call that we shouldn't wrap (like \en{...})
    # But wait, \fa{...} is fine.
    if text_stripped.startswith('\\fa{') and text_stripped.endswith('}'):
        # Check if there are no other \fa or \\ inside that would require splitting
        # For simplicity, if it's already wrapped, leave it.
        return text

    # Handle multi-line
    if '\\\\' in text:
        # Check for nested TikZ or other complex things?
        # Usually it's just text.
        parts = text.split('\\\\')
        new_parts = []
        for p in parts:
            new_parts.append(wrap_text(p))
        return '\\\\'.join(new_parts)
    
    # Wrap the Persian part
    # Be careful not to wrap trailing semicolons or leading/trailing ws
    lws = text[:len(text)-len(text.lstrip())]
    rws = text[len(text.rstrip()):]
    content = text.strip()
    
    return f'{lws}\\fa{{{content}}}{rws}'

def process_file(path):
    with open(path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Find all occurrences of \node or node (inside draw)
    # Pattern: \?node(\s*\[[^\]]*\])?\s*\{
    
    new_content = ""
    idx = 0
    changed = False
    
    while idx < len(content):
        # Find next "node"
        m = re.search(r'\\?node\b', content[idx:])
        if not m:
            new_content += content[idx:]
            break
        
        node_start = idx + m.start()
        new_content += content[idx:node_start]
        
        # Check if it's a comment
        line_start = content.rfind('\n', 0, node_start) + 1
        if content[line_start:node_start].strip().startswith('%'):
            new_content += m.group(0)
            idx = node_start + len(m.group(0))
            continue

        # Look for [options] and {body}
        current = node_start + len(m.group(0))
        
        # Skip optional [ ... ]
        while current < len(content) and content[current].isspace():
            current += 1
        
        if current < len(content) and content[current] == '[':
            # Match bracket
            depth = 1
            current += 1
            while current < len(content) and depth > 0:
                if content[current] == '[': depth += 1
                elif content[current] == ']': depth -= 1
                current += 1
        
        # Skip space to find {
        while current < len(content) and content[current].isspace():
            current += 1
        
        if current < len(content) and content[current] == '{':
            # Found body start!
            body_start = current + 1
            depth = 1
            current += 1
            while current < len(content) and depth > 0:
                if content[current] == '{': depth += 1
                elif content[current] == '}': depth -= 1
                current += 1
            
            body_end = current - 1
            body = content[body_start:body_end]
            
            # Process body
            new_body = wrap_text(body)
            if new_body != body:
                changed = True
            
            new_content += content[node_start:body_start] + new_body + "}"
            idx = current
        else:
            # Not a standard node call or something else
            new_content += content[node_start:current]
            idx = current
            
    if changed:
        with open(path, 'w', encoding='utf-8') as f:
            f.write(new_content)
        print(f"  FIXED: {path}")
        return True
    return False

if __name__ == '__main__':
    files = [f for f in os.listdir('.') if f.endswith('.tex')]
    count = 0
    for f in files:
        if process_file(f):
            count += 1
    print(f"Done. Fixed {count} files.")
