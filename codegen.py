
class ThreeAddressCodeGenerator:
    def __init__(self, annotated_ast):
        self.ast = annotated_ast
        self.instructions = []
        self.temp_counter = 0
        self.label_counter = 0

    def _new_temp(self):
        self.temp_counter += 1
        return f"t{self.temp_counter}"

    def _new_label(self):
        self.label_counter += 1
        return f"L{self.label_counter}"

    def _emit(self, op, arg1=None, arg2=None, result=None, text=""):
        self.instructions.append({
            "op": op,
            "arg1": arg1,
            "arg2": arg2,
            "result": result,
            "text": text,
        })

    def generate(self):
        self.instructions = []
        self.temp_counter = 0
        self.label_counter = 0

        if not self.ast or self.ast.get("type") != "Program":
            raise ValueError("Invalid AST: Expected Program root node.")

        func_name = self.ast.get("name", "main")
        self._emit("FUNC_BEGIN", arg1=func_name, text=f"{func_name}:")
        self._gen_statements(self.ast.get("body", []))
        self._emit("FUNC_END", arg1=func_name, text=f"end {func_name}")

        return self.instructions

    def _gen_statements(self, stmts):
        for stmt in stmts:
            stype = stmt["type"]

            if stype == "VarDecl":
                vtype = stmt["var_type"]
                name = stmt["name"]
                self._emit("DECLARE", arg1=vtype, result=name, text=f"declare {vtype} {name}")

            elif stype == "Assign":
                target = stmt["target"]
                rhs_val = self._gen_expr(stmt["value"])
                self._emit("=", arg1=rhs_val, result=target, text=f"{target} = {rhs_val}")

            elif stype == "IfStmt":
                cond = stmt["condition"]
                left_val = self._gen_expr(cond["left"])
                right_val = self._gen_expr(cond["right"])
                cond_temp = self._new_temp()
                op = cond["op"]

                self._emit(
                    op,
                    arg1=left_val,
                    arg2=right_val,
                    result=cond_temp,
                    text=f"{cond_temp} = {left_val} {op} {right_val}",
                )

                else_body = stmt.get("else_body", [])
                if else_body:
                    label_else = self._new_label()
                    label_end = self._new_label()
                    self._emit(
                        "IF_FALSE",
                        arg1=cond_temp,
                        result=label_else,
                        text=f"ifFalse {cond_temp} goto {label_else}",
                    )
                    self._gen_statements(stmt.get("body", []))
                    self._emit("GOTO", result=label_end, text=f"goto {label_end}")
                    self._emit("LABEL", result=label_else, text=f"{label_else}:")
                    self._gen_statements(else_body)
                    self._emit("LABEL", result=label_end, text=f"{label_end}:")
                else:
                    label_end = self._new_label()
                    self._emit(
                        "IF_FALSE",
                        arg1=cond_temp,
                        result=label_end,
                        text=f"ifFalse {cond_temp} goto {label_end}",
                    )
                    self._gen_statements(stmt.get("body", []))
                    self._emit("LABEL", result=label_end, text=f"{label_end}:")

            elif stype == "PrintStmt":
                val = self._gen_expr(stmt["expr"])
                self._emit("PRINT", arg1=val, text=f"print {val}")

            elif stype == "ReturnStmt":
                val = self._gen_expr(stmt["expr"])
                self._emit("RETURN", arg1=val, text=f"return {val}")

    def _gen_expr(self, expr):
        etype = expr["type"]

        if etype == "Number":
            return expr["value"]

        if etype == "Identifier":
            return expr["name"]

        if etype == "BinaryOp":
            left_val = self._gen_expr(expr["left"])
            right_val = self._gen_expr(expr["right"])
            temp = self._new_temp()
            op = expr["op"]
            self._emit(
                op,
                arg1=left_val,
                arg2=right_val,
                result=temp,
                text=f"{temp} = {left_val} {op} {right_val}",
            )
            return temp

        raise ValueError(f"Unsupported expression node in 3AC generator: {etype}")


def format_tac(instructions):
    if not instructions:
        return "(No 3AC instructions generated)"

    lines = []
    idx = 1
    for instr in instructions:
        op = instr["op"]
        if op in ("FUNC_BEGIN", "FUNC_END", "LABEL"):
            lines.append(instr["text"])
        else:
            lines.append(f"  {idx:02d}: {instr['text']}")
            idx += 1
    return "\n".join(lines)