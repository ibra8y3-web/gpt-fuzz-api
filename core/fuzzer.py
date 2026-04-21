import json, requests
from typing import Dict, List
import subprocess

class SmartFuzzer:
    def __init__(self, spec: Dict, model: str, base_url: str):
        self.spec = spec
        self.model = model
        self.base_url = base_url.rstrip('/')
        
    def _call_llm(self, prompt: str) -> str:
        """Call local LLM via Ollama or OpenAI"""
        if self.model.startswith('gpt'):
            # Placeholder for OpenAI
            return '[]'
        else:
            # Use Ollama
            cmd = ['ollama', 'run', self.model, prompt]
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
            return result.stdout
    
    def generate_test_cases(self) -> List[Dict]:
        """Use LLM to generate business-logic-aware test cases"""
        endpoints = []
        for path, methods in self.spec.get('paths', {}).items():
            for method, details in methods.items():
                endpoints.append({
                    "path": path,
                    "method": method.upper(),
                    "summary": details.get('summary', ''),
                    "params": details.get('parameters', [])
                })
        
        prompt = f"""You are an API security expert. Given these endpoints from an OpenAPI spec:
{json.dumps(endpoints, indent=2)}

Generate 5 smart fuzz test cases that test BUSINESS LOGIC flaws, not just injection.
Examples: negative amounts on /refund, transferring to same account, date in future for 'created_at'.

Return ONLY a JSON array like:
[{{"endpoint": "/refund", "method": "POST", "payload": {{"amount": -100}}, "reason": "Test negative refund", "risk": 9}}]
"""
        llm_out = self._call_llm(prompt)
        try:
            # Extract JSON from LLM output
            start = llm_out.find('[')
            end = llm_out.rfind(']') + 1
            return json.loads(llm_out[start:end])
        except:
            # Fallback dummy case
            return [{"endpoint": "/test", "method": "POST", "payload": {"amount": -1}, "reason": "Negative amount", "risk": 8}]
    
    def run_tests(self, test_cases: List[Dict]) -> List[Dict]:
        results = []
        for case in test_cases:
            url = self.base_url + case['endpoint']
            try:
                if case['method'] == 'GET':
                    r = requests.get(url, params=case.get('payload', {}), timeout=5)
                else:
                    r = requests.request(case['method'], url, json=case.get('payload', {}), timeout=5)
                
                results.append({
                    "endpoint": case['endpoint'],
                    "method": case['method'],
                    "payload": case['payload'],
                    "status": r.status_code,
                    "reason": case['reason'],
                    "risk_score": case['risk'] if r.status_code == 200 else case['risk'] - 3,
                    "response": r.text[:200]
                })
            except Exception as e:
                results.append({
                    "endpoint": case['endpoint'],
                    "method": case['method'],
                    "payload": case['payload'],
                    "status": "ERROR",
                    "reason": case['reason'],
                    "risk_score": 0,
                    "response": str(e)
                })
        return results
