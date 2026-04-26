import os
import sys
import time
import json
from typing import TypedDict, List, Dict, Any
from datetime import datetime

# Import our components
from scope_engine import ScopeEngine
from hitl_manager import HITLManager
from llm_client import LLMClient
from models import ScanState, Finding, Evidence

# Import Wrappers
from wrappers.katana_wrapper import KatanaWrapper
from wrappers.httpx_wrapper import HttpxWrapper
from wrappers.ffuf_wrapper import FfufWrapper
from wrappers.nuclei_wrapper import NucleiWrapper

# Import Agents
from agents.analyzer_agent import AnalyzerAgent
from agents.tester_agent import TesterAgent
from agents.validator_agent import ValidatorAgent
from agents.reporter_agent import ReporterAgent

# --- AGENT STATE ---
class AgentState(TypedDict):
    scan_id: str
    target_url: str
    scope: ScopeEngine
    hitl: HITLManager
    llm: LLMClient
    endpoints: List[str]
    classifications: List[Dict]
    raw_findings: List[Dict]
    validated_findings: List[Finding]
    status: str
    history: List[str]

# --- NODES ---

def scout_node(state: AgentState):
    """
    Scout Node: Discovery phase.
    """
    print(f"\n[PHASE] SCOUT: Initiating discovery for {state['target_url']}")
    
    if state['hitl'].request_approval(f"SCOUT-{state['scan_id']}", f"Run Katana crawler on {state['target_url']}"):
        katana = KatanaWrapper(state['scope'])
        result = katana.crawl(state['target_url'])
        state['endpoints'].extend(result.get("endpoints", []))
        state['status'] = "scouted"
    else:
        state['status'] = "aborted"
    return state

def analyzer_node(state: AgentState):
    """
    Analyzer Node: Classification phase.
    """
    print(f"\n[PHASE] ANALYZE: Classifying {len(state['endpoints'])} endpoints")
    
    if state['hitl'].request_approval(f"ANALYZE-{state['scan_id']}", f"Analyze {len(state['endpoints'])} endpoints with LLM"):
        analyzer = AnalyzerAgent(state['llm'])
        result = analyzer.analyze_endpoints(state['endpoints'])
        state['classifications'] = result.get("classifications", [])
        state['status'] = "analyzed"
    return state

def tester_node(state: AgentState):
    """
    Tester Node: Safe testing phase.
    """
    print(f"\n[PHASE] TEST: Running safe checks on classified targets")
    
    if state['hitl'].request_approval(f"TEST-{state['scan_id']}", f"Run safe tests on {len(state['classifications'])} classified targets"):
        tester = TesterAgent(state['scope'])
        state['raw_findings'] = tester.run_tests(state['classifications'])
        state['status'] = "tested"
    return state

def validator_node(state: AgentState):
    """
    Validator Node: Findings validation phase.
    """
    print(f"\n[PHASE] VALIDATE: Reviewing {len(state['raw_findings'])} raw findings")
    
    if state['hitl'].request_approval(f"VALIDATE-{state['scan_id']}", f"Validate {len(state['raw_findings'])} findings with LLM"):
        validator = ValidatorAgent(state['llm'])
        state['validated_findings'] = validator.validate_findings(state['raw_findings'])
        state['status'] = "validated"
    return state

def reporter_node(state: AgentState):
    """
    Reporter Node: Final report generation.
    """
    print(f"\n[PHASE] REPORT: Generating artifacts")
    
    reporter = ReporterAgent()
    reporter.generate_json_report(state['scan_id'], state['validated_findings'])
    reporter.generate_html_report(state['scan_id'], state['validated_findings'])
    state['status'] = "completed"
    return state

# --- MAIN ORCHESTRATOR ---

def run_pipeline(target_url, allowed_domains):
    # 1. Initialize Components
    scope = ScopeEngine(allowed_domains=allowed_domains)
    hitl = HITLManager()
    llm = LLMClient()
    
    # 2. Initial State
    state: AgentState = {
        "scan_id": f"SCAN-{int(time.time())}",
        "target_url": target_url,
        "scope": scope,
        "hitl": hitl,
        "llm": llm,
        "endpoints": [],
        "classifications": [],
        "raw_findings": [],
        "validated_findings": [],
        "status": "initialized",
        "history": []
    }
    
    print(f"\n{'='*40}")
    print(f" APT ORCHESTRATOR: {state['scan_id']}")
    print(f"{'='*40}")

    # 3. Execution Flow
    pipeline = [scout_node, analyzer_node, tester_node, validator_node, reporter_node]
    
    for node in pipeline:
        if state['status'] == "aborted":
            break
        state = node(state)
        state['history'].append(node.__name__)

    print(f"\n[FINISH] Pipeline ended with status: {state['status']}")

if __name__ == "__main__":
    TARGET = os.getenv("TARGET_URL", "https://example.com")
    DOMAINS = os.getenv("ALLOWED_DOMAINS", "example.com").split(",")
    
    run_pipeline(TARGET, DOMAINS)
