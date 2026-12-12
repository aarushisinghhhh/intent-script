# IntentScript — Language Specification

## 1. Purpose

IntentScript is a custom, English-like programming language that converts structured workflow instructions into executable Python code through a compiler pipeline.

## 2. Keywords

* `SET` — assign a value
* `TO` — assignment keyword
* `PRINT` — display a value
* `IF` — begin a conditional statement
* `THEN` — begin the conditional body
* `ELSE` — define the alternative branch
* `END` — terminate a conditional statement
* `ACTION` — invoke a predefined action

## 3. Data Types

* Integer: `10`, `75`, `-5`
* Decimal: `3.14`, `75.5`
* String: `"Hello"`
* Boolean: `TRUE`, `FALSE`
* Identifier: `attendance`, `student`, `total_marks`

## 4. Operators

* Arithmetic: `+`, `-`, `*`, `/`
* Comparison: `<`, `>`, `<=`, `>=`, `==`, `!=`

## 5. Statement Syntax

### Assignment

`SET variable TO value`

Example:
`SET attendance TO 70`

### Print

`PRINT value`

Example:
`PRINT attendance`

### Conditional

`IF condition THEN`
`    statements`
`ELSE`
`    statements`
`END`

The `ELSE` branch is optional.

### Action

`ACTION action_name target`

Example:
`ACTION SEND_WARNING student`

Supported action names:

* `SEND_WARNING`
* `SEND_REMINDER`
* `CREATE_TASK`
* `TURN_ON`
* `TURN_OFF`

Actions are predefined operations, not arbitrary Python function calls.

## 6. Example Program

```text
SET attendance TO 70

IF attendance < 75 THEN
    ACTION SEND_WARNING student
ELSE
    PRINT "Attendance is sufficient"
END
```

## 7. Initial Compiler Scope

The first version supports assignments, printing, conditional statements, comparisons, and predefined actions. Loops and more advanced features will be added later.

## 8. Compilation Pipeline

Source Code → Lexer → Tokens → Parser → AST → Semantic Analysis → Intermediate Representation → Optimization → Python Code Generation
