
import re
from dataclasses import dataclass


@dataclass
class Token:
    type: str
    value: object
    line: int
    column: int


KEYWORDS = {
    "SET": "KEYWORD_SET",
    "TO": "KEYWORD_TO",
    "PRINT": "KEYWORD_PRINT",
    "IF": "KEYWORD_IF",
    "THEN": "KEYWORD_THEN",
    "ELSE": "KEYWORD_ELSE",
    "END": "KEYWORD_END",
    "ACTION": "KEYWORD_ACTION",
    "TRUE": "BOOLEAN",
    "FALSE": "BOOLEAN",
}

ACTIONS = {
    "SEND_WARNING",
    "SEND_REMINDER",
    "CREATE_TASK",
    "TURN_ON",
    "TURN_OFF",
}


TOKEN_PATTERNS = [
    ("NUMBER", r"\d+(\.\d+)?"),
    ("STRING", r'"([^"\\]|\\.)*"'),
    ("LPAREN", r"\("),
    ("RPAREN", r"\)"),
    ("OPERATOR", r"<=|>=|==|!=|[<>+\-*/]"),
    ("IDENTIFIER", r"[A-Za-z_][A-Za-z0-9_]*"),
]



def tokenize(source):
    tokens = []
    position = 0
    line = 1
    column = 1
    previous_token = None

    while position < len(source):
        char = source[position]

        if char.isspace():
            if char == "\n":
                line += 1
                column = 1
            else:
                column += 1
            position += 1
            continue

        matched = False

        for token_type, pattern in TOKEN_PATTERNS:
            # Recognize a negative number where a value is expected.
            if (
                token_type == "NUMBER"
                and char == "-"
                and position + 1 < len(source)
                and source[position + 1].isdigit()
                and (
                    previous_token is None
                    or previous_token.type in {
                        "KEYWORD_TO", "OPERATOR", "LPAREN"
                    }
                )
            ):
                pattern = r"-\d+(\.\d+)?"

            match = re.match(pattern, source[position:])

            if match:
                value = match.group(0)

                if token_type == "IDENTIFIER":
                    upper_value = value.upper()

                    if upper_value in KEYWORDS:
                        token_type = KEYWORDS[upper_value]
                        value = upper_value
                    elif upper_value in ACTIONS:
                        token_type = "ACTION_NAME"
                        value = upper_value

                elif token_type == "NUMBER":
                    value = float(value) if "." in value else int(value)

                elif token_type == "STRING":
                    value = bytes(
                        value[1:-1], "utf-8"
                    ).decode("unicode_escape")

                elif token_type == "OPERATOR":
                    operator_types = {
                        "<": "LESS_THAN",
                        ">": "GREATER_THAN",
                        "<=": "LESS_EQUAL",
                        ">=": "GREATER_EQUAL",
                        "==": "EQUAL",
                        "!=": "NOT_EQUAL",
                        "+": "PLUS",
                        "-": "MINUS",
                        "*": "MULTIPLY",
                        "/": "DIVIDE",
                    }
                    token_type = operator_types[value]

                token = Token(
                    token_type, value, line, column
                )
                tokens.append(token)
                previous_token = token

                position += len(match.group(0))
                column += len(match.group(0))
                matched = True
                break

        if not matched:
            raise SyntaxError(
                f"Unexpected character {char!r} "
                f"at line {line}, column {column}"
            )

    tokens.append(Token("EOF", None, line, column))
    return tokens


if __name__ == "__main__":
    program = """
SET attendance TO 70
IF attendance < 75 THEN
    ACTION SEND_WARNING student
END
"""

    for token in tokenize(program):
        print(token)