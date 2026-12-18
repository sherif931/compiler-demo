import copy


class SemanticError(Exception):
  pass


class SemanticAnalyzer:

  def __init__(self, ast):
    self.ast = copy.deepcopy(ast)  
    self.symbol_table = {}
    self.logs = [] 

  def analyze(self):
    if not self.ast or self.ast.get('type') != 'Program':
      raise SemanticError('Invalid AST: Missing Program root.')

    self.logs.append(f"Entering scope: '{self.ast['name']}'")
    self._analyze_statements(self.ast['body'], scope='main')
    self.logs.append('Semantic Analysis completed with 0 errors.')

    return self.symbol_table, self.ast, self.logs

  def _analyze_statements(self, stmts, scope):
    for stmt in stmts:
      stype = stmt['type']

      if stype == 'VarDecl':
        name = stmt['name']
        vtype = stmt['var_type']

        if name in self.symbol_table:
          raise SemanticError(
              f"Variable '{name}' is already declared as"
              f" '{self.symbol_table[name]['type']}'."
          )

        self.symbol_table[name] = {
            'type': vtype,
            'scope': scope,
            'initialized': False,
        }
        stmt['inferred_type'] = vtype
        self.logs.append(f"Declared '{name}' ({vtype}) in scope '{scope}'")

      elif stype == 'Assign':
        target = stmt['target']
        if target not in self.symbol_table:
          raise SemanticError(f"Variable '{target}' used before declaration.")

        expected_type = self.symbol_table[target]['type']
        expr_type = self._analyze_expr(stmt['value'])

        if expected_type == 'int' and expr_type == 'float':
          raise SemanticError(
              f"Type Mismatch: Cannot assign 'float' expression to 'int'"
              f" variable '{target}'."
          )

        self.symbol_table[target]['initialized'] = True
        stmt['inferred_type'] = expected_type
        self.logs.append(
            f"Verified assignment: '{target}' ({expected_type}) = <{expr_type}>"
        )

      elif stype == 'IfStmt':
        cond = stmt['condition']
        left_type = self._analyze_expr(cond['left'])
        right_type = self._analyze_expr(cond['right'])
        cond['inferred_type'] = 'bool'
        self.logs.append(
            f"Verified condition: <{left_type}> {cond['op']} <{right_type}>"
        )

        self._analyze_statements(stmt['body'], scope='if_block')
        if stmt.get('else_body'):
          self._analyze_statements(stmt['else_body'], scope='else_block')

      elif stype == 'PrintStmt':
        expr_type = self._analyze_expr(stmt['expr'])
        stmt['inferred_type'] = expr_type
        self.logs.append(f'Verified print(<{expr_type}>)')

      elif stype == 'ReturnStmt':
        expr_type = self._analyze_expr(stmt['expr'])
        if expr_type != 'int':
          raise SemanticError(
              f"Return Type Error: 'main()' expects 'int', got '{expr_type}'."
          )
        stmt['inferred_type'] = expr_type
        self.logs.append(f'Verified return(<{expr_type}>)')

  def _analyze_expr(self, expr):
    """Infers the data type of an expression and annotates the AST node."""
    etype = expr['type']

    if etype == 'Number':
      inferred = 'float' if '.' in expr['value'] else 'int'
      expr['inferred_type'] = inferred
      return inferred

    elif etype == 'Identifier':
      name = expr['name']
      if name not in self.symbol_table:
        raise SemanticError(f"Undeclared variable '{name}' in expression.")
      if not self.symbol_table[name]['initialized']:
        raise SemanticError(
            f"Uninitialized variable '{name}' used before assignment."
        )

      inferred = self.symbol_table[name]['type']
      expr['inferred_type'] = inferred
      return inferred

    elif etype == 'BinaryOp':
      left_type = self._analyze_expr(expr['left'])
      right_type = self._analyze_expr(expr['right'])

      inferred = (
          'float' if ('float' in (left_type, right_type)) else 'int'
      )
      expr['inferred_type'] = inferred
      return inferred

    raise SemanticError(f'Unknown expression node: {etype}')


def format_symbol_table(symbol_table):
  """Formats the symbol table into a clean text table for the GUI."""
  if not symbol_table:
    return '(No variables declared)'

  header = (
      f"{'Name':<12} | {'Type':<8} | {'Scope':<10} | {'Initialized':<12}"
  )
  divider = '-' * len(header)
  rows = [header, divider]

  for name, info in symbol_table.items():
    rows.append(
        f"{name:<12} | {info['type']:<8} | {info['scope']:<10} |"
        f" {str(info['initialized']):<12}"
    )

  return '\n'.join(rows)