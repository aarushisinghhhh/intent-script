
from ast_nodes.nodes import (
    Program,
    Assignment,
    PrintStatement,
    IfStatement,
    ActionCall,
    BinaryExpression,
    Literal,
    Identifier,
)


class IRGenerator:
    def __init__(self):
        self.instructions = []
        self.temp_count = 0
        self.label_count = 0

    def new_temp(self):
        self.temp_count += 1
        return f"t{self.temp_count}"

    def new_label(self):
        self.label_count += 1
        return f"L{self.label_count}"

    def generate(self, program):
        if not isinstance(program, Program):
            raise TypeError("Expected a Program AST")

        self.instructions = []
        self.temp_count = 0
        self.label_count = 0

        for statement in program.statements:
            self.generate_statement(statement)

        return self.instructions

    def format_literal(self, value):
        if isinstance(value, bool):
            return "TRUE" if value else "FALSE"

        if isinstance(value, str):
            if value.upper() in ("TRUE", "FALSE"):
                return value.upper()
            return repr(value)

        return str(value)

    def generate_expression(self, expression):
        if isinstance(expression, Literal):
            return self.format_literal(expression.value)

        if isinstance(expression, Identifier):
            return expression.name

        if isinstance(expression, BinaryExpression):
            left = self.generate_expression(expression.left)
            right = self.generate_expression(expression.right)

            operators = {
                "PLUS": "+",
                "MINUS": "-",
                "MULTIPLY": "*",
                "DIVIDE": "/",
                "EQUAL": "==",
                "NOT_EQUAL": "!=",
                "LESS_THAN": "<",
                "GREATER_THAN": ">",
                "LESS_EQUAL": "<=",
                "GREATER_EQUAL": ">=",
            }

            operator = operators.get(expression.operator)

            if operator is None:
                raise ValueError(
                    f"Unknown operator: {expression.operator}"
                )

            temp = self.new_temp()
            self.instructions.append(
                f"{temp} = {left} {operator} {right}"
            )
            return temp

        raise ValueError(
            "Unsupported expression: "
            + type(expression).__name__
        )

    def generate_statement(self, statement):
        if isinstance(statement, Assignment):
            value = self.generate_expression(
                statement.expression
            )
            self.instructions.append(
                f"{statement.name} = {value}"
            )

        elif isinstance(statement, PrintStatement):
            value = self.generate_expression(
                statement.expression
            )
            self.instructions.append(f"PRINT {value}")

        elif isinstance(statement, ActionCall):
            self.instructions.append(
                f"ACTION {statement.name} {statement.target}"
            )

        elif isinstance(statement, IfStatement):
            condition = self.generate_expression(
                statement.condition
            )

            else_label = self.new_label()
            end_label = self.new_label()

            self.instructions.append(
                f"IF_FALSE {condition} GOTO {else_label}"
            )

            for child in statement.then_body:
                self.generate_statement(child)

            self.instructions.append(f"GOTO {end_label}")
            self.instructions.append(f"LABEL {else_label}")

            for child in statement.else_body:
                self.generate_statement(child)

            self.instructions.append(f"LABEL {end_label}")

        else:
            raise ValueError(
                "Unsupported statement: "
                + type(statement).__name__
            )


if __name__ == "__main__":
    from parser.parser import parse

    source = """
SET marks TO 80 + 10
PRINT marks
"""

    tree = parse(source)
    generator = IRGenerator()

    print("Intermediate Representation:")
    for instruction in generator.generate(tree):
        print(instruction)
