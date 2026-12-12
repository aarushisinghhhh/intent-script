
import ast
import re


class CGenerator:
    def __init__(self):
        self.variables = {}

    def infer_type(self, expression):
        expression = expression.strip()

        if expression in ("TRUE", "FALSE"):
            return "bool"

        if expression.startswith("'") or expression.startswith('"'):
            return "char *"

        if any(op in expression for op in (
            "==", "!=", "<=", ">=", "<", ">"
        )):
            return "bool"

        if any(op in expression for op in ("+", "-", "*", "/")):
            return "double"

        try:
            value = ast.literal_eval(expression)
            if isinstance(value, bool):
                return "bool"
            if isinstance(value, (int, float)):
                return "double"
            if isinstance(value, str):
                return "char *"
        except (ValueError, SyntaxError):
            pass

        return self.variables.get(expression, "double")

    def convert_expression(self, expression):
        expression = expression.strip()

        if expression == "TRUE":
            return "true"
        if expression == "FALSE":
            return "false"

        if expression.startswith("'") or expression.startswith('"'):
            try:
                value = ast.literal_eval(expression)
                if isinstance(value, str):
                    return '"' + value.replace(
                        "\\", "\\\\"
                    ).replace('"', '\\"').replace(
                        "\n", "\\n"
                    ) + '"'
            except (ValueError, SyntaxError):
                pass

        return expression

    def generate(self, instructions):
        self.variables = {}

        # Discover variables and their types.
        for instruction in instructions:
            line = instruction.strip()

            match = re.match(r"^(\w+)\s*=\s*(.+)$", line)
            if match:
                name, expression = match.groups()
                self.variables[name] = self.infer_type(expression)

            elif line.startswith("IF_FALSE "):
                parts = line.split()
                if len(parts) >= 2:
                    self.variables.setdefault(parts[1], "bool")

        output = [
            "#include <stdio.h>",
            "#include <stdbool.h>",
            "",
            "int main(void) {",
        ]

        # Declare variables before executable statements.
        for name, data_type in self.variables.items():
            output.append(f"    {data_type} {name} = 0;")

        if self.variables:
            output.append("")

        for instruction in instructions:
            line = instruction.strip()

            if not line:
                continue

            match = re.match(r"^(\w+)\s*=\s*(.+)$", line)

            if match:
                name, expression = match.groups()
                expression = self.convert_expression(expression)
                output.append(f"    {name} = {expression};")

            elif line.startswith("PRINT "):
                value = self.convert_expression(line[6:])

                data_type = self.infer_type(line[6:])

                if data_type == "char *":
                    output.append(
                        f'    printf("%s\\n", {value});'
                    )
                elif data_type == "bool":
                    output.append(
                        f'    printf("%s\\n", {value} ? "TRUE" : "FALSE");'
                    )
                else:
                    output.append(
                        f'    printf("%g\\n", (double)({value}));'
                    )

            elif line.startswith("IF_FALSE "):
                parts = line.split()
                condition, label = parts[1], parts[3]
                output.append(
                    f"    if (!({condition})) goto {label};"
                )

            elif line.startswith("GOTO "):
                label = line.split()[1]
                output.append(f"    goto {label};")

            elif line.startswith("LABEL "):
                label = line.split()[1]
                output.append(f"{label}: ;")

            elif line.startswith("ACTION "):
                action = line[len("ACTION "):]
                output.append(
                    f"    /* IntentScript action: {action} */"
                )

            else:
                raise ValueError(
                    f"Unsupported IR instruction: {line}"
                )

        output.extend([
            "",
            "    return 0;",
            "}",
        ])

        return "\n".join(output)


if __name__ == "__main__":
    from parser.parser import parse
    from semantic.analyzer import SemanticAnalyzer
    from codegen.ir_generator import IRGenerator
    from codegen.optimizer import IROptimizer

    source = """
SET marks TO 10 + 20
SET total TO marks * 2
PRINT total
"""

    tree = parse(source)
    analyzer = SemanticAnalyzer()

    if analyzer.analyze(tree):
        ir = IRGenerator().generate(tree)
        optimized_ir = IROptimizer().optimize(ir)

        c_code = CGenerator().generate(optimized_ir)

        with open("output.c", "w", encoding="utf-8") as file:
            file.write(c_code)

        print("C code generated successfully: output.c")
        print("\nGenerated C code:\n")
        print(c_code)
