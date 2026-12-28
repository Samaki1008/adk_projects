
import pytest

from seq_research_agent.agent import (
    research_agent,
    analyst_agent,
    report_writer_agent,
    root_agent
)


# ----------------------------------
# Agent configuration tests
# ----------------------------------

def test_agent_names():
    assert research_agent.name == "ResearchAgent"
    assert analyst_agent.name == "AnalystAgent"
    assert report_writer_agent.name == "ReportWriterAgent"


def test_research_output_key():
    assert research_agent.output_key == "research_data"


def test_analyst_output_key():
    assert analyst_agent.output_key == "analysis_data"


def test_writer_output_key():
    assert report_writer_agent.output_key == "final_report"


def test_output_keys_are_unique():
    keys = [
        research_agent.output_key,
        analyst_agent.output_key,
        report_writer_agent.output_key
    ]

    assert len(keys) == len(set(keys))
    assert all(keys)


# ----------------------------------
# State dependency tests
# ----------------------------------

def test_analyst_consumes_research():
    assert "{research_data}" in analyst_agent.instruction


def test_writer_consumes_research():
    assert "{research_data}" in report_writer_agent.instruction


def test_writer_consumes_analysis():
    assert "{analysis_data}" in report_writer_agent.instruction


# ----------------------------------
# Model configuration tests
# ----------------------------------

def test_same_model_configuration():
    assert research_agent.model == analyst_agent.model
    assert analyst_agent.model == report_writer_agent.model


# ----------------------------------
# Prompt regression tests
# ----------------------------------

def test_researcher_avoids_fabrication():
    assert "fabricat" in research_agent.instruction.lower()


@pytest.mark.parametrize("section", [
    "Executive Summary",
    "Key Findings",
    "Advantages",
    "Risks and Challenges",
    "Opportunities",
    "Recommendations",
    "Conclusion"
])
def test_report_sections(section):
    assert section in report_writer_agent.instruction

