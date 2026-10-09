from inference.pipeline import ContractRiskPipeline

pipeline = ContractRiskPipeline()

clause = """
The contractor shall complete the work within 30 days,
failing which liquidated damages shall apply.
"""

result = pipeline.analyze(clause)

print("=" * 80)

print("CLAUSE")
print(result["clause"])

print()

print("Clause Type       :", result["clause_type"])
print("Project Dimension :", result["project_dimension"])
print("Risk Type         :", result["risk_type"])
print("Severity          :", result["severity"])

print("\n" + "=" * 80)
print("AI ANALYSIS")
print("=" * 80)

print(result["analysis"])