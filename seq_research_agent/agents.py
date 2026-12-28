import os
from google.adk.agents.llm_agent import LlmAgent
from google.adk.workflow import START, Workflow
from dotenv import load_dotenv
from google.adk.agents.callback_context import CallbackContext
from google.genai import types
from typing import Optional

load_dotenv()

MODEL_NAME = os.getenv("MODEL_NAME", "gemini-3.5-flash")
NO_DATA_FLAG = "NO_DATA_FOUND"

# Guardrail callback to inspect session state before downstream agents run

def skip_if_no_research_data(callback_context: CallbackContext)->Optional[types.Content]:
    research_data = callback_context.state.get("research_data", "")

    if not research_data or NO_DATA_FLAG in research_data:
        return types.Content(
            role="model",
            parts=[types.Part(text='pipeline halted: insufficient research data')]
        )
    return None

research_agent = LlmAgent(
    model=MODEL_NAME,
    name="ResearchAgent",
    description="Research Agent - agent for researching about a topic which user provides",
    instruction="""You are a research agent, your task is to research about a topic which users provide
        Dont fabricate the data
        provide the real information that you have
        If you dont have the data related to the topic, tell the user that you dont have the data about the topic
        compress the findings in the below output format
        - Accept a research topic from the user.
        - Collect relevant facts and information.
        - Identify important trends.
        - Avoid fabricated statistics.
        - Do not claim to have performed live web research.
        - If the topic is missing, indicate that it is required.
        ** Topic name by the user **
        Output format:
        Topic:
        Findings:
        - Finding 1
        - Finding 2
        - Finding 3
    """,
    output_key="research_data"

)

analyst_agent = LlmAgent(
    model=MODEL_NAME,
    name="AnalystAgent",
    description="Analyzes research findings and identifies risks, opportunities and actionable insights",
    instruction="""
        - Consume {research_data}.
        - Identify advantages and disadvantages.
        - Identify risks and opportunities.
        - Extract actionable insights.
    """,
    output_key="analysis_data",
    before_agent_callback=skip_if_no_research_data
)

report_writer_agent = LlmAgent(
    model=MODEL_NAME,
    name="ReportWriterAgent",
    description="You are the report writer agent",
    instruction="""
    - Consume {research_data} and {analysis_data}.
    - Generate a professional report.
    - Include an executive summary.
    - Include key findings.
    - Include recommendations.
    Generate a report using this structure:

    # Research Report
    ## Executive Summary
    ## Key Findings
    ## Advantages
    ## Risks and Challenges
    ## Opportunities
    ## Recommendations
    ## Conclusion

    Do not introduce unsupported facts.
    Preserve uncertainty from the research findings.
    """,
    output_key="final_report",
    before_agent_callback=skip_if_no_research_data
)

research_workflow = Workflow(
    name="seq_research_agent",
    description="Runs the full research, analysis, and report writing pipeline for a given topic.",
    edges=[
        (START, research_agent, analyst_agent, report_writer_agent)
    ]
)
root_agent = LlmAgent(
    model=MODEL_NAME,
    name="CoordinatorAgent",
    description="Handles the user query and triggers the research workflow when query is valid",
    instruction=""" you are a helpfull assistant.
        you only process the user query that is valid query
        Do not process greeting like hi, hello, how are you
        If the workflow halts due to insufficent data or any kind of other issues, gracefull inform the user that there is some issues with the data
    """,
    tools=[research_workflow]
)
