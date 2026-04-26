import urllib.parse
import ipaddress
import re

class ScopeEngine:
    def __init__(self, allowed_domains=None, allowed_ips=None, forbidden_paths=None):
        self.allowed_domains = set(allowed_domains) if allowed_domains else set()
        self.allowed_ips = set(allowed_ips) if allowed_ips else set()
        self.forbidden_paths = [re.compile(p) for p in forbidden_paths] if forbidden_paths else []
        
        # Default forbidden networks (RFC1918, Link-local, Loopback, Multicast, etc.)
        self.forbidden_networks = [
            ipaddress.ip_network('127.0.0.0/8'),     # Loopback
            ipaddress.ip_network('10.0.0.0/8'),      # Private
            ipaddress.ip_network('172.16.0.0/12'),   # Private
            ipaddress.ip_network('192.168.0.0/16'),  # Private
            ipaddress.ip_network('169.254.0.0/16'),  # Link-local
            ipaddress.ip_network('224.0.0.0/4'),     # Multicast
            ipaddress.ip_network('::1/128'),         # IPv6 Loopback
            ipaddress.ip_network('fe80::/10'),       # IPv6 Link-local
            ipaddress.ip_network('100.64.0.0/10'),   # Carrier-grade NAT
        ]

    def is_in_scope(self, url):
        """
        Validates if a URL is within the allowed scope and not in forbidden zones.
        """
        parsed = urllib.parse.urlparse(url)
        hostname = parsed.hostname
        
        if not hostname:
            return False, "Invalid hostname"

        # 1. Check Forbidden Networks (if hostname is an IP)
        try:
            ip_addr = ipaddress.ip_address(hostname)
            for network in self.forbidden_networks:
                if ip_addr in network:
                    return False, f"Forbidden network detected: {network}"
            
            # If it's a valid IP, check if it's in the allowed list
            if str(ip_addr) not in self.allowed_ips:
                return False, "IP address not in allowed list"
            
        except ValueError:
            # Hostname is a domain name
            # 2. Check Allowed Domains
            domain_allowed = False
            for allowed in self.allowed_domains:
                if hostname == allowed or hostname.endswith('.' + allowed):
                    domain_allowed = True
                    break
            
            if not domain_allowed:
                return False, f"Domain '{hostname}' is not in allowed scope"

        # 3. Check Forbidden Paths
        path = parsed.path
        for pattern in self.forbidden_paths:
            if pattern.search(path):
                return False, f"Path '{path}' matches a forbidden pattern"

        return True, "URL is in scope"

# Example Usage & Test
if __name__ == "__main__":
    # Configure a test scope
    scope = ScopeEngine(
        allowed_domains=["example.com", "gogssz.cloud"],
        forbidden_paths=[r"/logout", r"/admin/delete"]
    )
    
    test_urls = [
        "https://example.com/api/v1",           # OK
        "https://sub.example.com/test",         # OK
        "https://malicious.com/payload",        # FAIL (Domain)
        "https://127.0.0.1/admin",               # FAIL (Network)
        "https://169.254.169.254/metadata",     # FAIL (Network)
        "https://example.com/logout",           # FAIL (Path)
        "http://gogssz.cloud/apt/interface"     # OK
    ]
    
    for u in test_urls:
        allowed, reason = scope.is_in_scope(u)
        print(f"[{'PASSED' if allowed else 'BLOCKED'}] {u} - {reason}")
