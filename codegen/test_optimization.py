
from parser.parser import parse
from semantic.analyzer import SemanticAnalyzer
from codegen.ir_generator import IRGenerator
from codegen.optimizer import IROptimizer

source = """
SET marks TO 10 + 20
SET total TO marks * 2
PRINT total
"""

print("Parsing program...")
tree = parse(source)
print("Parsing successful.")

print("\nRunning semantic analysis...")
analyzer = SemanticAnalyzer()

if analyzer.analyze(tree):
    print("\nGenerating original IR...")
    generator = IRGenerator()
    original_ir = generator.generate(tree)

    for instruction in original_ir:
        print(instruction)

    print("\nOptimizing IR...")
    optimizer = IROptimizer()
    optimized_ir = optimizer.optimize(original_ir)

    print("\nOptimized IR:")
    for instruction in optimized_ir:
        print(instruction)
else:
    print("Optimization skipped due to semantic errors.")
