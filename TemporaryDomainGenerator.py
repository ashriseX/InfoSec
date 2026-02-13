import os
import subprocess
import datetime
import re
from typing import List, Dict

class DomainGenerator:
    def __init__(self, domain_suffix: str = "temp.local"):
        self.domain_suffix = domain_suffix
        self.dns_records = {}  # Maps domain -> IP
        
    def generate_domain(self, base_name: str, days_valid: int = 7) -> str:
        """Generate a unique temporary domain name"""
        timestamp = datetime.datetime.now().strftime("%Y%m%d%H%M%S")
        unique_id = self._generate_unique_id()
        domain = f"{base_name}-{unique_id}.{self.domain_suffix}"
        
        # Set expiration date
        expiry = datetime.datetime.now() + datetime.timedelta(days=days_valid)
        self.dns_records[domain] = {
            "ip": self._get_random_ip(),
            "expiry": expiry.isoformat(),
            "created": datetime.datetime.now().isoformat()
        }
        
        return domain
    
    def _generate_unique_id(self) -> str:
        """Generate a short unique ID"""
        return os.urandom(4).hex()[:8]
    
    def _get_random_ip(self) -> str:
        """Generate a random private IP address"""
        return f"10.{os.urandom(2).hex()}.{os.urandom(1).hex()}.{os.urandom(1).hex()}"
    
    def update_dns(self, domain: str, ip: str) -> bool:
        """Update DNS record for a domain"""
        if domain in self.dns_records:
            self.dns_records[domain]["ip"] = ip
            return True
        return False
    
    def get_domains_by_expiry(self, days: int = 7) -> List[str]:
        """Get all domains expiring within specified days"""
        cutoff = datetime.datetime.now() + datetime.timedelta(days=days)
        return [d for d, info in self.dns_records.items() 
                if datetime.datetime.fromisoformat(info["expiry"]) <= cutoff]
    
    def cleanup_expired(self) -> int:
        """Remove expired domains"""
        now = datetime.datetime.now()
        expired = []
        for domain, info in self.dns_records.items():
            if now > datetime.datetime.fromisoformat(info["expiry"]):
                expired.append(domain)
        
        for domain in expired:
            del self.dns_records[domain]
        return len(expired)

# Example usage
def create_phishing_campaign(base_name: str, num_domains: int = 5) -> List[str]:
    generator = DomainGenerator()
    domains = []
    
    for i in range(num_domains):
        domain = generator.generate_domain(f"{base_name}-{i}")
        domains.append(domain)
        print(f"Generated domain: {domain}")
    
    return domains

# Advanced example with subdomain management
class SubdomainManager(DomainGenerator):
    def __init__(self, parent_domain: str, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.parent_domain = parent_domain
        self.subdomains = {}  # Maps parent domain -> list of subdomains
    
    def add_subdomain(self, parent: str, subdomain: str) -> bool:
        """Add a subdomain to a parent domain"""
        if parent not in self.subdomains:
            self.subdomains[parent] = []
        
        full_domain = f"{subdomain}.{parent}"
        if full_domain not in self.subdomains[parent]:
            self.subdomains[parent].append(full_domain)
            return True
        return False
    
    def get_subdomains(self, parent: str) -> List[str]:
        """Get all subdomains for a parent domain"""
        return self.subdomains.get(parent, [])

# Usage examples
if __name__ == "__main__":
    # Basic domain generation
    domains = create_phishing_campaign("gmail", 3)
    
    # Subdomain manager
    submgr = SubdomainManager("example.com")
    submgr.add_subdomain("example.com", "login")
    submgr.add_subdomain("example.com", "admin")
    print(submgr.get_subdomains("example.com"))
    
    # Cleanup expired domains
    expired = submgr.cleanup_expired()
    print(f"Cleaned up {expired} expired domains")