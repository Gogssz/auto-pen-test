import docker
import json
import os
import sys

# Add parent directory to path to import scope_engine
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from scope_engine import ScopeEngine

class HttpxWrapper:
    def __init__(self, scope_engine: ScopeEngine):
        self.client = docker.from_env()
        self.scope_engine = scope_engine
        self.image = "projectdiscovery/httpx:latest"

    def probe(self, urls):
        """
        Runs httpx on a list of URLs to check status and metadata.
        """
        # 1. Filter Scope
        valid_urls = []
        for url in urls:
            allowed, _ = self.scope_engine.is_in_scope(url)
            if allowed:
                valid_urls.append(url)
        
        if not valid_urls:
            return {"error": "No in-scope URLs provided"}

        print(f"[httpx] Probing {len(valid_urls)} endpoints...")
        
        # Write URLs to a temporary file for httpx to read
        input_file_path = "/tmp/httpx_input.txt"
        with open(input_file_path, "w") as f:
            for url in valid_urls:
                f.write(f"{url}\n")
        
        try:
            # 2. Run Container
            # -sc: status code
            # -td: title
            # -cl: content length
            # -server: server header
            # -json: structured output
            container = self.client.containers.run(
                self.image,
                command=f"-l /tmp/input.txt -sc -td -cl -server -json -silent",
                volumes={input_file_path: {'bind': '/tmp/input.txt', 'mode': 'ro'}},
                detach=True,
                remove=True
            )
            
            # 3. Collect Output
            logs = container.logs(stream=True)
            results = []
            for line in logs:
                try:
                    data = json.loads(line.decode('utf-8'))
                    results.append({
                        "url": data.get("url"),
                        "status_code": data.get("status-code"),
                        "title": data.get("title"),
                        "server": data.get("server"),
                        "content_length": data.get("content-length"),
                        "content_type": data.get("content-type")
                    })
                except json.JSONDecodeError:
                    continue
            
            return {"results": results}
            
        except Exception as e:
            return {"error": str(e)}

if __name__ == "__main__":
    # Test
    from scope_engine import ScopeEngine
    scope = ScopeEngine(allowed_domains=["example.com"])
    httpx = HttpxWrapper(scope)
    result = httpx.probe(["https://example.com", "http://example.com/invalid"])
    print(json.dumps(result, indent=2))
