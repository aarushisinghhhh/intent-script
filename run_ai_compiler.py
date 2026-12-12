
import subprocess
import sys
from pathlib import Path

from ai.gemini_client import convert_to_intentscript
from ai.json_to_source import json_to_source


def main():
    instruction = input(
        "Enter your instruction for IntentScript: "
    ).strip()

    if not instruction:
        print("Error: Instruction cannot be empty.")
        return 1

    try:
        print("\n[1/3] Sending instruction to Gemini...")
        result = convert_to_intentscript(instruction)
        print("Gemini response validated.")

        print("\n[2/3] Converting JSON to IntentScript...")
        source = json_to_source(result)

        if not source.strip():
            print("Error: Gemini returned no executable statements.")
            return 1

        project_root = Path(__file__).resolve().parent
        source_path = project_root / "ai_generated.is"

        source_path.write_text(source, encoding="utf-8")

        print("\nGenerated IntentScript source:")
        print(source)
        print(f"Saved to: {source_path}")

        print("\n[3/3] Running the existing compiler...\n")

        result = subprocess.run(
            [
                sys.executable,
                str(project_root / "compiler.py"),
                str(source_path),
                "--run"
            ],
            cwd=project_root,
            check=False
        )

        return result.returncode

    except (ValueError, KeyError, TypeError) as error:
        print(f"\nAI conversion error: {error}")
        return 1

    except OSError as error:
        print(f"\nFile or execution error: {error}")
        return 1


if __name__ == "__main__":
    sys.exit(main())
