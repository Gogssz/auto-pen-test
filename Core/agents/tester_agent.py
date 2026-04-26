import os
import sys
import json
from typing import List, Dict

# Add parent directory to path to import wrappers
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from wrappers.nuclei_wrapper import NucleiWrapper
from wrappers.httpx_wrapper import HttpxWrapper
from scope_engine import ScopeEngine

class TesterAgent:
    def __init__(self, scope_engine: ScopeEngine):
        self.scope = scope_engine
        self.nuclei = NucleiWrapper(scope_engine)
        self.httpx = HttpxWrapper(scope_engine)

    def run_tests(self, classifications: List[Dict]) -> List[Dict]:
        """
        Runs safe tests on classified endpoints.
        """
        raw_findings = []
        
        # Group by category for efficient tool use
        for item in classifications:
            url = item.get("url")
            category = item.get("category")
            priority = item.get("priority", 1)
            
            print(f"[Tester] Testing {url} (Category: {category}, Priority: {priority})")
            
            # 1. Basic Probing (All categories)
            probe_result = self.httpx.probe([url])
            if "results" in probe_result:
                # Potential findings from metadata (e.g., Server header exposure)
                for res in probe_result["results"]:
                    if res.get("server"):
                        raw_findings.append({
                            "type": "Information Exposure",
                            "title": "Server Header Revealed",
                            "description": f"The server header '{res['server']}' is exposed.",
                            "target": url,
                            "severity": "Info",
                            "tool": "httpx"
                        })

            # 2. Vulnerability Scanning (Web, API, Sensitive)
            if category in ["Web UI", "REST API", "Sensitive"]:
                # Run safe Nuclei scan
                scan_result = self.nuclei.scan(url)
                if "findings" in scan_result:
                    for finding in scan_result["findings"]:
                        raw_findings.append({
                            "type": "Nuclei Finding",
                            "title": finding.get("info", {}).get("name"),
                            "description": finding.get("info", {}).get("description"),
                            "target": url,
                            "severity": finding.get("info", {}).get("severity"),
                            "tool": "nuclei",
                            "raw_data": finding
                        })

        return raw_findings

if __name__ == "__main__":
    pass
    # Test
    # scope = ScopeEngine(allowed_domains=["example.com"])
    # tester = TesterAgent(scope)
    # result = tester.run_tests([{"url": "https://example.com", "category": "Web UI"}])
    # print(json.dumps(result, indent=2))
