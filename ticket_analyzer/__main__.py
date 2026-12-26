import argparse, json
from pathlib import Path
from .analyzer import parse_tickets, analyze, render_markdown

def main(argv=None):
    ap = argparse.ArgumentParser(description="Analyze helpdesk tickets CSV")
    ap.add_argument("--csv", default="data/sample_tickets.csv")
    ap.add_argument("--out-dir", default="outputs")
    args = ap.parse_args(argv)
    metrics = analyze(parse_tickets(args.csv))
    out = Path(args.out_dir); out.mkdir(parents=True, exist_ok=True)
    (out / "metrics.json").write_text(json.dumps(metrics, indent=2), encoding="utf-8")
    (out / "report.md").write_text(render_markdown(metrics), encoding="utf-8")
    print(f"{metrics['total_tickets']} tickets, {metrics['sla_breaches']} SLA breaches. "
          f"Reports in {out}/")

if __name__ == "__main__":
    main()
