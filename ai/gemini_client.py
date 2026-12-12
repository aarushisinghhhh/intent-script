
import os

from google import genai
from google.genai import types

from ai.schema import validate_ai_output


def convert_to_intentscript(instruction):
    api_key = os.environ.get("GEMINI_API_KEY")

    if not api_key:
        raise ValueError(
            "GEMINI_API_KEY is not set. Set it in PowerShell first."
        )

    client = genai.Client(api_key=api_key)

    prompt = f"""
Convert the user's instruction into IntentScript JSON.

Return a JSON object with a "statements" list.

Allowed statement formats:

SET:
{{"type": "SET", "name": "marks",
  "expression": {{"type": "literal", "value": 90}}}}

PRINT:
{{"type": "PRINT",
  "expression": {{"type": "variable", "name": "marks"}}}}

ACTION:
{{"type": "ACTION", "name": "SEND_WARNING",
  "target": "student"}}

IF:
{{"type": "IF",
  "condition": {{"type": "binary", "operator": "<",
    "left": {{"type": "variable", "name": "attendance"}},
    "right": {{"type": "literal", "value": 75}}}},
  "then": [],
  "else": []}}

Expressions can be literals, variables, or binary expressions.
Use only supported statement types and operators.
Do not invent variables or actions not requested.
If the instruction cannot be represented safely, return an empty
statements list.

Before using a variable, make sure it has been assigned a value
with a SET statement, unless it is already assigned earlier.
For an attendance example, generate:
SET attendance TO 70
before the IF statement.

User instruction:
{instruction}
"""

    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=prompt,
        config=types.GenerateContentConfig(
            response_mime_type="application/json",
            temperature=0.1
        )
    )

    if not response.text:
        raise ValueError("Gemini returned an empty response.")

    return validate_ai_output(response.text)
