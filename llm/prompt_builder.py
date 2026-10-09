class PromptBuilder:

    @staticmethod
    def build(
        clause,
        clause_type,
        project_dimension,
        risk_type,
        severity
    ):

        prompt = f"""
You are an expert construction contract risk analyst.

Analyze the following construction contract clause.

--------------------------------------------------

Clause:
{clause}

--------------------------------------------------

Machine Learning Predictions

Clause Type: {clause_type}

Project Dimension: {project_dimension}

Risk Type: {risk_type}

Severity: {severity}

--------------------------------------------------

Based on the above information, provide:

1. Risk Summary

2. Explanation of why this clause is risky.

3. Possible consequences if ignored.

4. Risk mitigation strategies.

5. Recommendations for improving the clause.

Write your response professionally.
"""

        return prompt