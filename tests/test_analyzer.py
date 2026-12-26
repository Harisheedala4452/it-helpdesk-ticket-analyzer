import tempfile, unittest
from pathlib import Path
from ticket_analyzer.analyzer import parse_tickets, analyze, render_markdown

CSV = """ticket_id,created_at,resolved_at,priority,category,status,assignee
T1,2026-01-01T09:00:00,2026-01-01T11:00:00,P1,Network,resolved,alex
T2,2026-01-01T09:00:00,2026-01-01T20:00:00,P2,Account,resolved,sam
T3,2026-01-02T09:00:00,,P3,Software,open,alex
"""

class AnalyzerTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.csv = Path(self.tmp.name) / "t.csv"; self.csv.write_text(CSV)
        self.tickets = parse_tickets(self.csv)
        self.metrics = analyze(self.tickets)
    def tearDown(self):
        self.tmp.cleanup()
    def test_resolution_and_sla(self):
        by_id = {t["ticket_id"]: t for t in self.tickets}
        self.assertEqual(by_id["T1"]["resolution_hours"], 2.0)
        self.assertFalse(by_id["T1"]["sla_breached"])   # P1 target 4h
        self.assertTrue(by_id["T2"]["sla_breached"])    # 11h > P2 target 8h
        self.assertIsNone(by_id["T3"]["resolution_hours"])
    def test_metrics(self):
        self.assertEqual(self.metrics["total_tickets"], 3)
        self.assertEqual(self.metrics["open_tickets"], 1)
        self.assertEqual(self.metrics["breached_ticket_ids"], ["T2"])
        self.assertEqual(self.metrics["by_category"]["Network"]["tickets"], 1)
    def test_markdown(self):
        self.assertIn("Helpdesk Ticket Report", render_markdown(self.metrics))

if __name__ == "__main__":
    unittest.main()
