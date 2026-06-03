"""Pydantic schemas for the agent's structured outputs."""

from pydantic import BaseModel, Field
from typing import List, Optional

class MedicationChange(BaseModel):
    """Represents a change in medication between admission and discharge."""
    medication_name: str
    change_type: str = Field(description="added, stopped, changed, or unchanged")
    reason: Optional[str] = Field(description="Reason for change, if documented")
    flagged_for_reconciliation: bool = Field(description="True if changed with no documented reason")

class PendingResult(BaseModel):
    """Represents a laboratory or diagnostic test that is pending."""
    test_name: str
    status: str = Field(description="pending, awaited, etc.")

class Conflict(BaseModel):
    """Represents a clinical conflict found within the source documents."""
    description: str
    sources: List[str] = Field(description="Which documents conflict")

class DischargeSummary(BaseModel):
    """The complete structured discharge summary draft."""
    patient_demographics: Optional[str]
    admission_date: Optional[str]
    discharge_date: Optional[str]
    principal_diagnoses: List[str]
    secondary_diagnoses: List[str]
    hospital_course: str
    procedures: List[str]
    discharge_medications: List[MedicationChange]
    allergies: Optional[str]
    follow_up_instructions: str
    pending_results: List[PendingResult]
    discharge_condition: Optional[str]
    conflicts_flagged: List[Conflict]
    missing_data_flagged: List[str]
