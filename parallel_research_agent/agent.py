import os
from google.adk.agents.llm_agent import LlmAgent
from google.adk.workflow import START, Workflow,JoinNode
from dotenv import load_dotenv
from google.adk.agents.callback_context import CallbackContext
from google.genai import types
from typing import Optional

load_dotenv()

MODEL_NAME = os.getenv("MODEL_NAME", "gemini-3.5-flash")
NO_DATA_FLAG = "NO_DATA_FOUND"

def validate_research_data(callback_context: CallbackContext)->Optional[types.Content]:
    required_keys = [
        "benefits_data",
        "risks_data",
        "trends_data"
    ]

    for key in required_keys:
        research_data = callback_context.state.get(key)
        if not research_data or NO_DATA_FLAG in str(research_data):
            return types.Content(
                role="model",
                parts=[types.Part(text=f"Insufficient research data: {key}")]
            )
    return None


benefits_agent = LlmAgent(
    model=MODEL_NAME,
    name="BenefitsAgent",
    description="Benefits Researcher - agent for researching benefits about a topic which user provides",
    instruction="""You are a benefits research agent, your task is to research about a topic which users provide and find benefits of that topic
        Dont fabricate the data
        provide the real information that you have
        If you dont have the data related to the topic, tell the user that you dont have the data about the topic
        - - Identify advantages of the research topic.
        - Identify business benefits.
        - Identify productivity improvements.
        - Provide practical examples.
        - Avoid fabricated statistics.
        - Do not claim to have performed live web research.
        - If the topic is missing, indicate that it is required.
        If the topic is missing or you have insufficient
        knowledge to provide meaningful findings, return
        exactly NO_DATA_FOUND.
        ** Topic name by the user **
        Output format:
        Topic:
        Findings:
        - Finding 1
        - Finding 2
        - Finding 3
    """,
    output_key="benefits_data",
    before_agent_callback=validate_research_data

)

risk_agent = LlmAgent(
    model=MODEL_NAME,
    name="RiskAgent",
    description="Risk Researcher Agent - ",
    instruction="""
    - Identify limitations.
    - Identify implementation challenges.
    - Identify technical and business risks.
    - Suggest risk mitigation strategies.
    If the topic is missing or you have insufficient
        knowledge to provide meaningful findings, return
        exactly NO_DATA_FOUND.
    """,
    output_key="risks_data",
    before_agent_callback=validate_research_data
)

trends_agent = LlmAgent(
    model=MODEL_NAME,
    name="TrendsAgent",
    description="Trends researcher agent",
    instruction="""
        - Identify industry trends.
        - Identify emerging technologies.
        - Identify future opportunities.
        - Distinguish predictions from established facts.
        If the topic is missing or you have insufficient
        knowledge to provide meaningful findings, return
        exactly NO_DATA_FOUND.
    """,
    output_key="trends_data",
    before_agent_callback=validate_research_data
)

join_analysis = JoinNode(name="join_analysis")

aggregate_agent = LlmAgent(
    model=MODEL_NAME,
    name="AggregateAgent",
    description="Aggregate the results from benefit, risk, trends agent",
    instruction="""
        - Consume all three research outputs, {benefits_data} {risks_data} {trends_data}.
        - Remove duplicate findings.
        - Identify conflicting information.
        - Generate actionable insights.
        - Preserve uncertainty.
    """,
    output_key="combined_analysis"
)


report_writer_agent = LlmAgent(
    model=MODEL_NAME,
    name="ReportWriterAgent",
    description="You are the report writer agent",
    instruction="""
    - Consume {combined_analysis}.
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
    output_key="final_report"
)

research_workflow = Workflow(
    name="parallelResearchAgent",
    description="Researches a topic, analyzes risks and opportunities in parallel, and writes a report.",
    edges=[
        (START,(benefits_agent,risk_agent,trends_agent),join_analysis,aggregate_agent,report_writer_agent)
    ]
)

root_agent = LlmAgent(
    model=MODEL_NAME,
    name="CoordinatorAgent",
    description="Handles greetings and invokes the parallel research workflow.",
    instruction="""You are a helpful research assistant.
        - If the user greets you or asks what you can do, respond politely and ask for a topic. Do NOT call parallel_research_agent.
        - Once the user provides a topic, call `parallelResearchAgent`.
        - If the workflow halts due to insufficient data, inform the user and ask for another topic.
        """,
    tools=[research_workflow]
)
