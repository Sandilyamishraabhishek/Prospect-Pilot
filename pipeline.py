import os
import time
import requests
from typing import List, Dict, Optional


def _retry_request(method: str, url: str, max_retries: int = 3, backoff: float = 1.5, **kwargs) -> requests.Response:
    """
    Makes an HTTP request with exponential backoff retry logic.
    Raises the last exception if all retries fail.
    """
    last_exc = None
    for attempt in range(max_retries):
        try:
            response = requests.request(method, url, timeout=15, **kwargs)
            response.raise_for_status()
            return response
        except requests.exceptions.HTTPError as e:
            # Don't retry on client errors (4xx) except 429 (rate limit)
            if e.response is not None and e.response.status_code != 429 and e.response.status_code < 500:
                raise
            last_exc = e
        except requests.exceptions.RequestException as e:
            last_exc = e

        wait = backoff ** attempt
        print(f"  [Retry {attempt + 1}/{max_retries}] Waiting {wait:.1f}s before next attempt...")
        time.sleep(wait)

    raise last_exc


class OceanIOClient:
    """
    Stage 1: Ocean.io
    Finds lookalike companies based on a seed domain.
    Docs: https://docs.ocean.io
    """
    def __init__(self, api_key: str):
        self.api_key = api_key
        self.base_url = "https://api.ocean.io/v1"
        self.headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }

    def get_lookalike_domains(self, seed_domain: str, limit: int = 5) -> List[str]:
        """Expands the seed domain into a list of lookalike company domains."""
        url = f"{self.base_url}/lookalike"
        payload = {
            "domain": seed_domain,
            "limit": limit
        }

        try:
            response = _retry_request("POST", url, json=payload, headers=self.headers)
            data = response.json()
            domains = [company.get("domain") for company in data.get("lookalikes", []) if company.get("domain")]
            return domains
        except Exception as e:
            print(f"  [Ocean.io ERROR] Could not fetch lookalikes for '{seed_domain}': {e}")
            return []


class ProspeoClient:
    """
    Stage 2: Prospeo
    Finds decision-makers (C-suite/VP) and their LinkedIn URLs for a given domain.
    Docs: https://prospeo.io/api
    """
    def __init__(self, api_key: str):
        self.api_key = api_key
        self.base_url = "https://api.prospeo.io"
        self.headers = {
            "X-KEY": self.api_key,
            "Content-Type": "application/json"
        }

    def find_decision_makers(self, domain: str) -> List[Dict[str, str]]:
        """Returns a list of dicts with 'name', 'title', and 'linkedin_url'."""
        url = f"{self.base_url}/search/person"
        payload = {
            "company": {
                "domain": domain
            },
            "job_titles": ["CEO", "Founder", "VP", "Director", "Head of"],
            "limit": 3
        }

        try:
            response = _retry_request("POST", url, json=payload, headers=self.headers)
            data = response.json()
            decision_makers = []
            for person in data.get("response", {}).get("data", []):
                linkedin = person.get("linkedin") or person.get("linkedin_url")
                if linkedin:
                    decision_makers.append({
                        "name": person.get("full_name", "Unknown"),
                        "title": person.get("job_title", "Unknown"),
                        "linkedin_url": linkedin
                    })
            return decision_makers
        except Exception as e:
            print(f"  [Prospeo ERROR] Could not find decision makers for '{domain}': {e}")
            return []


class EazyreachClient:
    """
    Stage 3: Eazyreach
    Resolves LinkedIn profile URLs into verified work emails.
    Docs: https://eazyreach.app/api-docs
    """
    def __init__(self, api_key: str):
        self.api_key = api_key
        self.base_url = "https://api.eazyreach.app/v1"
        self.headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        self._call_delay = 0.5  # Polite rate-limiting: 0.5s between calls

    def resolve_email(self, linkedin_url: str) -> Optional[str]:
        """Takes a LinkedIn URL and returns a verified work email, or None if not found."""
        url = f"{self.base_url}/enrich"
        payload = {
            "linkedin_url": linkedin_url
        }

        try:
            time.sleep(self._call_delay)  # Rate limiting
            response = _retry_request("POST", url, json=payload, headers=self.headers)
            data = response.json()
            email = data.get("email") or data.get("work_email")
            return email if email else None
        except Exception as e:
            print(f"  [Eazyreach ERROR] Could not resolve email for '{linkedin_url}': {e}")
            return None


class BrevoClient:
    """
    Stage 4: Brevo (formerly Sendinblue)
    Sends personalized transactional outreach emails.
    Docs: https://developers.brevo.com/reference/sendtransacemail
    """
    def __init__(self, api_key: str, sender_name: str, sender_email: str):
        self.api_key = api_key
        self.sender_name = sender_name
        self.sender_email = sender_email
        self.base_url = "https://api.brevo.com/v3"
        self.headers = {
            "api-key": self.api_key,
            "Content-Type": "application/json",
            "Accept": "application/json"
        }

    def send_email(self, to_email: str, to_name: str, subject: str, content: str) -> bool:
        """Sends a transactional HTML email via Brevo. Returns True on success."""
        url = f"{self.base_url}/smtp/email"
        payload = {
            "sender": {"name": self.sender_name, "email": self.sender_email},
            "to": [{"email": to_email, "name": to_name}],
            "subject": subject,
            "htmlContent": content
        }

        try:
            _retry_request("POST", url, json=payload, headers=self.headers)
            return True
        except Exception as e:
            print(f"  [Brevo ERROR] Failed to send email to '{to_email}': {e}")
            return False
