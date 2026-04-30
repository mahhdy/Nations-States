import os, re

def simple_clean(content):
    # Remove all adjustbox tags
    content = content.replace("\\begin{adjustbox}{max width=\\textwidth}", "")
    content = content.replace("\\end{adjustbox}", "")
    
    # Remove all raggedright/raggedleft inside tabular definitions
    # We look for the part between { and } in tabularx
    def clean_alignment(m):
        res = m.group(0)
        res = res.replace("\\raggedright\\arraybackslash", "")
        res = res.replace("\\raggedleft\\arraybackslash", "")
        res = res.replace("R", "X")
        res = res.replace(">{}", "")
        return res

    # This matches the column definition part { ... } after \begin{tabularx}{...}
    # We use a broad match for the column spec
    content = re.sub(r'(\\begin\{tabularx\}\s*\{[^\}]+\}\s*\{)(.*?)(\})', clean_alignment, content, flags=re.DOTALL)
    
    return content

if __name__ == "__main__":
    files = [f for f in os.listdir('.') if f.endswith('.tex')]
    for f in files:
        if f == 'preamble.tex': continue
        with open(f, 'r', encoding='utf-8') as file:
            content = file.read()
        
        new_content = simple_clean(content)
        if new_content != content:
            with open(f, 'w', encoding='utf-8') as file:
                file.write(new_content)
            print(f"Cleaned tables in {f}")
