import re
import os

def count_words_in_latex(filepath):
    """
    Estimates the word count of a LaTeX file by stripping out commands and comments.
    """
    print(f"Counting words in {filepath}...")
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()

    # 1. Remove comments
    content = re.sub(r'%.*$', '', content, flags=re.MULTILINE)

    # 2. Remove commands
    # This is a basic attempt to remove \command{...} or \command
    # It might not be perfect for all edge cases but should be a good approximation.
    content = re.sub(r'\[a-zA-Z]+\{[^}]*\}', '', content) # e.g., \section{...}, \usepackage{...}
    content = re.sub(r'\[a-zA-Z]+', '', content)           # e.g., \maketitle, \textbf

    # 3. Remove environments like \begin{...} and \end{...}
    content = re.sub(r'\\begin\{.*?\}', '', content)
    content = re.sub(r'\\end\{.*?\}', '', content)
    
    # 4. Remove anything inside $$ (math mode) or \[ \]
    content = re.sub(r'".*?"', '', content)
    content = re.sub(r'\[.*?\\]', '', content, flags=re.DOTALL) # re.DOTALL to match across newlines

    # 5. Replace multiple spaces/newlines with a single space
    content = re.sub(r'\s+', ' ', content).strip()

    # 6. Count words by splitting on whitespace
    words = content.split()
    return len(words)

if __name__ == "__main__":
    latex_file_path = os.path.join(os.path.dirname(__file__), '../results_task2/final_report_v2.tex')
    word_count = count_words_in_latex(latex_file_path)
    print(f"Estimated word count: {word_count}")
