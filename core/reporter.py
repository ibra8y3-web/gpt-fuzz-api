from pathlib import Path
import json

HTML_TEMPLATE = """<!DOCTYPE html>
<html>
<head><title>GPT-Fuzz Report</title>
<style>
body{font-family:Arial,sans-serif;margin:40px;background:#f5f5f5}
h1{color:#c00}
table{border-collapse:collapse;width:100%;background:white}
th,td{border:1px solid #ddd;padding:12px;text-align:left}
th{background:#c00;color:white}
.high{background:#ffcccc}
.med{background:#fff3cd}
.low{background:#d4edda}
</style>
</head>
<body>
<h1>GPT-Fuzz API Security Report</h1>
<table>
<tr><th>Endpoint</th><th>Method</th><th>Payload</th><th>Status</th><th>Risk</th><th>Reason</th></tr>
{rows}
</table>
</body></html>
"""

class HTMLReporter:
    def __init__(self, results):
        self.results = results
    
    def generate(self, out_path: Path):
        rows = ""
        for r in self.results:
            risk = "high" if r['risk_score'] > 7 else "med" if r['risk_score'] > 4 else "low"
            risk_text = "HIGH" if risk=="high" else "MED" if risk=="med" else "LOW"
            rows += f"<tr class='{risk}'><td>{r['endpoint']}</td><td>{r['method']}</td><td><code>{r['payload']}</code></td><td>{r['status']}</td><td>{risk_text}</td><td>{r['reason']}</td></tr>\n"
        
        html = HTML_TEMPLATE.format(rows=rows)
        out_path.write_text(html)
