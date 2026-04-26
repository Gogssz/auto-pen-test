from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime

class Evidence(BaseModel):
    type: str = Field(..., description="Type of evidence: request, response, screenshot, log")
    content: str = Field(..., description="The actual evidence content or path to artifact")
    description: Optional[str] = None

class Finding(BaseModel):
    id: str = Field(..., description="Unique identifier for the finding")
    title: str = Field(..., description="Short descriptive title")
    description: str = Field(..., description="Detailed description of the vulnerability")
    severity: str = Field(..., description="Critical, High, Medium, Low, Info")
    confidence: str = Field(..., description="Confirmed, Likely, Potential")
    target_url: str = Field(..., description="The URL where the finding was detected")
    tool_provenance: str = Field(..., description="The tool(s) that discovered/validated this")
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    owasp_mapping: Optional[str] = None
    remediation: Optional[str] = None
    evidence: List[Evidence] = []
    metadata: Dict[str, Any] = {}

class ScanState(BaseModel):
    scan_id: str
    target_root: str
    status: str = "initialized" # initialized, scouting, analyzing, testing, validating, reporting, completed, aborted
    discovered_endpoints: List[str] = []
    findings: List[Finding] = []
    logs: List[Dict[str, Any]] = []
    start_time: datetime = Field(default_factory=datetime.utcnow)
    end_time: Optional[datetime] = None

# Example Usage
if __name__ == "__main__":
    f = Finding(
        id="FIND-001",
        title="Missing Security Header: X-Frame-Options",
        description="The X-Frame-Options header was not found in the response.",
        severity="Low",
        confidence="Confirmed",
        target_url="https://example.com/",
        tool_provenance="Nuclei",
        owasp_mapping="A05:2021-Security Misconfiguration",
        evidence=[
            Evidence(type="response", content="HTTP/1.1 200 OK\nContent-Type: text/html...")
        ]
    )
    print(f.json(indent=2))
