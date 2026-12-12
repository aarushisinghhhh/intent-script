
import subprocess
import sys
from pathlib import Path

import streamlit as st

from ai.gemini_client import convert_to_intentscript
from ai.json_to_source import json_to_source


PROJECT_ROOT = Path(__file__).resolve().parent
SOURCE_FILE = PROJECT_ROOT / "ai_generated.is"

st.set_page_config(
    page_title="IntentScript AI Compiler",
    page_icon="💻",
    layout="wide"
)

st.title("IntentScript AI Compiler")
st.write("Convert natural-language instructions into executable code.")

instruction = st.text_area(
    "Enter your instruction",
    placeholder="Example: Set marks to 90 and print marks",
    height=140,
    max_chars=10000
)

st.caption("Maximum instruction length: 10,000 characters.")

if st.button("Generate, Compile and Run", type="primary"):
    if not instruction.strip():
        st.warning("Please enter an instruction.")

    else:
        try:
            with st.spinner("Converting instruction with Gemini..."):
                ai_result = convert_to_intentscript(instruction)

            st.subheader("1. Validated AI JSON")
            st.json(ai_result)

            with st.spinner("Generating IntentScript source..."):
                source_code = json_to_source(ai_result)

            if not source_code.strip():
                st.error("No executable statements were generated.")
                st.stop()

            SOURCE_FILE.write_text(source_code, encoding="utf-8")

            st.subheader("2. Generated IntentScript")
            st.code(source_code, language="text")

            with st.spinner("Compiling and executing..."):
                result = subprocess.run(
                    [
                        sys.executable,
                        str(PROJECT_ROOT / "compiler.py"),
                        str(SOURCE_FILE),
                        "--run"
                    ],
                    cwd=str(PROJECT_ROOT),
                    capture_output=True,
                    text=True,
                    timeout=120,
                    check=False
                )

            st.subheader("3. Compiler Output")

            if result.stdout:
                st.code(result.stdout, language="text")

            if result.stderr:
                st.subheader("Compiler Diagnostics")
                st.code(result.stderr, language="text")

            if result.returncode == 0:
                st.success("Compilation and execution completed successfully.")
            else:
                st.error(
                    f"Compilation failed with exit code {result.returncode}."
                )

            
            st.subheader("4. Download Generated Files")

            generated_files = [
                ("IntentScript source", SOURCE_FILE, "text/plain"),
                (
                    "Intermediate representation",
                    SOURCE_FILE.with_suffix(".ir"),
                    "text/plain"
                ),
                (
                    "Optimized IR",
                    SOURCE_FILE.with_suffix(".optimized.ir"),
                    "text/plain"
                ),
                (
                    "Generated C source",
                    SOURCE_FILE.with_suffix(".c"),
                    "text/plain"
                ),
                (
                    "Compiled executable",
                    SOURCE_FILE.with_suffix(".exe"),
                    "application/octet-stream"
                )
            ]

            for label, file_path, mime_type in generated_files:
                if file_path.is_file():
                    st.download_button(
                        label=f"Download {label}",
                        data=file_path.read_bytes(),
                        file_name=file_path.name,
                        mime=mime_type,
                        key=f"download_{file_path.suffix}_{label}"
                    )
                else:
                    st.caption(f"{label}: not available yet.")


        except subprocess.TimeoutExpired:
            st.error(
                "Compilation or execution took too long and was stopped. "
                "Check your program for an infinite loop."
            )

        except (ValueError, KeyError, TypeError) as error:
            st.error(f"Invalid AI response or unsupported instruction: {error}")

        except OSError as error:
            st.error(f"File or system error: {error}")

        except Exception as error:
            st.error(
                f"Unexpected error: {error}. "
                "Check the VS Code terminal for additional details."
            )
