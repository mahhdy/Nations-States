import re, os

def fix_opacity(content):
    # Regex for TikZ styles with fill opacity
    # Looking for: fill=#1, fill opacity=0.XX
    # And: fill opacity=0.XX
    
    def repl(m):
        base_fill = m.group(1)
        opacity_val = m.group(2)
        try:
            percent = int(float(opacity_val) * 100)
            if percent < 5: percent = 10 # Minimum visible fill
            return f"fill={base_fill}!{percent}, text opacity=1"
        except:
            return m.group(0)

    # Pattern 1: fill=#1, fill opacity=0.XX
    content = re.sub(r'fill=(#\d|[^,\]\}]*),\s*fill opacity=(0\.\d+)', repl, content)
    
    # Pattern 2: standalone fill opacity
    def repl2(m):
        return "text opacity=1" # Just ensure text is opaque if fill opacity is set elsewhere
    
    # content = re.sub(r'fill opacity=0\.\d+', repl2, content)
    
    return content

if __name__ == '__main__':
    files = [f for f in os.listdir('.') if f.endswith('.tex')]
    for f in files:
        with open(f, 'r', encoding='utf-8') as file:
            content = file.read()
        
        new_content = fix_opacity(content)
        if new_content != content:
            with open(f, 'w', encoding='utf-8') as file:
                file.write(new_content)
            print(f"Fixed opacity in {f}")
