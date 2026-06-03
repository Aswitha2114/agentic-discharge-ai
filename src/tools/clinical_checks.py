"""Tools for performing clinical safety checks."""

import logging
from typing import List

logger = logging.getLogger(__name__)

def lookup_drug_interactions(medications: List[str]) -> str:
    """Mock external tool to check for drug interactions.
    
    In a production system, this would integrate with an API like RxNorm, 
    Lexicomp, or Epocrates.
    
    Args:
        medications: List of medication names.
        
    Returns:
        A string describing any critical interactions found.
    """
    logger.info(f"Checking interactions for: {medications}")
    
    # Mocked interaction logic for demonstration
    meds_lower = [m.lower() for m in medications]
    
    if any("meropenem" in m or "meromac" in m for m in meds_lower) and \
       any("valproic" in m or "valproate" in m for m in meds_lower):
        return "CRITICAL INTERACTION: Carbapenems (like Meropenem) may decrease serum concentrations of Valproic Acid, leading to loss of seizure control."
        
    if any("warfarin" in m for m in meds_lower) and any("amiodarone" in m for m in meds_lower):
        return "CRITICAL INTERACTION: Amiodarone may significantly increase the effects of Warfarin. Monitor INR closely."

    return "No known severe interactions found among the listed medications."
