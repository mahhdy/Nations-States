import os, re

def final_fix(content):
    # 1. Remove all adjustbox tags safely
    content = re.sub(r'\\begin\{adjustbox\}\{max width=\\textwidth\}', '', content)
    content = re.sub(r'\\end\{adjustbox\}', '', content)
    
    # 2. Fix the tabularx columns that might have 'R' or 'XR' or other corrupted types
    # This regex finds the column spec part of tabularx
    def fix_spec(m):
        spec = m.group(2)
        # Revert 'R' to 'X'
        spec = re.sub(r'\bR\b', 'X', spec)
        # Remove custom alignment that might be causing squashing
        # But KEEP the ones that were there originally (raggedright)
        spec = spec.replace('\\raggedleft\\arraybackslash', '\\raggedright\\arraybackslash')
        return f"\\begin{{tabularx}}{m.group(1)}{{{spec}}}"

    content = re.sub(r'\\begin\{tabularx\}\s*(\{[^\}]+\})\s*\{([^\}]+)\}', fix_spec, content, flags=re.DOTALL)
    
    return content

if __name__ == "__main__":
    files = [f for f in os.listdir('.') if f.endswith('.tex')]
    for f in files:
        if f == 'preamble.tex': continue
        with open(f, 'r', encoding='utf-8') as file:
            content = file.read()
        
        new_content = final_fix(content)
        if new_content != content:
            with open(f, 'w', encoding='utf-8') as file:
                file.write(new_content)
            print(f"Final fix applied to {f}")
