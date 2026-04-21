#!/usr/bin/env python3
import argparse, yaml, json, requests, os
from pathlib import Path
from rich.console import Console
from rich.table import Table
from .fuzzer import SmartFuzzer
from .reporter import HTMLReporter

console = Console()

def cmd_scan(args):
    with open(args.spec) as f:
        spec = yaml.safe_load(f)
    
    fuzzer = SmartFuzzer(spec, model=args.model, base_url=args.url)
    console.print(f"[bold green]Loaded OpenAPI spec:[/] {spec['info']['title']}")
    
    console.print("[yellow]Generating smart test cases with LLM...[/]")
    test_cases = fuzzer.generate_test_cases()
    
    out_file = Path(args.spec).with_suffix('.fuzz.json')
    out_file.write_text(json.dumps(test_cases, indent=2))
    console.print(f"[bold green]Saved {len(test_cases)} test cases to[/] {out_file}")

def cmd_run(args):
    spec_file = Path(args.spec)
    test_file = spec_file.with_suffix('.fuzz.json')
    
    if not test_file.exists():
        console.print("[red]Run 'gpt-fuzz scan' first to generate test cases[/]")
        return
    
    with open(args.spec) as f:
        spec = yaml.safe_load(f)
    test_cases = json.loads(test_file.read_text())
    
    fuzzer = SmartFuzzer(spec, model=args.model, base_url=args.url)
    console.print(f"[yellow]Running {len(test_cases)} fuzz tests...[/]")
    
    results = fuzzer.run_tests(test_cases)
    
    # Summary table
    table = Table(title="Fuzzing Results")
    table.add_column("Endpoint", style="cyan")
    table.add_column("Method")
    table.add_column("Status", style="magenta")
    table.add_column("Risk", style="red")
    
    high_risk = 0
    for r in results:
        risk = "HIGH" if r['risk_score'] > 7 else "MED" if r['risk_score'] > 4 else "LOW"
        if risk == "HIGH": high_risk += 1
        table.add_row(r['endpoint'], r['method'], str(r['status']), risk)
    
    console.print(table)
    console.print(f"[bold red]Found {high_risk} high-risk issues[/]")
    
    # Save results
    result_file = spec_file.with_suffix('.results.json')
    result_file.write_text(json.dumps(results, indent=2))
    console.print(f"Full results: {result_file}")

def cmd_report(args):
    result_file = Path(args.spec).with_suffix('.results.json')
    if not result_file.exists():
        console.print("[red]Run 'gpt-fuzz run' first[/]")
        return
    
    results = json.loads(result_file.read_text())
    reporter = HTMLReporter(results)
    out = Path(args.spec).with_suffix('.report.html')
    reporter.generate(out)
    console.print(f"[bold green]HTML report generated:[/] {out}")

def main():
    p = argparse.ArgumentParser(description="GPT-Fuzz-API: Smart API fuzzer using LLMs")
    p.add_argument("--spec", required=True, help="Path to openapi.yaml")
    p.add_argument("--url", required=True, help="Base URL of API to test")
    p.add_argument("--model", default="llama3.3", help="LLM model via Ollama or 'gpt-4'")
    
    sub = p.add_subparsers(dest="cmd", required=True)
    
    s = sub.add_parser("scan", help="Analyze spec and generate test cases")
    s.set_defaults(func=cmd_scan)
    
    r = sub.add_parser("run", help="Run fuzz tests")
    r.set_defaults(func=cmd_run)
    
    rep = sub.add_parser("report", help="Generate HTML report")
    rep.set_defaults(func=cmd_report)
    
    args = p.parse_args()
    args.func(args)

if __name__ == "__main__":
    main()
