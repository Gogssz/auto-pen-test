import os
import sys
import json
import docker

# Add parent directory to path to import scope_engine
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from scope_engine import ScopeEngine

class KatanaWrapper:
    def __init__(self, scope_engine: ScopeEngine):
        self.client = docker.from_env()
        self.scope_engine = scope_engine
        self.image = "projectdiscovery/katana:latest"

    def crawl(self, target_url):
        """
        Runs Katana in an ephemeral container to crawl the target.
        """
        # 1. Validate Scope
        is_allowed, reason = self.scope_engine.is_in_scope(target_url)
        if not is_allowed:
            return {"error": f"Out of scope: {reason}"}

        print(f"[Katana] Starting crawl for: {target_url}")
        
        try:
            # 2. Run Container
            # -silent: minimal output
            # -json: structured output
            # -nc: no color
            container = self.client.containers.run(
                self.image,
                command=f"-u {target_url} -silent -json -nc -headless -jc",
                detach=True,
                remove=True
            )
            
            # 3. Collect Output
            logs = container.logs(stream=True)
            endpoints = []
            for line in logs:
                try:
                    data = json.loads(line.decode('utf-8'))
                    url = data.get('request', {}).get('endpoint')
                    if url:
                        # 4. Filter discovered endpoints against scope
                        inner_allowed, _ = self.scope_engine.is_in_scope(url)
                        if inner_allowed:
                            endpoints.append(url)
                except json.JSONDecodeError:
                    continue
            
            return {"endpoints": list(set(endpoints))}
            
        except Exception as e:
            return {"error": str(e)}

if __name__ == "__main__":
    # Test
    scope = ScopeEngine(allowed_domains=["gogssz.cloud", "example.com"])
    katana = KatanaWrapper(scope)
    result = katana.crawl("https://example.com")
    print(json.dumps(result, indent=2))
