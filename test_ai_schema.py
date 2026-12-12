
from ai.schema import validate_ai_output


valid_response = """
{
    "statements": [
        {
            "type": "SET",
            "name": "marks",
            "expression": {
                "type": "literal",
                "value": 90
            }
        },
        {
            "type": "PRINT",
            "expression": {
                "type": "variable",
                "name": "marks"
            }
        }
    ]
}
"""

try:
    result = validate_ai_output(valid_response)
    print("AI schema validation successful!")
    print(result)

except ValueError as error:
    print("Validation failed:", error)
