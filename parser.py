class Parser:
    def __init__(self,tokens):
        self.tokens =[self._to_terminal(kind,val) for kind,val in tokens]
        self.tokens.append(('$', '$'))
        self.pos = 0
        self.trace = []

        self.table={
        ('Program', 'int'): ['int', 'main', '(', ')', '{', 'StmtList', '}'],
        ('StmtList', 'int'): ['Stmt', 'StmtList'],
        ('StmtList', 'float'): ['Stmt', 'StmtList'],
        ('StmtList', 'id'): ['Stmt', 'StmtList'],
        ('StmtList', 'if'): ['Stmt', 'StmtList'],
        ('StmtList', 'print'): ['Stmt', 'StmtList'],
        ('StmtList', 'return'): ['Stmt', 'StmtList'],
        ('StmtList', '}'): [], 
        ('Stmt', 'int'): ['Type', 'id', ';'],
        ('Stmt', 'float'): ['Type', 'id', ';'],
        ('Stmt', 'id'): ['id', '=', 'Expr', ';'],
        ('Stmt', 'if'): [
            'if',
            '(',
            'Cond',
            ')',
            '{',
            'StmtList',
            '}',
            'ElsePart',
        ],
        ('Stmt', 'print'): ['print', '(', 'Expr', ')', ';'],
        ('Stmt', 'return'): ['return', 'Expr', ';'],
        ('ElsePart', 'else'): ['else', '{', 'StmtList', '}'],
        ('ElsePart', 'int'): [], 
        ('ElsePart', 'float'): [], 
        ('ElsePart', 'id'): [], 
        ('ElsePart', 'if'): [], 
        ('ElsePart', 'print'): [],  
        ('ElsePart', 'return'): [], 
        ('ElsePart', '}'): [], 
        ('Type', 'int'): ['int'],
        ('Type', 'float'): ['float'],
        ('Cond', 'number'): ['Expr', 'compare_op', 'Expr'],
        ('Cond', 'id'): ['Expr', 'compare_op', 'Expr'],
        ('Cond', '('): ['Expr', 'compare_op', 'Expr'],
        ('Expr', 'number'): ['Term', 'ExprPrime'],
        ('Expr', 'id'): ['Term', 'ExprPrime'],
        ('Expr', '('): ['Term', 'ExprPrime'],
        ('ExprPrime', '+'): ['+', 'Term', 'ExprPrime'],
        ('ExprPrime', '-'): ['-', 'Term', 'ExprPrime'],
        ('ExprPrime', ';'): [], 
        ('ExprPrime', ')'): [], 
        ('ExprPrime', 'compare_op'): [], 
        ('Term', 'number'): ['Factor', 'TermPrime'],
        ('Term', 'id'): ['Factor', 'TermPrime'],
        ('Term', '('): ['Factor', 'TermPrime'],
        ('TermPrime', '*'): ['*', 'Factor', 'TermPrime'],
        ('TermPrime', '/'): ['/', 'Factor', 'TermPrime'],
        ('TermPrime', '+'): [], 
        ('TermPrime', '-'): [], 
        ('TermPrime', ';'): [], 
        ('TermPrime', ')'): [], 
        ('TermPrime', 'compare_op'): [],  
        ('Factor', 'number'): ['number'],
        ('Factor', 'id'): ['id'],
        ('Factor', '('): ['(', 'Expr', ')'],
    }

    def _to_terminal(self, kind, val):
        if kind == 'KEYWORD':
            return (val, val) 
        elif kind == 'ID':
            return ('main', 'main') if val == 'main' else ('id', val)
        elif kind == 'NUMBER':
            return ('number', val)
        elif kind == 'COMPARE_OP':  
            return ('compare_op', val)
        elif kind in ('ASSIGN', 'OP', 'DELIMITER'):
            return (val, val)  
        return (kind, val)

    def parse(self):
        stack=['$','Program']
        self.pos = 0
        self.trace = []

        while stack:
            top =stack.pop()
            token_current,actual_val=self.tokens[self.pos]
            if top=="$" and token_current=="$":
                self.trace.append("Stack: [$] | Input: [$] -> ACCEPT")
                break

            if top not in {k[0] for k in self.table.keys()}:
                if top == token_current:
                    self.trace.append(f'Match {actual_val}')
                    self.pos +=1
                else:
                    raise SyntaxError(f"Syntax Error: Expected '{top}', but got '{actual_val}' at token index {self.pos}")

            else:
                production = self.table.get((top, token_current))
                if production is None:
                    raise SyntaxError(
                    f'LL Parser Table Error: No rule for [{top}, {token_current}] at token {actual_val}')
                rhs = ' '.join(production) if production else 'ε'
                self.trace.append(f'Expand: {top} -> {rhs}')
                for symbol in reversed(production):
                    stack.append(symbol)

        ast = self._build_ast()
        return ast, self.trace

    def _build_ast(self):
        idx = 5 

        def parse_stmts():
            nonlocal idx
            stmts = []
            while self.tokens[idx][0] not in ('}', '$'):
                term, val = self.tokens[idx]

                if term in ('int', 'float'):
                    vtype = val
                    vname = self.tokens[idx + 1][1]
                    idx += 3 
                    stmts.append({'type': 'VarDecl', 'var_type': vtype, 'name': vname})

                elif term == 'id':
                    vname = val
                    idx += 2 
                    expr = parse_expr()
                    idx += 1  # skip ';'
                    stmts.append({'type': 'Assign', 'target': vname, 'value': expr})

                elif term == 'if':
                    idx += 2  
                    left = parse_expr()
                    op = self.tokens[idx][1]
                    idx += 1
                    right = parse_expr()
                    idx += 2 
                    body = parse_stmts()
                    idx += 1  

                    else_body = []
                    if self.tokens[idx][0] == 'else':
                        idx += 2  
                        else_body = parse_stmts()
                        idx += 1 

                    stmts.append({
                        'type': 'IfStmt',
                        'condition': {
                            'type': 'Condition',
                            'op': op,
                            'left': left,
                            'right': right,
                        },
                        'body': body,
                        'else_body': else_body,
                    })

                elif term == 'print':
                    idx += 2  
                    expr = parse_expr()
                    idx += 2
                    stmts.append({'type': 'PrintStmt', 'expr': expr})

                elif term == 'return':
                    idx += 1  
                    expr = parse_expr()
                    idx += 1 
                    stmts.append({'type': 'ReturnStmt', 'expr': expr})

            return stmts    

        def parse_expr():
            nonlocal idx
            node = parse_term()
            while self.tokens[idx][0] in ('+', '-'):
                op = self.tokens[idx][1]
                idx += 1
                right = parse_term()
                node = {'type': 'BinaryOp', 'op': op, 'left': node, 'right': right}
            return node

        def parse_term():
            nonlocal idx
            node = parse_factor()
            while self.tokens[idx][0] in ('*', '/'):
                op = self.tokens[idx][1]
                idx += 1
                right = parse_factor()
                node = {'type': 'BinaryOp', 'op': op, 'left': node, 'right': right}
            return node

        def parse_factor():
            nonlocal idx
            term, val = self.tokens[idx]
            if term == 'number':
                idx += 1
                return {'type': 'Number', 'value': val}
            elif term == 'id':
                idx += 1
                return {'type': 'Identifier', 'name': val}
            elif term == '(':
                idx += 1
                node = parse_expr()
                idx += 1  # skip ')'
                return node

        return {'type': 'Program', 'name': 'main', 'body': parse_stmts()}


def format_ast(node, indent=0):
  pad = '  ' * indent
  if isinstance(node, dict):
    node_type = node.get('type', 'Node')
    lines = [f'{pad}└── {node_type}']
    for k, v in node.items():
      if k == 'type':
        continue
      if isinstance(v, (dict, list)):
        lines.append(f'{pad}    {k}:')
        lines.append(format_ast(v, indent + 2))
      else:
        lines.append(f'{pad}    {k}: {v}')
    return '\n'.join(lines)
  elif isinstance(node, list):
    return '\n'.join(format_ast(item, indent) for item in node)
  return f'{pad}{node}'