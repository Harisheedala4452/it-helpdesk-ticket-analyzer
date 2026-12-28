# IT Helpdesk Ticket Analyzer

Dependency-free Python tool that parses helpdesk tickets from CSV, computes
resolution times and SLA breaches, and writes JSON + Markdown reports.

> Sample tickets are synthetic, created for learning/demo purposes.

## SLA targets (hours to resolution)
| Priority | Target |
|---|---|
| P1 | 4 |
| P2 | 8 |
| P3 | 24 |
| P4 | 72 |

Open tickets (no `resolved_at`) are counted separately and excluded from
resolution-time averages.

## Run
```bash
python3 -m ticket_analyzer --csv data/sample_tickets.csv --out-dir outputs
cat outputs/report.md
```

## Test
```bash
python3 -m unittest discover -s tests -v
```

## Skills demonstrated
Python CSV/datetime parsing, data aggregation, SLA metrics, JSON/Markdown
reporting, CLI design, unit testing.

## Status (Dec 28, 2026)
Local demo project with synthetic data; not deployed anywhere. Unit tests verified locally Dec 28, 2026: 3/3 pass (`python3 -m unittest discover -s tests -v`). GitHub Actions CI workflow (`.github/workflows/ci.yml`) added Dec 28; first GitHub run pending push.
