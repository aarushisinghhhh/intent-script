
EXPRESSION_PRECEDENCE = {
    "==": 1,
    "!=": 1,
    "<": 1,
    ">": 1,
    "<=": 1,
    ">=": 1,
    "+": 2,
    "-": 2,
    "*": 3,
    "/": 3,
}

SUPPORTED_ACTIONS = {
    "SEND_WARNING",
    "SEND_REMINDER",
    "CREATE_TASK",
    "TURN_ON",
    "TURN_OFF",
}


def expression_to_source(expression, parent_precedence=0):
    expression_type = expression.get("type")

    if expression_type == "literal":
        value = expression["value"]

        if isinstance(value, bool):
            return "TRUE" if value else "FALSE"

        if isinstance(value, (int, float)):
            return str(value)

        if isinstance(value, str):
            escaped = value.replace("\\", "\\\\").replace('"', '\\"')
            return f'"{escaped}"'

        raise ValueError("Unsupported literal value.")

    if expression_type == "variable":
        name = expression["name"]

        if not isinstance(name, str) or not name.isidentifier():
            raise ValueError(f"Invalid variable name: {name!r}")

        return name

    if expression_type == "binary":
        operator = expression["operator"]

        if operator not in EXPRESSION_PRECEDENCE:
            raise ValueError(f"Unsupported operator: {operator}")

        precedence = EXPRESSION_PRECEDENCE[operator]
        left_expression = expression["left"]
        right_expression = expression["right"]

        left = expression_to_source(
            left_expression, precedence
        )
        right = expression_to_source(
            right_expression, precedence + 1
        )

        # Parentheses are not supported by the current parser.
        # Reject expressions that would need parentheses to
        # preserve their meaning.
        if (
            left_expression.get("type") == "binary"
            and EXPRESSION_PRECEDENCE[
                left_expression["operator"]
            ] < precedence
        ):
            raise ValueError(
                "This expression needs parentheses, but the "
                "current IntentScript parser does not support them."
            )

        if (
            right_expression.get("type") == "binary"
            and EXPRESSION_PRECEDENCE[
                right_expression["operator"]
            ] <= precedence
        ):
            raise ValueError(
                "This expression needs parentheses, but the "
                "current IntentScript parser does not support them."
            )

        return f"({left} {operator} {right})"

    raise ValueError(
        f"Unsupported expression type: {expression_type}"
    )


def json_to_source(data):
    statements = data.get("statements")

    if not isinstance(statements, list):
        raise ValueError("'statements' must be a list.")

    source_lines = []
    convert_statements(statements, source_lines, 0)

    return "\n".join(source_lines) + ("\n" if source_lines else "")


def convert_statements(statements, source_lines, indentation):
    prefix = "    " * indentation

    for statement in statements:
        if not isinstance(statement, dict):
            raise ValueError("Each statement must be a JSON object.")

        statement_type = statement.get("type")

        if statement_type == "SET":
            name = statement["name"]

            if not isinstance(name, str) or not name.isidentifier():
                raise ValueError(f"Invalid variable name: {name!r}")

            expression = expression_to_source(statement["expression"])
            source_lines.append(
                f"{prefix}SET {name} TO {expression}"
            )

        elif statement_type == "PRINT":
            expression = expression_to_source(
                statement["expression"]
            )
            source_lines.append(f"{prefix}PRINT {expression}")

        elif statement_type == "ACTION":
            name = statement["name"]
            target = statement["target"]

            if name not in SUPPORTED_ACTIONS:
                raise ValueError(f"Unsupported action: {name}")

            if not isinstance(target, str) or not target.isidentifier():
                raise ValueError(f"Invalid action target: {target!r}")

            source_lines.append(
                f"{prefix}ACTION {name} {target}"
            )

        elif statement_type == "IF":
            condition = expression_to_source(
                statement["condition"]
            )

            then_body = statement.get("then", [])
            else_body = statement.get("else", [])

            if not isinstance(then_body, list):
                raise ValueError("'then' must be a list.")

            if not isinstance(else_body, list):
                raise ValueError("'else' must be a list.")

            source_lines.append(f"{prefix}IF {condition} THEN")

            convert_statements(
                then_body, source_lines, indentation + 1
            )

            if else_body:
                source_lines.append(f"{prefix}ELSE")
                convert_statements(
                    else_body, source_lines, indentation + 1
                )

            source_lines.append(f"{prefix}END")

        else:
            raise ValueError(
                f"Unsupported statement type: {statement_type}"
            )
