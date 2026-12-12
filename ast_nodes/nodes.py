
from dataclasses import dataclass, field


@dataclass
class Program:
    statements: list = field(default_factory=list)


@dataclass
class Assignment:
    name: str
    expression: object


@dataclass
class PrintStatement:
    expression: object


@dataclass
class IfStatement:
    condition: object
    then_body: list = field(default_factory=list)
    else_body: list = field(default_factory=list)


@dataclass
class ActionCall:
    name: str
    target: str


@dataclass
class BinaryExpression:
    left: object
    operator: str
    right: object


@dataclass
class Literal:
    value: object


@dataclass
class Identifier:
    name: str