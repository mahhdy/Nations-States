import os

def brute_fix(content):
    # Remove adjustbox
    content = content.replace("\\begin{adjustbox}{max width=\\textwidth}", "")
    content = content.replace("\\end{adjustbox}", "")
    
    # Fix corrupted types
    content = content.replace("XR", "X")
    content = content.replace("{R}", "{X}")
    content = content.replace(" R\n", " X\n")
    content = content.replace("\n  R\n", "\n  X\n")
    
    # Revert alignment to the "known good" state
    content = content.replace("\\raggedleft\\arraybackslash", "\\raggedright\\arraybackslash")
    
    return content

if __name__ == "__main__":
    files = [f for f in os.listdir('.') if f.endswith('.tex')]
    for f in files:
        if f == 'preamble.tex': continue
        with open(f, 'r', encoding='utf-8') as file:
            content = file.read()
        
        new_content = brute_fix(content)
        if new_content != content:
            with open(f, 'w', encoding='utf-8') as file:
                file.write(new_content)
            print(f"Brute fixed {f}")
