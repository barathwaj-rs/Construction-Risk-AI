import gradio as gr

from inference.pipeline import ContractRiskPipeline

print("Loading Contract Risk Pipeline...")
pipeline = ContractRiskPipeline()
print("Pipeline Loaded Successfully!")


# -----------------------------
# Helper Functions
# -----------------------------

def severity_badge(level):

    level = level.lower()

    if level == "high":
        return """
<div style="
background:#dc2626;
color:white;
padding:12px;
border-radius:12px;
text-align:center;
font-size:22px;
font-weight:bold;">
🔴 HIGH
</div>
"""

    elif level == "medium":
        return """
<div style="
background:#f59e0b;
color:white;
padding:12px;
border-radius:12px;
text-align:center;
font-size:22px;
font-weight:bold;">
🟡 MEDIUM
</div>
"""

    return """
<div style="
background:#16a34a;
color:white;
padding:12px;
border-radius:12px;
text-align:center;
font-size:22px;
font-weight:bold;">
🟢 LOW
</div>
"""


def risk_meter(level):

    level = level.lower()

    if level == "high":

        return """
### Risk Level

🟥🟥🟥🟥🟥🟥🟥🟥🟥🟥 100%
"""

    elif level == "medium":

        return """
### Risk Level

🟨🟨🟨🟨🟨🟨⬜⬜⬜⬜ 60%
"""

    return """
### Risk Level

🟩🟩🟩⬜⬜⬜⬜⬜⬜⬜ 30%
"""


# -----------------------------
# Main Analysis
# -----------------------------

def analyze_clause(clause):

    if not clause.strip():

        return (
            "",
            "",
            "",
            "",
            "",
            "",
            "Please enter a contract clause."
        )

    result = pipeline.analyze(clause)

    severity = result["severity"]

    return (

        result["clause_type"],

        result["project_dimension"],

        result["risk_type"],

        severity_badge(severity),

        risk_meter(severity),

        result["analysis"],

        ""
    )


def clear():

    return (
        "",
        "",
        "",
        "",
        "",
        "",
        "",
        ""
    )


# -----------------------------
# UI
# -----------------------------

theme = gr.themes.Soft()

with gr.Blocks(
    title="Construction Contract Risk Analyzer",
    theme=theme
) as demo:

    gr.Markdown(
        """
# 🏗️ Construction Contract Risk Analyzer

### AI-Powered Construction Contract Intelligence

Analyze construction contract clauses using **Machine Learning + Large Language Models**.
"""
    )

    clause = gr.Textbox(

        label="📝 Contract Clause",

        lines=10,

        placeholder="Paste a contract clause here..."

    )

    with gr.Row():

        analyze_btn = gr.Button(
            "🔍 Analyze",
            variant="primary",
            scale=2
        )

        clear_btn = gr.Button(
            "🗑 Clear",
            scale=1
        )

    gr.Markdown("---")

    gr.Markdown("## 📊 Prediction Summary")

    with gr.Row():

        clause_type = gr.Textbox(
            label="Clause Type",
            interactive=False
        )

        project_dimension = gr.Textbox(
            label="Project Dimension",
            interactive=False
        )

    with gr.Row():

        risk_type = gr.Textbox(
            label="Risk Type",
            interactive=False
        )

        severity = gr.HTML(
            label="Severity"
        )

    risk = gr.Markdown()

    gr.Markdown("---")

    with gr.Accordion(
        "🤖 AI Risk Analysis",
        open=True
    ):

        analysis = gr.Markdown()

    error = gr.Markdown()

    analyze_btn.click(

        analyze_clause,

        inputs=clause,

        outputs=[

            clause_type,

            project_dimension,

            risk_type,

            severity,

            risk,

            analysis,

            error

        ]

    )

    clear_btn.click(

        clear,

        outputs=[

            clause,

            clause_type,

            project_dimension,

            risk_type,

            severity,

            risk,

            analysis,

            error

        ]

    )

demo.launch()