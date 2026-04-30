"""
wrap_node_bodies_v3.py
----------------------
Wrap TikZ node bodies with \fa{...}, correctly handling (name) and 'at (coords)'.
"""

import re, os

PERSIAN_CHARS = re.compile(r'[\u0600-\u06FF]')

def wrap_text(text):
    text_stripped = text.strip()
    if not text_stripped:
        return text
    if not PERSIAN_CHARS.search(text_stripped):
        return text
    
    if text_stripped.startswith('\\fa{') and text_stripped.endswith('}'):
        return text
    if text_stripped.startswith('\\rl{') and text_stripped.endswith('}'):
        return text

    # Handle multi-line
    if '\\\\' in text:
        parts = text.split('\\\\')
        new_parts = []
        for p in parts:
            new_parts.append(wrap_text(p))
        return '\\\\'.join(new_parts)
    
    if '\\fa{' in text_stripped or '\\rl{' in text_stripped:
        return text

    lws = text[:len(text)-len(text.lstrip())]
    rws = text[len(text.rstrip()):]
    content = text.strip()
    
    return f'{lws}\\fa{{{content}}}{rws}'

def process_file(path):
    with open(path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    new_content = ""
    idx = 0
    changed = False
    
    while idx < len(content):
        m = re.search(r'\\?node\b', content[idx:])
        if not m:
            new_content += content[idx:]
            break
        
        node_start = idx + m.start()
        new_content += content[idx:node_start]
        
        # Skip comments
        line_start = content.rfind('\n', 0, node_start) + 1
        if content[line_start:node_start].strip().startswith('%'):
            new_content += m.group(0)
            idx = node_start + len(m.group(0))
            continue

        current = node_start + len(m.group(0))
        
        # TikZ node syntax: \node [options] (name) at (coords) {body};
        # We need to skip everything until we find '{'
        
        found_body = False
        while current < len(content):
            if content[current].isspace():
                current += 1
                continue
            
            if content[current] == '[':
                # Skip [options]
                depth = 1; current += 1
                while current < len(content) and depth > 0:
                    if content[current] == '[': depth += 1
                    elif content[current] == ']': depth -= 1
                    current += 1
                continue
            
            if content[current] == '(':
                # Skip (name) or (coords)
                depth = 1; current += 1
                while current < len(content) and depth > 0:
                    if content[current] == '(': depth += 1
                    elif content[current] == ')': depth -= 1
                    current += 1
                continue
            
            if content[current:current+3] == 'at ':
                current += 3
                continue
            
            if content[current] == '{':
                # Found body start!
                found_body = True
                break
            
            # If we see a semicolon or next command, stop
            if content[current] == ';' or content[current] == '\\':
                break
            
            # Otherwise, just move forward (e.g. 'at' keyword without space, though unlikely)
            current += 1
            
        if found_body:
            body_start = current + 1
            depth = 1; current += 1
            while current < len(content) and depth > 0:
                if content[current] == '{': depth += 1
                elif content[current] == '}': depth -= 1
                current += 1
            body_end = current - 1
            body = content[body_start:body_end]
            
            new_body = wrap_text(body)
            if new_body != body:
                changed = True
            
            new_content += content[node_start:body_start] + new_body + "}"
            idx = current
        else:
            new_content += content[node_start:current]
            idx = current

    # Handle labels
    for key in ['xlabel', 'ylabel', 'title', 'caption']:
        pattern = re.compile(r'(' + key + r'\s*=\s*)\{([^\}]*)\}')
        def repl(m):
            prefix = m.group(1)
            val = m.group(2)
            if PERSIAN_CHARS.search(val) and '\\fa{' not in val and '\\rl{' not in val:
                return f'{prefix}{{\\fa{{{val}}}}}'
            return m.group(0)
        
        new_val = pattern.sub(repl, new_content)
        if new_val != new_content:
            changed = True
            new_content = new_val

    if changed:
        with open(path, 'w', encoding='utf-8') as f:
            f.write(new_content)
        print(f"  FIXED: {path}")
        return True
    return False

if __name__ == '__main__':
    files = [f for f in os.listdir('.') if f.endswith('.tex')]
    for f in files:
        process_file(f)
