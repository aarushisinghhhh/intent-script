
import ast
import re


class IROptimizer:
    def __init__(self):
        self.constants = {}

    def get_constant(self, value):
        if value == "TRUE":
            return True, True

        if value == "FALSE":
            return True, False

        try:
            return True, ast.literal_eval(value)
        except (ValueError, SyntaxError):
            return False, None

    def format_value(self, value):
        if isinstance(value, bool):
            return "TRUE" if value else "FALSE"

        if isinstance(value, str):
            return repr(value)

        return str(value)

    def resolve(self, operand):
        if operand in self.constants:
            return self.format_value(self.constants[operand])

        return operand

    def calculate(self, left, operator, right):
        operations = {
            "+": lambda a, b: a + b,
            "-": lambda a, b: a - b,
            "*": lambda a, b: a * b,
            "/": lambda a, b: a / b,
            "==": lambda a, b: a == b,
            "!=": lambda a, b: a != b,
            "<": lambda a, b: a < b,
            ">": lambda a, b: a > b,
            "<=": lambda a, b: a <= b,
            ">=": lambda a, b: a >= b,
        }

        if operator not in operations:
            return False, None

        try:
            result = operations[operator](left, right)
            return True, result
        except (ArithmeticError, TypeError, ValueError):
            return False, None

    def optimize(self, instructions):
        self.constants = {}
        optimized = []

        pattern = re.compile(
            r"^(\w+)\s*=\s*(.*?)\s*"
            r"(==|!=|<=|>=|[+\-*/<>])\s*(.*?)$"
        )

        for instruction in instructions:
            line = instruction.strip()

            if (
                line.startswith("LABEL ")
                or line.startswith("GOTO ")
                or line.startswith("IF_FALSE ")
                or line.startswith("ACTION ")
            ):
                optimized.append(line)
                self.constants.clear()
                continue

            if line.startswith("PRINT "):
                value = line[6:].strip()
                optimized.append("PRINT " + self.resolve(value))
                continue

            if "=" not in line:
                optimized.append(line)
                continue

            variable, expression = line.split("=", 1)
            variable = variable.strip()
            expression = expression.strip()

            match = pattern.match(line)

            if match:
                _, left, operator, right = match.groups()
                left = self.resolve(left.strip())
                right = self.resolve(right.strip())

                left_is_constant, left_value = self.get_constant(left)
                right_is_constant, right_value = self.get_constant(right)

                if left_is_constant and right_is_constant:
                    success, result = self.calculate(
                        left_value, operator, right_value
                    )

                    if success:
                        self.constants[variable] = result
                        optimized.append(
                            f"{variable} = {self.format_value(result)}"
                        )
                        continue

                optimized.append(
                    f"{variable} = {left} {operator} {right}"
                )
                self.constants.pop(variable, None)
                continue

            resolved = self.resolve(expression)
            is_constant, value = self.get_constant(resolved)

            if is_constant:
                self.constants[variable] = value
                optimized.append(
                    f"{variable} = {self.format_value(value)}"
                )
            else:
                self.constants.pop(variable, None)
                optimized.append(f"{variable} = {resolved}")

        return optimized


if __name__ == "__main__":
    instructions = [
        "t1 = 10 + 20",
        "t2 = t1 * 2",
        "result = t2",
        "PRINT result",
    ]

    optimizer = IROptimizer()

    print("Original IR:")
    for instruction in instructions:
        print(instruction)

    optimized = optimizer.optimize(instructions)

    print("\nOptimized IR:")
    for instruction in optimized:
        print(instruction)
