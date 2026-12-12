
from lexer.lexer import tokenize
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


STATEMENT_STARTS = {
    "KEYWORD_SET",
    "KEYWORD_PRINT",
    "KEYWORD_IF",
    "KEYWORD_ACTION",
}

PRECEDENCE = {
    "EQUAL": 1,
    "NOT_EQUAL": 1,
    "LESS_THAN": 1,
    "GREATER_THAN": 1,
    "LESS_EQUAL": 1,
    "GREATER_EQUAL": 1,
    "PLUS": 2,
    "MINUS": 2,
    "MULTIPLY": 3,
    "DIVIDE": 3,
}


class Parser:
    def __init__(self, tokens):
        self.tokens = tokens
        self.position = 0

    def current(self):
        return self.tokens[self.position]

    def check(self, token_type):
        return self.current().type == token_type

    def advance(self):
        token = self.current()
        if token.type != "EOF":
            self.position += 1
        return token

    def expect(self, token_type):
        token = self.current()

        if token.type != token_type:
            raise SyntaxError(
                f"Expected {token_type}, got {token.type} "
                f"({token.value!r}) at line {token.line}, "
                f"column {token.column}"
            )

        return self.advance()

    def parse(self):
        statements = self.parse_statements({"EOF"})
        self.expect("EOF")
        return Program(statements)

    def parse_statements(self, stop_types):
        statements = []

        while self.current().type not in stop_types:
            if self.check("EOF"):
                break

            statements.append(self.parse_statement())

        return statements

    def parse_statement(self):
        if self.check("KEYWORD_SET"):
            return self.parse_assignment()

        if self.check("KEYWORD_PRINT"):
            return self.parse_print()

        if self.check("KEYWORD_IF"):
            return self.parse_if()

        if self.check("KEYWORD_ACTION"):
            return self.parse_action()

        token = self.current()
        raise SyntaxError(
            f"Unexpected token {token.type} ({token.value!r}) "
            f"at line {token.line}, column {token.column}"
        )

    def parse_assignment(self):
        self.expect("KEYWORD_SET")
        name = self.expect("IDENTIFIER").value
        self.expect("KEYWORD_TO")
        expression = self.parse_expression()

        return Assignment(name, expression)

    def parse_print(self):
        self.expect("KEYWORD_PRINT")
        expression = self.parse_expression()
        return PrintStatement(expression)

    def parse_if(self):
        self.expect("KEYWORD_IF")
        condition = self.parse_expression()
        self.expect("KEYWORD_THEN")

        then_body = self.parse_statements(
            {"KEYWORD_ELSE", "KEYWORD_END", "EOF"}
        )

        else_body = []

        if self.check("KEYWORD_ELSE"):
            self.advance()
            else_body = self.parse_statements(
                {"KEYWORD_END", "EOF"}
            )

        self.expect("KEYWORD_END")

        return IfStatement(condition, then_body, else_body)

    def parse_action(self):
        self.expect("KEYWORD_ACTION")
        name = self.expect("ACTION_NAME").value
        target = self.expect("IDENTIFIER").value

        return ActionCall(name, target)

    def parse_expression(self, min_precedence=1):
        left = self.parse_primary()

        while self.current().type in PRECEDENCE:
            operator = self.current()
            precedence = PRECEDENCE[operator.type]

            if precedence < min_precedence:
                break

            self.advance()
            right = self.parse_expression(precedence + 1)

            left = BinaryExpression(
                left, operator.type, right
            )

        return left

        
    def parse_primary(self):
        token = self.current()

        if token.type in {"NUMBER", "STRING", "BOOLEAN"}:
            self.advance()
            return Literal(token.value)

        if token.type == "IDENTIFIER":
            self.advance()
            return Identifier(token.value)

        if token.type == "LPAREN":
            self.advance()
            expression = self.parse_expression()
            self.expect("RPAREN")
            return expression

        raise SyntaxError(
            f"Expected a value, got {token.type} "
            f"({token.value!r}) at line {token.line}, "
            f"column {token.column}"
        )



def parse(source):
    return Parser(tokenize(source)).parse()


if __name__ == "__main__":
    source = """
SET attendance TO 70
IF attendance < 75 THEN
    ACTION SEND_WARNING student
ELSE
    PRINT "Attendance is sufficient"
END
"""

    tree = parse(source)
    print(tree)