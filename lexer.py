import re

def tokenize(source_code):
    tokens=[]
    line = 1
    line_start = 0
    token_conversion=[
        ('KEYWORD', r'\b(int|float|if|else|print|return)\b'),
        ('NUMBER', r'\d+(\.\d*)?'),
        ('COMPARE_OP', r'==|!=|<=|>=|<|>'),
        ('ASSIGN', r'='),
        ('ID', r'[A-Za-z_][A-Za-z0-9_]*'),
        ('OP', r'[+\-*/]'),
        ('DELIMITER', r'[(){};]'), 
        ('SKIP', r'[ \t\n]+'),
        ('MISMATCH', r'.'),]
    tok_regex = '|'.join(
    f'(?P<{pair[0]}>{pair[1]})' for pair in token_conversion
    )
    for object in re.finditer(tok_regex, source_code):
        kind = object.lastgroup
        value = object.group()
        col = object.start() - line_start + 1
        if kind == 'SKIP':
            newlines = value.count("\n")
            if newlines:
                line += newlines
                line_start = object.end() - (len(value) - value.rfind("\n") - 1)
            continue
        elif kind == 'MISMATCH':
            raise RuntimeError(f'Unexpected character: {value!r}')
        tokens.append((kind, value,line,col))

    return tokens