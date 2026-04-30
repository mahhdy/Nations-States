"""
wrap_node_bodies_v2.py
----------------------
Wrap TikZ node bodies AND pgfplots labels with \fa{...}.
Handles multi-line, avoids double wrapping.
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

    # Handle multi-line
    if '\\\\' in text:
        parts = text.split('\\\\')
        new_parts = []
        for p in parts:
            new_parts.append(wrap_text(p))
        return '\\\\'.join(new_parts)
    
    # Special case: don't wrap if it's already a complex command like \textbf{\fa{...}}
    if '\\fa{' in text_stripped:
        return text

    lws = text[:len(text)-len(text.lstrip())]
    rws = text[len(text.rstrip()):]
    content = text.strip()
    
    return f'{lws}\\fa{{{content}}}{rws}'

def process_file(path):
    with open(path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # 1. Process TikZ nodes
    # Pattern: \?node(...) {body}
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
        while current < len(content) and content[current].isspace(): current += 1
        if current < len(content) and content[current] == '[':
            depth = 1; current += 1
            while current < len(content) and depth > 0:
                if content[current] == '[': depth += 1
                elif content[current] == ']': depth -= 1
                current += 1
        
        while current < len(content) and content[current].isspace(): current += 1
        if current < len(content) and content[current] == '{':
            body_start = current + 1
            depth = 1; current += 1
            while current < len(content) and depth > 0:
                if content[current] == '{': depth += 1
                elif content[current] == '}': depth -= 1
                current += 1
            body_end = current - 1
            body = content[body_start:body_end]
            new_body = wrap_text(body)
            if new_body != body: changed = True
            new_content += content[node_start:body_start] + new_body + "}"
            idx = current
        else:
            new_content += content[node_start:current]
            idx = current
            
    content = new_content
    
    # 2. Process pgfplots labels: xlabel={...}, ylabel={...}, title={...}
    # These often appear in [options] list.
    # We look for Key={Value}
    for key in ['xlabel', 'ylabel', 'title', 'caption']:
        # This regex is a bit simpler but should work for common cases
        pattern = re.compile(r'(' + key + r'\s*=\s*)\{([^\}]*)\}')
        def repl(m):
            prefix = m.group(1)
            val = m.group(2)
            if PERSIAN_CHARS.search(val) and '\\fa{' not in val:
                return f'{prefix}{{\\fa{{{val}}}}}'
            return m.group(0)
        
        new_val = pattern.sub(repl, content)
        if new_val != content:
            changed = True
            content = new_val

    if changed:
        with open(path, 'w', encoding='utf-8') as f:
            f.write(content)
        print(f"  FIXED: {path}")
        return True
    return False

if __name__ == '__main__':
    files = [f for f in os.listdir('.') if f.endswith('.tex')]
    for f in files:
        process_file(f)
