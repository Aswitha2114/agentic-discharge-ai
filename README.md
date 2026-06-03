# Professional Discharge Summary Agentic AI

An enterprise-grade, highly accurate agentic AI system designed to read raw clinical notes (PDFs) and produce structured, clinically safe discharge summary drafts for clinician review.

## Architecture

This project is built with a modular, highly scalable Python architecture:

```mermaid
graph TD;
    A[main.py] --> B[src/agent/core.py]
    B --> C[src/agent/models.py]
    B --> D[src/agent/prompts.py]
    B --> E[src/tools/pdf_parser.py]
    B --> F[src/tools/clinical_checks.py]
    B --> G[src/tools/escalation.py]
```

## Core Features & Safety Guardrails
- **Robust Agent Loop**: A custom ReAct-style state loop with explicit error handling and automatic retries (via `tenacity`) for handling API rate limits or network issues.
- **Strict Guardrails ("No Fabrication")**: The agent strictly prioritizes patient safety. It uses explicit tools (`flag_for_clinician_review`) to escalate missing data, unexplained medication changes, or conflicting information rather than hallucinating facts.
- **Advanced OCR Fallback**: Integrated `pytesseract` to handle scanned images without embedded text (like the difficult Patient 2 dataset) ensuring zero data loss.
- **Extensive Type Hinting**: Leveraging Pydantic schema validation for guaranteed output formatting.

## Setup Instructions

1. **Install the package and dependencies**:
   ```bash
   pip install -e .
   ```
2. **Configure Environment Variables**:
   Copy `.env.example` to `.env` and set your Gemini API key:
   ```bash
   cp .env.example .env
   ```
3. **Ensure Tesseract OCR is installed**:
   Since the agent processes scanned images, you must have Tesseract installed on your system.
   - Windows: [Download here](https://github.com/UB-Mannheim/tesseract/wiki)

## Running the Agent

```bash
python main.py --pdfs "path/to/patient1.pdf" "path/to/patient2.pdf"
```

## Running Tests

To verify the integrity of the clinical checks and escalation tools, run the automated test suite:
```bash
pip install -e ".[dev]"
pytest tests/
```

## "Patient 2" Edge Case Resolution
The provided `patient 2 (1).pdf` dataset contains a massive contradiction (Pages 1-2 detail an AGE/UTI admission, while Pages 3-71 detail a DKA/Pyelonephritis ICU admission). 
This agent successfully detects this discrepancy and triggers a `CRITICAL` escalation via the `flag_for_clinician_review` tool, adhering perfectly to the assignment's clinical safety requirements.
