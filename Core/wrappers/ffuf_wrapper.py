import docker
import json
import os
import sys

# Add parent directory to path to import scope_engine
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from scope_engine import ScopeEngine

class FfufWrapper:
    def __init__(self, scope_engine: ScopeEngine):
        self.client = docker.from_env()
        self.scope_engine = scope_engine
        self.image = "ghcr.io/ffuf/ffuf:latest"
        self.wordlist_path = "/app/data/common.txt"

    def fuzz(self, target_url):
        """
        Runs ffuf on a target URL with a safe wordlist.
        """
        if "FUZZ" not in target_url:
            if target_url.endswith("/"):
                target_url += "FUZZ"
            else:
                target_url += "/FUZZ"

        # 1. Validate Scope
        is_allowed, reason = self.scope_engine.is_in_scope(target_url.replace("FUZZ", "test"))
        if not is_allowed:
            return {"error": f"Out of scope: {reason}"}

        print(f"[ffuf] Fuzzing: {target_url}")
        
        # Ensure wordlist exists on host for mounting
        host_wordlist = os.path.abspath(os.path.join(os.path.dirname(os.path.dirname(__file__)), "data/common.txt"))

        try:
            # 2. Run Container
            # -w: wordlist
            # -u: target url
            # -json: structured output
            # -mc 200,204,301,302: filter by status code
            container = self.client.containers.run(
                self.image,
                command=f"-w /tmp/wordlist.txt -u {target_url} -mc 200,204,301,302 -s -json",
                volumes={host_wordlist: {'bind': '/tmp/wordlist.txt', 'mode': 'ro'}},
                detach=True,
                remove=True
            )
            
            # 3. Collect Output
            logs = container.logs(stream=True)
            results = []
            for line in logs:
                try:
                    data = json.loads(line.decode('utf-8'))
                    # ffuf returns a full report object or individual results depending on version
                    # Usually it's one JSON object at the end if we use -o, but we are streaming logs
                    results.append(data)
                except json.JSONDecodeError:
                    continue
            
            return {"results": results}
            
        except Exception as e:
            return {"error": str(e)}

if __name__ == "__main__":
    # Test
    scope = ScopeEngine(allowed_domains=["example.com"])
    ffuf = FfufWrapper(scope)
    # result = ffuf.fuzz("https://example.com/")
    # print(json.dumps(result, indent=2))
