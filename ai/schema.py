
import json


ALLOWED_STATEMENT_TYPES = {
    "SET",
    "PRINT",
    "ACTION",
    "IF"
}

ALLOWED_OPERATORS = {
    "+", "-", "*", "/",
    "==", "!=", "<", ">", "<=", ">="
}

ALLOWED_ACTIONS = {
    "SEND_WARNING"
}


def validate_expression(expression):
    if not isinstance(expression, dict):
        raise ValueError("Expression must be a JSON object.")

    expression_type = expression.get("type")

    if expression_type == "literal":
        if not isinstance(
            expression.get("value"),
            (int, float, str, bool)
        ):
            raise ValueError("Invalid literal value.")

    elif expression_type == "variable":
        name = expression.get("name")

        if not isinstance(name, str) or not name.isidentifier():
            raise ValueError("Invalid variable name.")

    elif expression_type == "binary":
        operator = expression.get("operator")

        if operator not in ALLOWED_OPERATORS:
            raise ValueError(f"Unsupported operator: {operator}")

        validate_expression(expression.get("left"))
        validate_expression(expression.get("right"))

    else:
        raise ValueError(
            f"Unsupported expression type: {expression_type}"
        )


def validate_statement(statement):
    if not isinstance(statement, dict):
        raise ValueError("Statement must be a JSON object.")

    statement_type = statement.get("type")

    if statement_type not in ALLOWED_STATEMENT_TYPES:
        raise ValueError(
            f"Unsupported statement type: {statement_type}"
        )

    if statement_type == "SET":
        name = statement.get("name")

        if not isinstance(name, str) or not name.isidentifier():
            raise ValueError("Invalid variable name.")

        validate_expression(statement.get("expression"))

    elif statement_type == "PRINT":
        validate_expression(statement.get("expression"))

    elif statement_type == "ACTION":
        action = statement.get("name")

        if action not in ALLOWED_ACTIONS:
            raise ValueError(f"Unsupported action: {action}")

        target = statement.get("target")

        if not isinstance(target, str) or not target.isidentifier():
            raise ValueError("Invalid action target.")

    elif statement_type == "IF":
        validate_expression(statement.get("condition"))

        for child in statement.get("then", []):
            validate_statement(child)

        for child in statement.get("else", []):
            validate_statement(child)


def validate_ai_output(response_text):
    try:
        data = json.loads(response_text)
    except json.JSONDecodeError as error:
        raise ValueError("AI response is not valid JSON.") from error

    if not isinstance(data, dict):
        raise ValueError("AI response must be a JSON object.")

    statements = data.get("statements")

    if not isinstance(statements, list):
        raise ValueError("'statements' must be a list.")

    for statement in statements:
        validate_statement(statement)

    return data
