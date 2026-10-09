from prompt_builder import PromptBuilder
from llm_engine import LLMEngine

prompt = PromptBuilder.build(
    clause="The contractor shall complete the work within 30 days.",
    clause_type="Optional Provisions",
    project_dimension="Time",
    risk_type="Delay",
    severity="High"
)

llm = LLMEngine()

response = llm.generate(prompt)

print(response)