# Discharge Summary Agentic AI

An agentic AI system that reads raw patient PDFs and produces 
structured, clinically safe discharge summaries for clinician review.

## Architecture

```mermaid
graph TD;
    A[main.py] --> B[src/agent/core.py]
    B --> C[src/agent/models.py]
    B --> D[src/agent/prompts.py]
    B --> E[src/tools/pdf_parser.py]
    B --> F[src/tools/clinical_checks.py]
    B --> G[src/tools/escalation.py]
```

## Agent Design

The agent uses a ReAct-style loop — it reasons, selects a tool, 
observes the result, and re-plans. This continues until the agent 
has enough information or hits the 15-step hard cap.

**No fabrication guardrail:** Any field the agent cannot source 
from documents is marked `Missing/Pending` and flagged for 
clinician review. The agent never guesses or fills in plausible values.

**Failure handling:** All tool calls are wrapped in try/except. 
If PDF extraction fails or OCR errors occur, the agent reports 
the failure and continues — it never crashes or silently assumes success.

## Core Features

- ReAct agent loop with 15-step hard cap
- PDF text extraction with automatic OCR fallback (pytesseract)
- No-fabrication guardrail — missing data always flagged
- Conflict detection across notes
- Medication reconciliation — admission vs discharge comparison
- Drug interaction lookup (mock tool)
- Clinician escalation tool with severity levels (medium/high/critical)
- Full step trace emitted for every run
- Pydantic schema validation for structured output

## Setup

1. Install dependencies:
```bash
pip install -e .
```

2. Create .env file:
```bash
cp .env.example .env
# Add your Gemini API key to .env
```

3. Install Tesseract OCR:
   - Windows: https://github.com/UB-Mannheim/tesseract/wiki
   - Add to system PATH after install

## Running the Agent

```bash
python main.py --pdfs "path/to/patient1.pdf" "path/to/patient2.pdf"
```

## Verified Results — Patient 2

Patient 2 is a 71-page scanned PDF with no embedded text. 
The agent successfully extracted all content via OCR and produced 
the following findings:

**CRITICAL flags:**
- RBS 498 mg/dl detected — Uncontrolled T2DM/DKA suspected but 
  not listed as primary diagnosis. Flagged for clinician confirmation.

**HIGH flags:**
- Serum Sodium conflict: Page 1 shows 128 mmol/L, Page 27 shows 
  132 mmol/L, ABG shows 114 mmol/L — clinician review required
- Serum Potassium conflict: 3.64 mmol/L vs 2.65 mmol/L (ABG)
- Serum Chloride conflict: 94.90 mmol/L vs 83 mmol/L (ABG)
- Thyroid medication missing from discharge list despite documented 
  history of thyroid disorder on treatment

**MEDIUM flags:**
- Ketone bodies conflict: Page 1 (+) vs Page 27 (-)
- Urine Pus Cells conflict: 10-12/hpf vs 4-5/hpf
- Urine Epithelial Cells conflict: 15-20/hpf vs 1-2/hpf
- BP conflict: 130/80 vs 160/100 vs 110/70 mmHg across notes
- Cholelithiasis found on USG but not listed in admission diagnosis
- Medication "TAB. ENTR(Lied)" — name unclear, flagged for clarification

**Drug interaction check:**
- Ran on: RACIPER, EMESET, OFLOXACIN, TINIDAZOLE, 
  MEFENAMIC ACID, DICYCLOMINE, LOPIRAMIDE

## Known Limitations

- Gemini free tier quota (20 requests/day) was exhausted during 
  final testing, preventing a live video demo recording
- Part 2 (learning loop) was not implemented due to time constraints
- OCR on handwritten notes may have reduced accuracy

## What I Would Do With More Time

- Record full live demo on both patients
- Implement Part 2 with simulated doctor edits and DPO fine-tuning
- Add batch processing for multiple patients
- Improve OCR preprocessing for handwritten clinical notes
- Add a web UI for clinician review workflow