import os
import sys
import json
from typing import List, Dict

# Add parent directory to path to import models and llm_client
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from llm_client import LLMClient
from models import Finding, Evidence

class ValidatorAgent:
    def __init__(self, llm_client: LLMClient):
        self.llm = llm_client

    def validate_findings(self, raw_findings: List[Dict]) -> List[Finding]:
        """
        Uses LLM to validate raw findings and promote them to structured Finding objects.
        """
        validated_findings = []
        
        system_prompt = """
        You are the 'Validator Agent' in an Agentic PenTest Tool.
        Your task is to review raw security findings and decide if they are legitimate or potential false positives.
        
        For each finding, determine:
        - Is it confirmed? (Confirmed, Likely, Potential)
        - What is the actual risk?
        - Suggest remediation steps.
        
        Return the result as a structured JSON object:
        {
          "validated": [
            {
              "id": "FIND-XXX",
              "title": "...",
              "severity": "Critical/High/Medium/Low/Info",
              "confidence": "Confirmed/Likely/Potential",
              "description": "...",
              "remediation": "...",
              "owasp_mapping": "..."
            }
          ]
        }
        """
        
        for idx, raw in enumerate(raw_findings):
            user_prompt = f"Finding to validate:\n{json.dumps(raw, indent=2)}"
            print(f"[Validator] Validating finding: {raw.get('title')}...")
            
            response_json = self.llm.get_structured_json(system_prompt, user_prompt)
            
            try:
                data = json.loads(response_json)
                for item in data.get("validated", []):
                    # Convert to Finding object
                    f = Finding(
                        id=f"FIND-{idx:03d}",
                        title=item.get("title"),
                        severity=item.get("severity"),
                        confidence=item.get("confidence"),
                        description=item.get("description"),
                        remediation=item.get("remediation"),
                        owasp_mapping=item.get("owasp_mapping"),
                        target_url=raw.get("target"),
                        tool_provenance=raw.get("tool"),
                        evidence=[
                            Evidence(type="log", content=json.dumps(raw.get("raw_data", raw)))
                        ]
                    )
                    validated_findings.append(f)
            except json.JSONDecodeError:
                print(f"[Validator] Error: Failed to validate finding {idx}.")
        
        return validated_findings

if __name__ == "__main__":
    pass
    # Test
    # client = LLMClient()
    # validator = ValidatorAgent(client)
    # result = validator.validate_findings([{"title": "Test", "target": "https://example.com", "tool": "nuclei"}])
    # print(result)
