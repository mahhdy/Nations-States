import os, re

def revert_tables(content):
    # Remove adjustbox
    content = content.replace("\\begin{adjustbox}{max width=\\textwidth}", "")
    content = content.replace("\\end{adjustbox}", "")
    
    # Replace R with X
    # We want to match R as a standalone column type in { ... R ... }
    # This is tricky, but let's look for common patterns
    content = re.sub(r'(\s+)R(\s+)', r'\1X\2', content)
    content = re.sub(r'(\{)R(\})', r'\1X\2', content)
    content = re.sub(r'(R\s+\})', r'X\1', content) # Simplified
    # Actually, a safer way:
    content = content.replace("\n  R\n", "\n  X\n")
    content = content.replace(" R\n", " X\n")
    content = content.replace("{R}", "{X}")
    
    # Remove raggedleft/raggedright from column definitions
    content = re.sub(r'>\{\\raggedleft\\arraybackslash\}', '', content)
    content = re.sub(r'>\{\\raggedright\\arraybackslash\}', '', content)
    
    return content

if __name__ == "__main__":
    files = [f for f in os.listdir('.') if f.endswith('.tex')]
    for f in files:
        if f == 'preamble.tex': continue
        with open(f, 'r', encoding='utf-8') as file:
            content = file.read()
        
        new_content = revert_tables(content)
        if new_content != content:
            with open(f, 'w', encoding='utf-8') as file:
                file.write(new_content)
            print(f"Reverted tables in {f}")
