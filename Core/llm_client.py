import os
import json
from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage, SystemMessage

class LLMClient:
    def __init__(self, provider="openai", model_name=None):
        self.provider = provider
        
        if provider == "openai":
            api_key = os.getenv("OPENAI_API_KEY")
            if not api_key:
                print("[LLM] WARNING: OPENAI_API_KEY not found. Using Mock Mode.")
                self.llm = None
                return

            base_url = os.getenv("OPENAI_API_BASE", "https://api.openai.com/v1")
            model = model_name or "gpt-4-turbo"
            
            self.llm = ChatOpenAI(
                api_key=api_key,
                base_url=base_url,
                model=model,
                temperature=0
            )
        else:
            raise ValueError(f"Provider {provider} not supported in Phase 1.0")

    def chat(self, system_prompt, user_prompt):
        """
        Sends a simple chat request to the LLM.
        """
        messages = [
            SystemMessage(content=system_prompt),
            HumanMessage(content=user_prompt)
        ]
        
        try:
            if not os.getenv("OPENAI_API_KEY") or "Error" in str(self.llm):
                return self._get_mock_response(system_prompt, user_prompt)
            response = self.llm.invoke(messages)
            return response.content
        except Exception as e:
            print(f"[LLM] Error: {e}. Falling back to mock.")
            return self._get_mock_response(system_prompt, user_prompt)

    def _get_mock_response(self, system_prompt, user_prompt):
        """Provides simulated responses for testing."""
        if "Analyzer" in system_prompt:
            return json.dumps({
                "classifications": [
                    {"url": "http://juice_shop:3000/#/", "category": "Web UI", "priority": 5, "reasoning": "Main entry point"},
                    {"url": "http://juice_shop:3000/api/Users", "category": "REST API", "priority": 5, "reasoning": "Sensitive API endpoint"}
                ]
            })
        if "Validator" in system_prompt:
            return json.dumps({
                "validated": [
                    {"id": "FIND-MOCK", "title": "Insecure Security Header", "severity": "Medium", "confidence": "Confirmed", "description": "Mocked validation for lab testing.", "remediation": "Fix headers.", "owasp_mapping": "A05:2021"}
                ]
            })
        return "Mock response active."

    def get_structured_json(self, system_prompt, user_prompt):
        """
        Wraps the response to ensure it's valid JSON.
        """
        # In a real implementation, we would use .with_structured_output()
        # For Phase 1.0, we'll use a strong system prompt and a cleanup step.
        raw = self.chat(system_prompt, user_prompt)
        
        # Simple JSON extraction from markdown if needed
        if "```json" in raw:
            raw = raw.split("```json")[1].split("```")[0].strip()
        elif "```" in raw:
            raw = raw.split("```")[1].split("```")[0].strip()
            
        return raw

if __name__ == "__main__":
    # Test (will likely fail without key, but logic check)
    client = LLMClient()
    # print(client.chat("You are a helpful assistant.", "Hello!"))
