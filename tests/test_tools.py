import pytest
from src.tools.clinical_checks import lookup_drug_interactions
from src.tools.escalation import flag_for_clinician_review

def test_lookup_drug_interactions_critical():
    result = lookup_drug_interactions(["Inj Meropenem 1g", "Tab Valproic Acid"])
    assert "CRITICAL INTERACTION" in result
    assert "Valproic Acid" in result

def test_lookup_drug_interactions_safe():
    result = lookup_drug_interactions(["Tab Paracetamol", "Tab Vitamin C"])
    assert result == "No known severe interactions found among the listed medications."

def test_flag_for_clinician_review():
    result = flag_for_clinician_review("Missing admission date", "medium")
    assert "MEDIUM" in result
    assert "Missing admission date" in result
