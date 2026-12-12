
from parser.parser import parse
from semantic.analyzer import SemanticAnalyzer
from codegen.ir_generator import IRGenerator

source = """
SET attendance TO 70
IF attendance < 75 THEN
    ACTION SEND_WARNING student
ELSE
    PRINT "Attendance is sufficient"
END
"""

print("Parsing IntentScript program...")
tree = parse(source)
print("Parsing successful.")

print("\nRunning semantic analysis...")
analyzer = SemanticAnalyzer()

if analyzer.analyze(tree):
    print("\nGenerating intermediate representation...")
    generator = IRGenerator()
    instructions = generator.generate(tree)

    print("\nThree-Address Code:")
    for instruction in instructions:
        print(instruction)
else:
    print("\nIR generation skipped due to semantic errors.")
