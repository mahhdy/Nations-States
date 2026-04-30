import os, re

def thorough_revert(content):
    # Remove adjustbox
    content = content.replace("\\begin{adjustbox}{max width=\\textwidth}", "")
    content = content.replace("\\end{adjustbox}", "")
    
    # Fix the tabularx definition mess
    # Pattern to find the tabularx definition block
    def tab_repl(m):
        inner = m.group(2)
        # Remove all raggedleft/raggedright alignment and R/L types
        inner = inner.replace("\\raggedleft\\arraybackslash", "")
        inner = inner.replace("\\raggedright\\arraybackslash", "")
        inner = inner.replace("R", "X")
        # Clean up empty >{}
        inner = inner.replace(">{}", "")
        return f"\\begin{{tabularx}}{m.group(1)}{{{inner}}}"

    content = re.sub(r'\\begin\{tabularx\}\s*(\{[^\}]+\})\s*\{([^\}]+)\}', tab_repl, content)
    
    return content

if __name__ == "__main__":
    files = [f for f in os.listdir('.') if f.endswith('.tex')]
    for f in files:
        if f == 'preamble.tex': continue
        with open(f, 'r', encoding='utf-8') as file:
            content = file.read()
        
        new_content = thorough_revert(content)
        if new_content != content:
            with open(f, 'w', encoding='utf-8') as file:
                file.write(new_content)
            print(f"Thoroughly reverted tables in {f}")
