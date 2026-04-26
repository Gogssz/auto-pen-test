import os
import sys
import json
from typing import List, Dict

# Add parent directory to path to import models and llm_client
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from llm_client import LLMClient

class AnalyzerAgent:
    def __init__(self, llm_client: LLMClient):
        self.llm = llm_client

    def analyze_endpoints(self, endpoints: List[str]) -> Dict:
        """
        Classifies endpoints into categories (Web UI, REST API, GraphQL, Static Asset).
        Prioritizes endpoints based on potential attack surface.
        """
        system_prompt = """
        You are the 'Analyzer Agent' in an Agentic PenTest Tool.
        Your task is to take a list of discovered endpoints and classify them for further testing.
        
        Classification Categories:
        - Web UI (HTML pages, Login forms, dashboards)
        - REST API (JSON/XML endpoints, CRUD operations)
        - GraphQL (Endpoints containing /graphql)
        - Static Asset (Images, CSS, JS, Fonts - low priority)
        - Sensitive (Config files, .env, .git, etc. - high priority)
        
        Return the result as a structured JSON object:
        {
          "classifications": [
            {
              "url": "...",
              "category": "...",
              "priority": 1-5 (5 is highest),
              "reasoning": "..."
            }
          ]
        }
        """
        
        user_prompt = f"Endpoints to analyze:\n" + "\n".join(endpoints)
        
        print(f"[Analyzer] Analyzing {len(endpoints)} endpoints with LLM...")
        
        response_json = self.llm.get_structured_json(system_prompt, user_prompt)
        
        try:
            return json.loads(response_json)
        except json.JSONDecodeError:
            print("[Analyzer] Error: LLM returned invalid JSON.")
            return {"error": "Invalid JSON from LLM", "raw": response_json}

if __name__ == "__main__":
    pass
    # Test
    # client = LLMClient()
    # analyzer = AnalyzerAgent(client)
    # result = analyzer.analyze_endpoints(["https://example.com/", "https://example.com/api/v1/user"])
    # print(json.dumps(result, indent=2))
