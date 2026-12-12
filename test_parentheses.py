
from parser.parser import parse
from semantic.analyzer import SemanticAnalyzer
from codegen.ir_generator import IRGenerator
from codegen.optimizer import IROptimizer
from codegen.c_generator import CGenerator
import subprocess
from pathlib import Path
import shutil

source = """
SET average TO (80 + 90) / 2
PRINT average
SET result TO (10 + 20) * 3
PRINT result
SET total TO 100 - (20 + 10)
PRINT total
"""

try:
    tree = parse(source)
    print("Parsing successful.")

    analyzer = SemanticAnalyzer()
    if not analyzer.analyze(tree):
        raise ValueError("Semantic analysis failed.")

    ir = IRGenerator().generate(tree)
    optimized_ir = IROptimizer().optimize(ir)
    c_code = CGenerator().generate(optimized_ir)

    output_path = Path("parentheses_test.c")
    output_path.write_text(c_code, encoding="utf-8")

    gcc = shutil.which("gcc")
    if gcc is None:
        raise RuntimeError("GCC was not found on PATH.")

    exe_path = Path("parentheses_test.exe")
    subprocess.run(
        [gcc, str(output_path), "-o", str(exe_path)],
        check=True
    )

    print("\nProgram output:")
    subprocess.run([str(exe_path.resolve())], check=True)

except (SyntaxError, ValueError, TypeError, RuntimeError) as error:
    print("Test failed:", error)
