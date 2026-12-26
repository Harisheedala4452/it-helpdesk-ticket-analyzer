import csv
from collections import Counter, defaultdict
from datetime import datetime

SLA_HOURS = {"P1": 4, "P2": 8, "P3": 24, "P4": 72}

def parse_tickets(csv_path):
    with open(csv_path, newline="", encoding="utf-8") as f:
        tickets = list(csv.DictReader(f))
    for t in tickets:
        t["created_at"] = datetime.fromisoformat(t["created_at"])
        t["resolved_at"] = datetime.fromisoformat(t["resolved_at"]) if t["resolved_at"] else None
        t["resolution_hours"] = (
            round((t["resolved_at"] - t["created_at"]).total_seconds() / 3600, 2)
            if t["resolved_at"] else None)
        target = SLA_HOURS.get(t["priority"])
        t["sla_target_hours"] = target
        t["sla_breached"] = bool(
            t["resolution_hours"] is not None and target is not None
            and t["resolution_hours"] > target)
    return tickets

def _group_stats(tickets, key):
    groups = defaultdict(list)
    for t in tickets:
        groups[t[key]].append(t)
    result = {}
    for name, items in sorted(groups.items()):
        resolved = [i for i in items if i["resolution_hours"] is not None]
        result[name] = {
            "tickets": len(items),
            "open": sum(1 for i in items if i["resolved_at"] is None),
            "sla_breaches": sum(1 for i in items if i["sla_breached"]),
            "avg_resolution_hours": round(
                sum(i["resolution_hours"] for i in resolved) / len(resolved), 2) if resolved else None,
        }
    return result

def analyze(tickets):
    resolved = [t for t in tickets if t["resolution_hours"] is not None]
    breaches = [t for t in tickets if t["sla_breached"]]
    return {
        "total_tickets": len(tickets),
        "open_tickets": sum(1 for t in tickets if t["resolved_at"] is None),
        "resolved_tickets": len(resolved),
        "sla_breaches": len(breaches),
        "sla_breach_rate_pct": round(100 * len(breaches) / len(resolved), 2) if resolved else 0.0,
        "avg_resolution_hours": round(
            sum(t["resolution_hours"] for t in resolved) / len(resolved), 2) if resolved else None,
        "breached_ticket_ids": [t["ticket_id"] for t in breaches],
        "by_priority": _group_stats(tickets, "priority"),
        "by_category": _group_stats(tickets, "category"),
        "by_assignee": _group_stats(tickets, "assignee"),
        "status_counts": dict(Counter(t["status"] for t in tickets)),
    }

def render_markdown(metrics):
    lines = ["# Helpdesk Ticket Report", "",
             "_Generated from synthetic sample data for demo purposes._", "",
             f"- Total tickets: **{metrics['total_tickets']}**",
             f"- Open: **{metrics['open_tickets']}**  Resolved: **{metrics['resolved_tickets']}**",
             f"- Average resolution: **{metrics['avg_resolution_hours']} hours**",
             f"- SLA breaches: **{metrics['sla_breaches']}** "
             f"({metrics['sla_breach_rate_pct']}% of resolved) "
             f"{metrics['breached_ticket_ids']}", ""]
    for title, key in [("By priority", "by_priority"), ("By category", "by_category"),
                       ("By assignee", "by_assignee")]:
        lines += [f"## {title}", "",
                  "| Group | Tickets | Open | SLA breaches | Avg resolution (h) |",
                  "|---|---:|---:|---:|---:|"]
        for name, s in metrics[key].items():
            lines.append(f"| {name} | {s['tickets']} | {s['open']} | "
                         f"{s['sla_breaches']} | {s['avg_resolution_hours']} |")
        lines.append("")
    return "\n".join(lines)
