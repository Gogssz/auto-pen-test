import docker
import json
import os
import sys

# Add parent directory to path to import scope_engine
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from scope_engine import ScopeEngine

class NucleiWrapper:
    def __init__(self, scope_engine: ScopeEngine):
        self.client = docker.from_env()
        self.scope_engine = scope_engine
        self.image = "projectdiscovery/nuclei:latest"

    def scan(self, target_url, severity=None):
        """
        Runs Nuclei on a target URL with safe templates.
        """
        # 1. Validate Scope
        is_allowed, reason = self.scope_engine.is_in_scope(target_url)
        if not is_allowed:
            return {"error": f"Out of scope: {reason}"}

        print(f"[Nuclei] Scanning: {target_url}")
        
        # Build command
        # -u: target
        # -silent: minimal output
        # -jsonl: structured output (JSON lines)
        # -it: include tags (safe-by-default logic)
        # -as: automatic scan
        cmd = f"-u {target_url} -jsonl -silent"
        
        # Phase 1.0: Force safe templates only
        # We can use tags like 'generic', 'exposure', 'misconfig' and exclude 'dos', 'bruteforce', 'intrusive'
        cmd += " -tags generic,exposure,misconfig,header -etags dos,bruteforce,intrusive"
        
        if severity:
            cmd += f" -severity {severity}"

        try:
            # 2. Run Container
            container = self.client.containers.run(
                self.image,
                command=cmd,
                detach=True,
                remove=True
            )
            
            # 3. Collect Output
            logs = container.logs(stream=True)
            findings = []
            for line in logs:
                try:
                    data = json.loads(line.decode('utf-8'))
                    findings.append(data)
                except json.JSONDecodeError:
                    continue
            
            return {"findings": findings}
            
        except Exception as e:
            return {"error": str(e)}

if __name__ == "__main__":
    # Test
    scope = ScopeEngine(allowed_domains=["example.com"])
    nuclei = NucleiWrapper(scope)
    # result = nuclei.scan("https://example.com")
    # print(json.dumps(result, indent=2))
