import os
import json
from typing import List
from models import Finding

class ReporterAgent:
    def __init__(self, report_dir="/app/Reports"):
        self.report_dir = report_dir
        if not os.path.exists(self.report_dir):
            os.makedirs(self.report_dir)

    def generate_json_report(self, scan_id, findings: List[Finding]):
        """
        Generates a structured JSON report.
        """
        output_path = os.path.join(self.report_dir, f"report_{scan_id}.json")
        data = [f.dict() for f in findings]
        
        with open(output_path, "w") as f:
            json.dump({
                "scan_id": scan_id,
                "finding_count": len(findings),
                "findings": data
            }, f, indent=2, default=str)
        
        print(f"[Reporter] JSON report generated: {output_path}")
        return output_path

    def generate_html_report(self, scan_id, findings: List[Finding]):
        """
        Generates a premium HTML report.
        """
        output_path = os.path.join(self.report_dir, f"report_{scan_id}.html")
        
        findings_html = ""
        for f in findings:
            severity_class = f.severity.lower()
            findings_html += f"""
            <div class="finding card {severity_class}">
                <h3>{f.title} <span class="badge">{f.severity}</span></h3>
                <p><strong>Target:</strong> {f.target_url}</p>
                <p><strong>Confidence:</strong> {f.confidence}</p>
                <p><strong>Description:</strong> {f.description}</p>
                <p><strong>Remediation:</strong> {f.remediation}</p>
                <p><strong>OWASP:</strong> {f.owasp_mapping or 'N/A'}</p>
            </div>
            """

        html_content = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <title>APT Scan Report | {scan_id}</title>
            <style>
                body {{ font-family: 'Inter', sans-serif; background: #0a0a0c; color: #fff; padding: 2rem; }}
                .container {{ max-width: 1000px; margin: 0 auto; }}
                h1 {{ color: #00f2ff; border-bottom: 2px solid #00f2ff; padding-bottom: 0.5rem; }}
                .card {{ background: #16161a; border-radius: 12px; padding: 1.5rem; margin-bottom: 1.5rem; border-left: 5px solid #444; }}
                .critical {{ border-left-color: #ff4b2b; }}
                .high {{ border-left-color: #ff9d00; }}
                .medium {{ border-left-color: #ffea00; }}
                .low {{ border-left-color: #00ff88; }}
                .info {{ border-left-color: #00f2ff; }}
                .badge {{ font-size: 0.8rem; padding: 0.2rem 0.5rem; border-radius: 4px; background: rgba(255,255,255,0.1); float: right; }}
            </style>
        </head>
        <body>
            <div class="container">
                <h1>APT SECURITY REPORT</h1>
                <p>Scan ID: {scan_id}</p>
                <p>Total Findings: {len(findings)}</p>
                <hr>
                {findings_html}
            </div>
        </body>
        </html>
        """
        
        with open(output_path, "w") as f:
            f.write(html_content)
        
        print(f"[Reporter] HTML report generated: {output_path}")
        return output_path

if __name__ == "__main__":
    pass
    # Test
    # reporter = ReporterAgent()
    # reporter.generate_html_report("SCAN-TEST", [])
