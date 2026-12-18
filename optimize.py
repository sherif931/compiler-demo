import copy


class ACoptimizer:
    def __init__(self, instructions):
        self.original = copy.deepcopy(instructions)
        self.optimized = []
        self.applied_passes = []

    def optimize(self):
        self.applied_passes = []
        code = copy.deepcopy(self.original)

        code, folded_count = self._constant_folding(code)
        if folded_count > 0:
            self.applied_passes.append(
                f"Constant Folding ({folded_count} constant expression(s) evaluated)"
            )

        code, prop_count = self._constant_propagation(code)
        if prop_count > 0:
            self.applied_passes.append(
                f"Constant Propagation ({prop_count} constant reference(s) substituted)"
            )

        code, folded_after_prop = self._constant_folding(code)
        if folded_after_prop > 0:
            self.applied_passes.append(
                f"Secondary Constant Folding ({folded_after_prop} expression(s) folded)"
            )

        code, dead_count = self._dead_temp_elimination(code)
        if dead_count > 0:
            self.applied_passes.append(
                f"Dead-Code Elimination ({dead_count} unused temporary instruction(s) removed)"
            )

        if not self.applied_passes:
            self.applied_passes.append("No reducible 3AC patterns detected (code already minimal).")

        self.optimized = code
        return self.optimized, self.applied_passes

    @staticmethod
    def _is_number(token):
        if token is None or not isinstance(token, str):
            return False
        try:
            float(token)
            return True
        except ValueError:
            return False

    @staticmethod
    def _parse_num(token):
        return float(token) if "." in token else int(token)

    @staticmethod
    def _format_num(val, preserve_float=False):
        if preserve_float or isinstance(val, float):
            return str(float(val))
        return str(int(val))

    def _eval_binary(self, op, a_str, b_str):
        a = self._parse_num(a_str)
        b = self._parse_num(b_str)
        is_float = isinstance(a, float) or isinstance(b, float)

        if op == "+":
            return self._format_num(a + b, is_float)
        if op == "-":
            return self._format_num(a - b, is_float)
        if op == "*":
            return self._format_num(a * b, is_float)
        if op == "/":
            if b == 0:
                return None
            res = a / b if is_float else int(a / b)
            return self._format_num(res, is_float)
        if op == "<":
            return "1" if a < b else "0"
        if op == ">":
            return "1" if a > b else "0"
        if op == "<=":
            return "1" if a <= b else "0"
        if op == ">=":
            return "1" if a >= b else "0"
        if op == "==":
            return "1" if a == b else "0"
        if op == "!=":
            return "1" if a != b else "0"
        return None

    def _constant_folding(self, code):
        folded = 0
        new_code = []
        binary_ops = {"+", "-", "*", "/", "<", ">", "<=", ">=", "==", "!="}

        for instr in code:
            op = instr["op"]
            a1 = instr["arg1"]
            a2 = instr["arg2"]
            res = instr["result"]

            if op in binary_ops and self._is_number(a1) and self._is_number(a2):
                val = self._eval_binary(op, a1, a2)
                if val is not None:
                    new_code.append({
                        "op": "=",
                        "arg1": val,
                        "arg2": None,
                        "result": res,
                        "text": f"{res} = {val}",
                    })
                    folded += 1
                    continue

            new_code.append(instr)
        return new_code, folded

    def _constant_propagation(self, code):

        const_map = {}
        propagated = 0
        new_code = []

        for instr in code:
            op = instr["op"]

            if op in ("LABEL", "GOTO", "IF_FALSE", "FUNC_BEGIN", "FUNC_END"):
                if op == "IF_FALSE" and instr["arg1"] in const_map:
                    val = const_map[instr["arg1"]]
                    instr = dict(instr)
                    instr["arg1"] = val
                    instr["text"] = f"ifFalse {val} goto {instr['result']}"
                    propagated += 1
                const_map.clear()
                new_code.append(instr)
                continue

            updated = dict(instr)
            a1 = updated["arg1"]
            a2 = updated["arg2"]

            if op != "DECLARE":
                if a1 in const_map:
                    updated["arg1"] = const_map[a1]
                    propagated += 1
                if a2 in const_map:
                    updated["arg2"] = const_map[a2]
                    propagated += 1

            if updated["arg1"] != instr["arg1"] or updated["arg2"] != instr["arg2"]:
                if op == "=":
                    updated["text"] = f"{updated['result']} = {updated['arg1']}"
                elif op == "PRINT":
                    updated["text"] = f"print {updated['arg1']}"
                elif op == "RETURN":
                    updated["text"] = f"return {updated['arg1']}"
                elif updated["arg2"] is not None:
                    updated["text"] = f"{updated['result']} = {updated['arg1']} {op} {updated['arg2']}"

            target = updated["result"]
            if op == "=" and target:
                if self._is_number(updated["arg1"]):
                    const_map[target] = updated["arg1"]
                else:
                    const_map.pop(target, None)
            elif target and op not in ("GOTO", "IF_FALSE", "LABEL"):
                const_map.pop(target, None)

            new_code.append(updated)

        return new_code, propagated

    def _dead_temp_elimination(self, code):
        used = set()
        for instr in code:
            if instr["op"] != "DECLARE":
                if instr["arg1"]:
                    used.add(instr["arg1"])
                if instr["arg2"]:
                    used.add(instr["arg2"])

        removed = 0
        new_code = []
        for instr in code:
            res = instr["result"]
            if (
                res
                and isinstance(res, str)
                and res.startswith("t")
                and res[1:].isdigit()
                and res not in used
            ):
                removed += 1
                continue
            new_code.append(instr)

        return new_code, removed