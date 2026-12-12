
import argparse
import shutil
import subprocess
import sys
from pathlib import Path

from parser.parser import parse
from semantic.analyzer import SemanticAnalyzer
from codegen.ir_generator import IRGenerator
from codegen.optimizer import IROptimizer
from codegen.c_generator import CGenerator


def compile_file(source_path, run_program=False):
    source_path = Path(source_path)

    if not source_path.is_file():
        print(f"Error: Source file not found: {source_path}")
        return 1

    try:
        source = source_path.read_text(encoding="utf-8")

        print("\n[1/6] Parsing source code...")
        tree = parse(source)
        print("Parsing successful.")

        print("\n[2/6] Semantic analysis...")
        analyzer = SemanticAnalyzer()

        if not analyzer.analyze(tree):
            print("Compilation stopped: semantic errors found.")
            return 1

        print("\n[3/6] Generating intermediate representation...")
        ir = IRGenerator().generate(tree)

        print("\nOriginal IR:")
        for instruction in ir:
            print(instruction)

        ir_path = source_path.with_suffix(".ir")
        ir_path.write_text(
            "\n".join(ir) + "\n",
            encoding="utf-8"
        )
        print(f"IR saved to: {ir_path}")

        print("\n[4/6] Optimizing IR...")
        optimized_ir = IROptimizer().optimize(ir)

        print("\nOptimized IR:")
        for instruction in optimized_ir:
            print(instruction)

        optimized_path = source_path.with_suffix(".optimized.ir")
        optimized_path.write_text(
            "\n".join(optimized_ir) + "\n",
            encoding="utf-8"
        )
        print(f"Optimized IR saved to: {optimized_path}")

        print("\n[5/6] Generating C code...")
        c_code = CGenerator().generate(optimized_ir)
        c_path = source_path.with_suffix(".c")
        c_path.write_text(c_code, encoding="utf-8")
        print(f"C code saved to: {c_path}")

        print("\n[6/6] Compiling C code with GCC...")
        gcc = shutil.which("gcc")

        if gcc is None:
            print("Error: GCC was not found on PATH.")
            print("Install/configure GCC, then try again.")
            return 1

        executable = source_path.with_suffix(".exe")
        subprocess.run(
            [gcc, str(c_path), "-o", str(executable)],
            check=True
        )
        print(f"Compilation successful: {executable}")

        if run_program:
            print("\nRunning generated program...\n")
            subprocess.run([str(executable.resolve())], check=True)

        print("\nCompiler pipeline completed successfully.")
        return 0

    
    except SyntaxError as error:
        print(f"\nSyntax error: {error}")
        return 1

    except (ValueError, TypeError, NameError) as error:
        print(f"\nCompiler error: {error}")
        return 1

    except subprocess.CalledProcessError as error:
        print(f"\nExternal command failed: {error}")
        return 1

    except OSError as error:
        print(f"\nFile or execution error: {error}")
        return 1


def main():
    argument_parser = argparse.ArgumentParser(
        description="IntentScript compiler"
    )

    argument_parser.add_argument(
        "source",
        help="Path to the .is source file"
    )

    argument_parser.add_argument(
        "--run",
        action="store_true",
        help="Run the compiled program after compilation"
    )

    args = argument_parser.parse_args()
    return compile_file(args.source, args.run)


if __name__ == "__main__":
    sys.exit(main())
