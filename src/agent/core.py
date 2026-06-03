"""Core execution loop for the Discharge Summary Agent."""

import json
import logging
from typing import List, Dict, Any, Optional
import openai
from openai import OpenAI
from tenacity import retry, stop_after_attempt, wait_exponential, retry_if_exception_type

from .prompts import SYSTEM_PROMPT
from src.tools.pdf_parser import extract_text_from_pdf
from src.tools.clinical_checks import lookup_drug_interactions
from src.tools.escalation import flag_for_clinician_review

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

AVAILABLE_TOOLS = {
    "extract_text_from_pdf": extract_text_from_pdf,
    "lookup_drug_interactions": lookup_drug_interactions,
    "flag_for_clinician_review": flag_for_clinician_review
}

class DischargeSummaryAgent:
    """A React-style agent loop for processing clinical documents."""

    def __init__(self, api_key=None):
        self.client = OpenAI(
            api_key=api_key,
            base_url="https://generativelanguage.googleapis.com/v1beta/openai/"
        )

        self.model = "gemini-2.5-flash"
        self.max_steps = 15
        
    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=2, max=10),
        retry=retry_if_exception_type((openai.APIConnectionError, openai.RateLimitError, openai.InternalServerError))
    )
    def _call_llm(self, messages: List[Dict[str, Any]], tools: Optional[List[Dict[str, Any]]] = None, tool_choice: str = "auto", response_format: Optional[Dict[str, str]] = None):
        """Robust LLM call with retry logic for transient errors."""
        kwargs = {
            "model": self.model,
            "messages": messages,
        }
        if tools:
            kwargs["tools"] = tools
            kwargs["tool_choice"] = tool_choice
        if response_format:
            kwargs["response_format"] = response_format
            
        return self.client.chat.completions.create(**kwargs)
        
    def _execute_tool(self, tool_call: Any) -> Dict[str, str]:
        """Executes a requested tool and returns the formatted response message."""
        function_name = tool_call.function.name
        
        try:
            arguments = json.loads(tool_call.function.arguments)
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse tool arguments for {function_name}: {e}")
            return {"role": "tool", "tool_call_id": tool_call.id, "content": f"Error: Invalid JSON arguments - {str(e)}"}
            
        logger.info(f"Executing tool: {function_name} with args: {arguments}")
        
        if function_name not in AVAILABLE_TOOLS:
            return {"role": "tool", "tool_call_id": tool_call.id, "content": f"Error: Tool {function_name} not found."}
            
        try:
            func = AVAILABLE_TOOLS[function_name]
            result = func(**arguments)
            return {"role": "tool", "tool_call_id": tool_call.id, "content": str(result)}
        except Exception as e:
            logger.error(f"Tool {function_name} failed: {e}")
            return {"role": "tool", "tool_call_id": tool_call.id, "content": f"Error executing tool: {str(e)}"}
            
    def run(self, patient_pdf_paths: List[str]) -> str:
        """Executes the agent loop to process the PDFs and return a structured summary."""
        logger.info(f"Starting agent run for {len(patient_pdf_paths)} documents.")
        
        messages = [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": f"Please generate a discharge summary draft based on the following patient source notes: {patient_pdf_paths}. Make sure to read them first using your tools."}
        ]
        
        tools_schema = [
            {
                "type": "function",
                "function": {
                    "name": "extract_text_from_pdf",
                    "description": "Extracts text content from a given PDF file path.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "pdf_path": {"type": "string"}
                        },
                        "required": ["pdf_path"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "lookup_drug_interactions",
                    "description": "Checks for known drug interactions among a list of medications.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "medications": {
                                "type": "array",
                                "items": {"type": "string"}
                            }
                        },
                        "required": ["medications"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "flag_for_clinician_review",
                    "description": "Escalates a clinical safety concern, missing data, or conflict for human review.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "reason": {"type": "string"},
                            "severity": {"type": "string", "enum": ["low", "medium", "high", "critical"]}
                        },
                        "required": ["reason", "severity"]
                    }
                }
            }
        ]
        
        step = 0
        while step < self.max_steps:
            step += 1
            logger.info(f"Agent Step {step}/{self.max_steps}")
            
            response = self._call_llm(
                messages=messages,
                tools=tools_schema,
                tool_choice="auto"
            )
            
            message = response.choices[0].message
            messages.append(message)
            
            if message.tool_calls:
                for tool_call in message.tool_calls:
                    tool_msg = self._execute_tool(tool_call)
                    messages.append(tool_msg)
            else:
                logger.info("Agent finished reasoning, extracting structured schema...")
                structured_response = self._call_llm(
                    messages=messages + [{"role": "user", "content": "Now output the final structured JSON matching the DischargeSummary schema."}],
                    response_format={"type": "json_object"}
                )
                
                final_json = structured_response.choices[0].message.content
                return final_json
                
        logger.error("Hit maximum step limit. Returning partial or error state.")
        return '{"error": "Agent loop exceeded maximum steps."}'
