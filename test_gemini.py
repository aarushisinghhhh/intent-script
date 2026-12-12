
from ai.gemini_client import convert_to_intentscript
import json

instruction = "Set marks to 90 and print marks"

try:
    result = convert_to_intentscript(instruction)

    output = json.dumps(result, indent=4)

    print("\nValidated IntentScript JSON:")
    print(output)

    with open("ai_output.json", "w", encoding="utf-8") as file:
        file.write(output)

    print("\nJSON saved to ai_output.json")

except Exception as error:
    print("\nAI integration failed:", error)
