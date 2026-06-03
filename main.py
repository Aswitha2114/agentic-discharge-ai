import os
import argparse
from src.agent.core import DischargeSummaryAgent

def main():
    # Load environment variables from .env file
    try:
        from dotenv import load_dotenv
        load_dotenv()
    except ImportError:
        pass

    parser = argparse.ArgumentParser(description="Professional Discharge Summary Agent")
    parser.add_argument("--pdfs", nargs="+", required=True, help="Paths to patient PDF files")
    args = parser.parse_args()
    
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        print("ERROR: GEMINI_API_KEY environment variable not set.")
        print("Please set it or create a .env file based on .env.example")
        return

    print("Initializing Discharge Summary Agent...")
    agent = DischargeSummaryAgent(api_key=api_key)
    
    print(f"Processing documents: {args.pdfs}")
    result = agent.run(args.pdfs)
    
    print("\n" + "="*50)
    print("FINAL DISCHARGE SUMMARY DRAFT")
    print("="*50 + "\n")
    print(result)

if __name__ == "__main__":
    main()
