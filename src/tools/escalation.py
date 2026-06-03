"""Tools for escalating issues to human clinicians."""

import logging

logger = logging.getLogger(__name__)

def flag_for_clinician_review(reason: str, severity: str = "high") -> str:
    """Explicitly escalates a safety issue, missing data, or conflict for human review.
    
    This is the core guardrail mechanism. Rather than hallucinating or guessing,
    the agent uses this tool to surface problems directly to the attending physician.
    
    Args:
        reason: The specific issue that requires review.
        severity: Priority level ("low", "medium", "high", "critical").
        
    Returns:
        A confirmation string that the flag was registered.
    """
    logger.warning(f"FLAGGED FOR REVIEW [{severity.upper()}]: {reason}")
    # In production, this might write to a database or trigger a UI alert.
    return f"Successfully flagged for review with severity {severity.upper()}: {reason}"
