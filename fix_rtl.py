import os
import re

def wrap_rtl(text):
    if not re.search(r'[\u0600-\u06FF]', text):
        return text
    
    # Check if it's already wrapped
    if r'\rl{' in text or r'\fa{' in text:
        return text

    # Split by \\ or \\[something]
    # We need to preserve the separators
    parts = re.split(r'(\\\\(?:\[.*?\])?)', text)
    
    new_parts = []
    for p in parts:
        if p.startswith(r'\\'):
            new_parts.append(p)
        else:
            # Check if this part has Persian chars
            if re.search(r'[\u0600-\u06FF]', p):
                # Extract leading format commands like \footnotesize
                m = re.match(r'^(\s*(?:\\[a-zA-Z]+\s*)*)(.*)$', p, re.DOTALL)
                if m:
                    prefix = m.group(1)
                    content = m.group(2)
                    # Don't wrap if it's already wrapped or empty
                    if content.strip():
                        # Handle trailing spaces
                        trailing_space = ""
                        if content.endswith(" "):
                            trailing_space = " "
                            content = content[:-1]
                        new_parts.append(f"{prefix}\\rl{{{content}}}{trailing_space}")
                    else:
                        new_parts.append(p)
                else:
                    new_parts.append(f"\\rl{{{p}}}")
            else:
                new_parts.append(p)
                
    return "".join(new_parts)

def fix_tikz_nodes(content):
    out = []
    i = 0
    while i < len(content):
        idx = content.find(r'\node', i)
        if idx == -1:
            out.append(content[i:])
            break
        
        out.append(content[i:idx])
        i = idx
        
        j = i + 5
        brace_start = -1
        in_opt = 0
        in_paren = 0
        while j < len(content):
            c = content[j]
            if c == '[': in_opt += 1
            elif c == ']': in_opt -= 1
            elif c == '(': in_paren += 1
            elif c == ')': in_paren -= 1
            elif c == '{' and in_opt == 0 and in_paren == 0:
                brace_start = j
                break
            elif c == ';' and in_opt == 0 and in_paren == 0:
                break
            j += 1
            
        if brace_start == -1:
            out.append(r'\node')
            i += 5
            continue
            
        brace_end = -1
        depth = 0
        for k in range(brace_start, len(content)):
            if content[k] == '{':
                depth += 1
            elif content[k] == '}':
                depth -= 1
                if depth == 0:
                    brace_end = k
                    break
                    
        if brace_end == -1:
            out.append(r'\node')
            i += 5
            continue
            
        node_prefix = content[i:brace_start]
        node_content = content[brace_start+1:brace_end]
        
        new_content = wrap_rtl(node_content)
        new_node = f"{node_prefix}{{{new_content}}}"
            
        out.append(new_node)
        i = brace_end + 1
        
    return ''.join(out)

for filename in os.listdir('.'):
    if filename.endswith('.tex'):
        with open(filename, 'r', encoding='utf-8') as f:
            content = f.read()
        
        new_content = fix_tikz_nodes(content)
        
        if new_content != content:
            with open(filename, 'w', encoding='utf-8') as f:
                f.write(new_content)
            print(f'Fixed {filename}')
