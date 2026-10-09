from inference.embedder import RoBERTaEmbedder
from inference.clause_predictor import ClauseTypePredictor
from inference.project_predictor import ProjectDimensionPredictor
from inference.risk_predictor import RiskTypePredictor
from inference.severity_predictor import SeverityPredictor

from llm.prompt_builder import PromptBuilder
from llm.llm_engine import LLMEngine


class ContractRiskPipeline:

    def __init__(self):

        print("Loading models...")

        self.embedder = RoBERTaEmbedder()

        self.clause_predictor = ClauseTypePredictor()

        self.project_predictor = ProjectDimensionPredictor()

        self.risk_predictor = RiskTypePredictor()

        self.severity_predictor = SeverityPredictor()

        self.llm = LLMEngine()

        print("All models loaded successfully!")

    def analyze(self, clause):

        embedding = self.embedder.get_embedding(clause)

        clause_type = self.clause_predictor.predict(embedding)

        project_dimension = self.project_predictor.predict(embedding)

        risk_type = self.risk_predictor.predict(embedding)

        severity = self.severity_predictor.predict(embedding)

        prompt = PromptBuilder.build(
            clause,
            clause_type,
            project_dimension,
            risk_type,
            severity
        )

        analysis = self.llm.generate(prompt)

        return {
            "clause": clause,
            "clause_type": clause_type,
            "project_dimension": project_dimension,
            "risk_type": risk_type,
            "severity": severity,
            "analysis": analysis
        }