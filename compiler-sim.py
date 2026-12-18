import tkinter as tk
from tkinter import ttk
from lexer import tokenize
from parser import Parser, format_ast
from semantic import SemanticAnalyzer, SemanticError, format_symbol_table
from codegen import ThreeAddressCodeGenerator, format_tac
from optimize import ACoptimizer
from test_cases import DEFAULT_CODE, TEST_CASES

class MainWindow(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Compiler Simulator")
        self.geometry("1400x950")
        self.create_widget()

    def run_lexer(self):
            try:
                raw_tokens = tokenize(self.code_input.get("1.0", tk.END))
                self.tokens = [(kind, val) for kind, val, _, _ in raw_tokens]
                self.token_lines = [line for _, _, line, _ in raw_tokens]
                self.token_lines.append(self.token_lines[-1] if self.token_lines else 1)
                formatted_output = "\n".join([f"<{kind}, {val}>  (line {line}, col {col})" for kind, val, line, col in raw_tokens]
        )
                self.display_output(formatted_output)
                print(formatted_output)
                self.buttons[1].config(state="normal")
                self.status.config(text="Current Status: Lexical Analysis Complete")
            except RuntimeError as e:
                 self.display_output(f"Lexer Error: {e}")
      
    def run_syntax(self):
        try:
            parser=Parser(self.tokens)
            self.ast, trace = parser.parse()
            trace_text = "\n".join(trace)
            tree_text = format_ast(self.ast)
            output_text = (
            "LL Syntax Analysis Succesful\n"
            "LL Trace:\n"
            f"{trace_text}\n\n"
            "Abstract Syntax Tree:\n"
            f"{tree_text}")
            print(output_text)
            self.display_output(output_text)
            self.status.config(text="Current Status: Syntax Analysis Complete")
            self.buttons[2].config(state="normal")
        except SyntaxError as e:
            self.display_output(f"Syntax Error: {e}")
    def run_semantic(self):
        try:
            analyzer = SemanticAnalyzer(self.ast)
            self.symbol_table, self.annotated_ast, logs = analyzer.analyze()

            sym_text = format_symbol_table(self.symbol_table)
            log_text = "\n".join(logs)
            tree_text = format_ast(self.annotated_ast)

            output_text = (
                "Semantic Analysis Passed\n\n"
                "Symbol Table:'\n"
                f"{sym_text}\n\n"
                "Semantic Verification Log:\n"
                f"{log_text}\n\n"
                "Annotated AST:\n"
                f"{tree_text}"
            )
            print(output_text)
            self.display_output(output_text)

            self.status.config(text="Current Status: Semantic Analysis Complete")
            self.buttons[3].config(state="normal")
        except SemanticError as e:
            self.display_output(f"Semantic Error: {e}")
    def run_codegen(self):
        try:
            generator = ThreeAddressCodeGenerator(self.annotated_ast)
            self.tac_instructions = generator.generate()
            tac_text = format_tac(self.tac_instructions)
            output_text = (
                "Three-Address Code (3AC) Generated:\n\n"
                f"{tac_text}"
            )
            print(output_text)
            self.display_output(output_text)
            self.status.config(text="Current Status: 3AC Generated")
            self.buttons[4].config(state="normal")
        except Exception as e:
            self.display_output(f"3AC Generation Error: {e}")

    def run_optimize(self):
        try:
            optimizer = ACoptimizer(self.tac_instructions)
            self.optimized_tac, passes = optimizer.optimize()
            before_text = format_tac(self.tac_instructions)
            after_text = format_tac(self.optimized_tac)
            passes_text = "\n".join(f"- {p}" for p in passes)
            output_text = (
                "3AC Optimization Complete\n\n"
                "Applied Optimizations:\n"
                f"{passes_text}\n\n"
                "Before Optimization:\n"
                f"{before_text}\n\n"
                "After Optimization:\n"
                f"{after_text}"
            )
            print(output_text)
            self.display_output(output_text)
            self.status.config(text="Current Status: 3AC Optimized")
        except Exception as e:
            self.display_output(f"Optimization Error: {e}")
              
    def display_output(self,text):
        self.output.config(state="normal")
        self.output.delete("1.0", tk.END)
        self.output.insert(tk.END, text)
        self.output.config(state="disabled")

    def reset_defaults(self):
        self.status.config(text="Current Status: Plain Code")
        self.code_input.delete("1.0", tk.END)
        self.code_input.insert("1.0",DEFAULT_CODE)
        self.output.config(state="normal")
        self.output.delete("1.0", tk.END)
        self.output.config(state="disabled")
        self.test_selector.set(next(iter(TEST_CASES)))
        self.load_test_case(DEFAULT_CODE)
        for i in range(len(self.buttons)):
            if i !=0:
                self.buttons[i].config(state="disabled")

    def load_test_case(self, snippet=None):
        code = snippet if snippet is not None else TEST_CASES.get(self.test_selector.get(), DEFAULT_CODE)
        self.status.config(text="Current Status: Plain Code")
        self.code_input.delete("1.0", tk.END)
        self.code_input.insert("1.0", code)
        self.display_output("")
        for i, btn in enumerate(self.buttons):
            if i != 0:
                btn.config(state="disabled")

    def create_widget(self):
        self.status= tk.Label(self, font=("Arial",15,"normal"), text="Current Status: Plain Code")
        self.status.pack()
        self.left= tk.Frame(self, width=750)
        self.left.pack(pady=20,padx=20, fill="both", expand="true", side="left")
        self.left.pack_propagate(False)
        ttk.Label(self.left,font=("Arial",15,"normal"), text="Select Preset:").pack(fill="x")
        self.test_selector=ttk.Combobox(self.left,font=("Arial",15,"normal"), values=list(TEST_CASES.keys()))
        self.test_selector.set(next(iter(TEST_CASES)))
        self.test_selector.pack( fill="x", expand=True)
        self.test_selector.bind("<<ComboboxSelected>>", lambda event: self.load_test_case())
        self.option_add("*TCombobox*Listbox.font", ("Arial", 15))
        self.code_input=tk.Text(self.left, font=("Consolas",15,"normal") )
        self.code_input.pack(fill="both", expand="true", pady=5 )
        self.code_input.insert("1.0", DEFAULT_CODE)
        tk.Button(self.left, text="Clear Text" ,command=lambda: self.code_input.delete("1.0",tk.END)).pack(fill="x",pady=5)
        tk.Button(self.left, text="Reset to Default", command=self.reset_defaults).pack(fill="x",pady=5)

        self.right= tk.Frame(self,width=650)
        self.right.pack(pady=20,padx=20,fill="both", expand="true", side="right")

        ttk.Label(self.right, font=("Arial",15,"normal"), text="Output: ").pack(fill="x",pady=5)
        self.output=tk.Text(self.right, height=30, font=("Consolas",12,"normal"))
        
        self.output.pack(fill="both",expand="true", pady=5)
        self.output.config(state="disabled")

        stages=[
            ("Run Lexer", self.run_lexer),
            ("Run Syntax Analysis",self.run_syntax), 
            ("Run Semantic Analysis", self.run_semantic),
            ("Intermediate code generation (3AC)", self.run_codegen),
            ("Intermediate code optimization", self.run_optimize)
        ]

        self.buttons=[]
        for i, (text,cmnd) in enumerate(stages):
                state = "normal" if i == 0 else "disabled"
                btn = tk.Button(self.right, text=text, state=state, command=cmnd)
                btn.pack(fill="x", pady=5, expand="true")
                self.buttons.append(btn)


if __name__=="__main__":
    app=MainWindow()
    app.mainloop()